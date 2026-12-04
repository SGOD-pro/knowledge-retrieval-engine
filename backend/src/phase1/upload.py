"""Document upload service using S3Client presigned URLs, HeadObject verification, and DynamoDB metadata."""

from datetime import datetime, timezone
import hashlib
from io import BytesIO
import logging
from pathlib import Path
from uuid import NAMESPACE_URL, uuid4, uuid5

from aws.infra import AWSClient
from aws.s3 import S3Client, S3Error, S3NotFoundError
from botocore.exceptions import BotoCoreError, ClientError
from config import settings
from pypdf import PdfReader

logger = logging.getLogger(__name__)

_ALLOWED_PDF_MIME_TYPES = frozenset({"application/pdf", "application/x-pdf"})
_ALLOWED_UPLOAD_EXTENSIONS = frozenset({
    ".pdf",
    ".txt",
    ".md",
    ".csv",
    ".xlsx",
    ".xlsm",
    ".xls",
    ".docx",
    ".pptx",
})


def validate_pdf_bytes(
    data: bytes,
    filename: str,
    content_type: str = "application/pdf",
) -> tuple[str, int]:
    """Validate raw PDF bytes and return (sha256_hex, page_count)."""
    if Path(filename).suffix.lower() != ".pdf":
        raise ValueError(f"Only PDF uploads are supported: {filename}")
    normalized_mime = content_type.split(";")[0].strip().lower()
    if normalized_mime not in _ALLOWED_PDF_MIME_TYPES:
        raise ValueError(f"Invalid PDF content type: {content_type}")
    if not data:
        raise ValueError(f"PDF file is empty: {filename}")
    if len(data) > settings.PDF_MAX_SIZE_BYTES:
        raise ValueError(f"PDF exceeds max size ({settings.PDF_MAX_SIZE_BYTES} bytes): {filename}")
    if not data.lstrip().startswith(b"%PDF"):
        raise ValueError(f"Invalid PDF header: {filename}")

    try:
        reader = PdfReader(BytesIO(data), strict=False)
        page_count = len(reader.pages)
    except Exception as exc:
        raise ValueError(f"Corrupt or unreadable PDF '{filename}': {exc}") from exc

    if page_count <= 0:
        raise ValueError(f"PDF has no pages: {filename}")

    sha256 = hashlib.sha256(data).hexdigest()
    return sha256, page_count


