"""Document upload service using S3Client presigned URLs, HeadObject verification, and DynamoDB metadata."""

import logging
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Mapping
from uuid import NAMESPACE_URL, uuid4, uuid5

from aws.infra import AWSClient
from aws.s3 import S3Client, S3Error, S3NotFoundError, S3ObjectTooLargeError
from botocore.exceptions import BotoCoreError, ClientError
from config import settings
from phase1.datasets import HeaderPolicy, TABULAR_EXTENSIONS
from phase1.ingestion.datasets import extract_s3_dataset, publish_s3_dataset
from phase1.ingestion.validation import (
    ALLOWED_PDF_MIME_TYPES,
    ALLOWED_UPLOAD_EXTENSIONS,
    sanitize_filename,
    validate_file_bytes,
    validate_pdf_bytes,
    validate_s3_upload_binding,
)

logger = logging.getLogger(__name__)

_ALLOWED_PDF_MIME_TYPES = ALLOWED_PDF_MIME_TYPES
_ALLOWED_UPLOAD_EXTENSIONS = ALLOWED_UPLOAD_EXTENSIONS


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
    def _validate_upload_params(filename: str, content_type: str) -> str:
        safe_name = sanitize_filename(filename)
        ext = Path(safe_name).suffix.lower()
        if ext not in _ALLOWED_UPLOAD_EXTENSIONS:
            raise ValueError(f"Unsupported file extension '{ext}': {safe_name}")
        if ext == ".pdf" and content_type.split(";")[0].strip().lower() not in _ALLOWED_PDF_MIME_TYPES:
            raise ValueError(f"Invalid PDF content type: {content_type}")
        return safe_name

    def create_presigned_upload_url(
        self,
        workspace_id: str,
        filename: str,
        content_type: str = "application/pdf",
        expires_in: int = 3600,
    ) -> dict:
        """Step 1: Generate a presigned S3 PUT URL for direct frontend upload."""
        if not workspace_id or "/" in workspace_id or "\\" in workspace_id or ".." in workspace_id:
            raise ValueError("Invalid workspace_id")
        safe_name = self._validate_upload_params(filename, content_type)

        document_id = str(uuid4())
        s3_key = f"uploads/{workspace_id}/{document_id}/{safe_name}"
        try:
            presigned = self.s3_client.generate_presigned_upload_url(
                s3_key,
                content_type=content_type,
                expires_in=expires_in,
                bucket_name=self.bucket_name,
            )
        except S3Error as exc:
            logger.exception("upload.presigned_url_failed workspace_id=%s filename=%s", workspace_id, safe_name)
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
        header_policy: HeaderPolicy = "auto",
        sheet_header_policies: Mapping[str | int, HeaderPolicy] | None = None,
        schema_authorized: bool = True,
        include_samples: bool = False,
    ) -> dict:
        """Steps 4-5: Verify bound S3 object, validate actual type/size, and save DynamoDB metadata."""
        bucket = s3_bucket or self.bucket_name
        safe_name = validate_s3_upload_binding(
            workspace_id=workspace_id,
            document_id=document_id,
            filename=filename,
            s3_key=s3_key,
            s3_bucket=bucket,
            expected_bucket=self.bucket_name,
        )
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

        if head.content_length is not None:
            if head.content_length <= 0:
                raise ValueError(f"Uploaded file is empty: {safe_name}")
            if head.content_length > settings.PDF_MAX_SIZE_BYTES:
                raise ValueError(
                    f"Uploaded file exceeds max size ({settings.PDF_MAX_SIZE_BYTES} bytes): {safe_name}"
                )

        try:
            if Path(safe_name).suffix.lower() in TABULAR_EXTENSIONS:
                with TemporaryDirectory(prefix="phase1-datasets-") as temporary:
                    dataset = extract_s3_dataset(
                        self.s3_client, Path(temporary), bucket=bucket, key=s3_key,
                        workspace_id=workspace_id, document_id=document_id, max_bytes=settings.PDF_MAX_SIZE_BYTES,
                        header_policy=header_policy,
                        sheet_header_policies=sheet_header_policies,
                        schema_authorized=schema_authorized,
                        include_samples=include_samples,
                    )
                    try:
                        manifest_key = publish_s3_dataset(self.s3_client, dataset.artifact)
                    except S3Error as exc:
                        raise RuntimeError(f"Failed to publish dataset artifacts: {exc}") from exc
                manifest = dataset.artifact.manifest
                return self.save_document_metadata(
                    workspace_id=workspace_id, document_id=document_id, filename=safe_name,
                    s3_key=s3_key, s3_bucket=bucket,
                    content_type=content_type or dataset.source.content_type or head.content_type,
                    size_bytes=manifest.source_bytes, version_id=manifest.source_version, sha256=manifest.source_sha256,
                    status="completed", dataset_id=manifest.dataset_id, dataset_manifest_key=manifest_key,
                )
            obj = self.s3_client.get_bounded(
                s3_key,
                max_bytes=settings.PDF_MAX_SIZE_BYTES,
                bucket_name=bucket,
            )
        except S3ObjectTooLargeError as exc:
            raise ValueError(str(exc)) from exc
        except S3NotFoundError as exc:
            raise FileNotFoundError(f"Uploaded object not found in S3: s3://{bucket}/{s3_key}") from exc
        except S3Error as exc:
            raise RuntimeError(f"Failed to read uploaded S3 object for validation: {exc}") from exc

        effective_content_type = content_type or head.content_type or obj.content_type
        validated = validate_file_bytes(obj.body, safe_name, content_type=effective_content_type)
        version_id = str(uuid5(NAMESPACE_URL, f"ver:{workspace_id}:{validated.sha256}"))

        return self.save_document_metadata(
            workspace_id=workspace_id,
            document_id=document_id,
            filename=safe_name,
            s3_key=s3_key,
            s3_bucket=head.bucket,
            content_type=effective_content_type,
            size_bytes=validated.size_bytes,
            version_id=version_id,
            sha256=validated.sha256,
            page_count=validated.page_count,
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
        dataset_id: str | None = None,
        dataset_manifest_key: str | None = None,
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
            ("dataset_id", dataset_id),
            ("dataset_manifest_key", dataset_manifest_key),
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
                ("dataset_id", dataset_id),
                ("dataset_manifest_key", dataset_manifest_key),
            ):
                if val is not None:
                    record[key] = val
            return record
        except (BotoCoreError, ClientError) as exc:
            logger.exception("upload.metadata_save_failed document_id=%s", document_id)
            raise RuntimeError(f"Failed to save document metadata: {exc}") from exc