class DocumentUploadService:
    """Two-step direct-to-S3 upload workflow and local PDF upload service."""

    def __init__(
        self,
        bucket_name: str | None = None,
        table_name: str | None = None,
        aws_client: AWSClient | None = None,
        s3_client: S3Client | None = None,
    ) -> None:
        client = aws_client or AWSClient()
        self.bucket_name = bucket_name or settings.S3_BUCKET_NAME
        self.table_name = table_name or settings.DYNAMODB_TABLE_NAME
        self.s3_client = s3_client or S3Client(
            s3_client=client.s3(),
            bucket_name=self.bucket_name,
        )
        self.dynamodb = client.dynamodb()

    @staticmethod
    def build_identifiers(workspace_id: str, sha256: str) -> tuple[str, str, str]:
        """Build deterministic (document_id, version_id) and a unique job_id."""
        document_id = str(uuid5(NAMESPACE_URL, f"doc:{workspace_id}:{sha256}"))
        version_id = str(uuid5(NAMESPACE_URL, f"ver:{workspace_id}:{sha256}"))
        job_id = str(uuid4())
        return document_id, version_id, job_id

    @staticmethod
    def _validate_upload_params(filename: str, content_type: str) -> None:
        ext = Path(filename).suffix.lower()
        if ext not in _ALLOWED_UPLOAD_EXTENSIONS:
            raise ValueError(f"Unsupported file extension '{ext}': {filename}")
        if ext == ".pdf" and content_type.split(";")[0].strip().lower() not in _ALLOWED_PDF_MIME_TYPES:
            raise ValueError(f"Invalid PDF content type: {content_type}")

    def create_presigned_upload_url(
        self,
        workspace_id: str,
        filename: str,
        content_type: str = "application/pdf",
        expires_in: int = 3600,
    ) -> dict:
        """Step 1: Generate a presigned S3 PUT URL for direct frontend upload."""
        self._validate_upload_params(filename, content_type)

        document_id = str(uuid4())
        s3_key = f"uploads/{workspace_id}/{document_id}/{filename}"
        try:
            presigned = self.s3_client.generate_presigned_upload_url(
                s3_key,
                content_type=content_type,
                expires_in=expires_in,
                bucket_name=self.bucket_name,
            )
        except S3Error as exc:
            logger.exception("upload.presigned_url_failed workspace_id=%s filename=%s", workspace_id, filename)
            raise RuntimeError(f"Failed to generate S3 upload URL: {exc}") from exc

        logger.info(
            "upload.presigned_url_created workspace_id=%s document_id=%s s3_key=%s",
            workspace_id,
            document_id,
            s3_key,
        )
        return {
            "document_id": document_id,
            "s3_bucket": presigned.bucket,
            "s3_key": presigned.key,
            "upload_url": presigned.url,
            "expires_in": presigned.expires_in,
        }

    def complete_upload(
        self,
        workspace_id: str,
        document_id: str,
        filename: str,
        s3_key: str,
        *,
        s3_bucket: str | None = None,
        content_type: str | None = None,
    ) -> dict:
        """Steps 4-5: Verify uploaded S3 object with HeadObject and mark upload completed in DynamoDB."""
        bucket = s3_bucket or self.bucket_name
        try:
            head = self.s3_client.head(s3_key, bucket_name=bucket)
        except S3NotFoundError as exc:
            logger.warning(
                "upload.head_not_found workspace_id=%s document_id=%s s3_key=%s",
                workspace_id,
                document_id,
                s3_key,
            )
            raise FileNotFoundError(f"Uploaded object not found in S3: s3://{bucket}/{s3_key}") from exc
        except S3Error as exc:
            logger.exception(
                "upload.head_failed workspace_id=%s document_id=%s s3_key=%s",
                workspace_id,
                document_id,
                s3_key,
            )
            raise RuntimeError(f"Failed to verify uploaded S3 object: {exc}") from exc

        return self.save_document_metadata(
            workspace_id=workspace_id,
            document_id=document_id,
            filename=filename,
            s3_key=s3_key,
            s3_bucket=head.bucket,
            content_type=content_type or head.content_type,
            size_bytes=head.content_length,
            status="completed",
        )

    def upload_local_pdf(self, workspace_id: str, file_path: Path) -> dict:
        """Validate a local PDF, upload it via S3Client, and save metadata."""
        data = file_path.read_bytes()
        sha256, page_count = validate_pdf_bytes(data, file_path.name, content_type="application/pdf")
        document_id, version_id, job_id = self.build_identifiers(workspace_id, sha256)
        s3_key = f"uploads/{workspace_id}/{document_id}/{version_id}/{file_path.name}"

        try:
            self.s3_client.put(
                s3_key,
                data,
                content_type="application/pdf",
                metadata={"sha256": sha256, "version_id": version_id},
                bucket_name=self.bucket_name,
            )
        except S3Error as exc:
            logger.exception("upload.s3_put_failed workspace_id=%s key=%s", workspace_id, s3_key)
            raise RuntimeError(f"Failed to upload PDF to S3: {exc}") from exc

        return self.save_document_metadata(
            workspace_id=workspace_id,
            document_id=document_id,
            filename=file_path.name,
            s3_key=s3_key,
            s3_bucket=self.bucket_name,
            content_type="application/pdf",
            size_bytes=len(data),
            version_id=version_id,
            job_id=job_id,
            sha256=sha256,
            page_count=page_count,
        )

    def save_document_metadata(
        self,
        workspace_id: str,
        document_id: str,
        filename: str,
        s3_key: str,
        s3_bucket: str | None = None,
        content_type: str | None = None,
        size_bytes: int | None = None,
        version_id: str | None = None,
        job_id: str | None = None,
        sha256: str | None = None,
        page_count: int | None = None,
        status: str = "uploaded",
    ) -> dict:
        """Persist uploaded document metadata to DynamoDB and return the saved record."""
        bucket = s3_bucket or self.bucket_name
        created_at = datetime.now(timezone.utc).isoformat()
        extension = Path(filename).suffix.lower()

        item: dict = {
            "PK": {"S": f"WS#{workspace_id}"},
            "SK": {"S": f"DOC#{document_id}"},
            "document_id": {"S": document_id},
            "workspace_id": {"S": workspace_id},
            "filename": {"S": filename},
            "extension": {"S": extension},
            "s3_bucket": {"S": bucket},
            "s3_key": {"S": s3_key},
            "status": {"S": status},
            "created_at": {"S": created_at},
        }
        for key, val in (
            ("content_type", content_type),
            ("version_id", version_id),
            ("job_id", job_id),
            ("sha256", sha256),
        ):
            if val:
                item[key] = {"S": val}
        for key, val in (("size_bytes", size_bytes), ("page_count", page_count)):
            if val is not None:
                item[key] = {"N": str(val)}

        try:
            self.dynamodb.put_item(TableName=self.table_name, Item=item)
            logger.info(
                "upload.metadata_saved workspace_id=%s document_id=%s s3_key=%s status=%s",
                workspace_id,
                document_id,
                s3_key,
                status,
            )
            record = {
                "document_id": document_id,
                "workspace_id": workspace_id,
                "filename": filename,
                "extension": extension,
                "s3_bucket": bucket,
                "s3_key": s3_key,
                "status": status,
                "created_at": created_at,
            }
            for key, val in (
                ("content_type", content_type),
                ("size_bytes", size_bytes),
                ("version_id", version_id),
                ("job_id", job_id),
                ("sha256", sha256),
                ("page_count", page_count),
            ):
                if val is not None:
                    record[key] = val
            return record
        except (BotoCoreError, ClientError) as exc:
            logger.exception("upload.metadata_save_failed document_id=%s", document_id)
            raise RuntimeError(f"Failed to save document metadata: {exc}") from exc
