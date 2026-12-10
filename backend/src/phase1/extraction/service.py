"""Extract validated content and native structure from S3 objects."""

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from aws.infra import AWSClient
from aws.s3 import S3Client
from config import settings
from phase1.extraction.odl import ODLExtractionResult, PDFExtractor
from phase1.extraction.office import _extract_docx, _extract_pptx
from phase1.extraction.tabular import (
    _decode_text,
    _extract_csv,
    _extract_xls,
    _extract_xlsx,
)
from phase1.ingestion.validation import PLAIN_TEXT_EXTENSIONS, validate_file_bytes

__all__ = [
    "DocumentExtractor",
    "ExtractedDocument",
    "ODLExtractionResult",
]

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ExtractedDocument:
    """Typed output format returned by DocumentExtractor.extract."""

    s3_key: str
    s3_bucket: str
    extension: str
    content: str
    document_id: str | None = None
    content_type: str | None = None
    size_bytes: int | None = None
    source_version: str | None = None
    native_structure: dict[str, Any] | None = None
    ordered_blocks: tuple[dict[str, Any], ...] = ()
    page_data: dict[str, Any] | None = None
    assets: tuple[dict[str, Any], ...] = ()
    unresolved_images: tuple[dict[str, Any], ...] = ()
    extraction_status: Literal["complete", "incomplete", "failed"] = "complete"
    incomplete_reasons: tuple[str, ...] = ()


@dataclass
class DocumentExtractor:
    """Fetches a validated file via S3Client (or PDFExtractor for PDFs) and extracts structured content."""

    s3_key: str
    s3_bucket: str | None = None
    document_id: str | None = None
    s3_client: S3Client | None = None
    aws_client: AWSClient | None = None
    source_version: str | None = None
    confidential: bool = False
    max_size_bytes: int | None = None
    extension: str = field(init=False)

    def __post_init__(self) -> None:
        self.extension = Path(self.s3_key).suffix.lower()
        self.s3_bucket = self.s3_bucket or settings.S3_BUCKET_NAME
        if self.s3_client is None:
            s3_boto = self.aws_client.s3() if self.aws_client is not None else None
            self.s3_client = S3Client(s3_client=s3_boto, bucket_name=self.s3_bucket)

    def extract_pdf(
        self,
        save_images: bool | None = None,
        *,
        hybrid: bool | str | None = None,
        confidential: bool | None = None,
        source_version: str | None = None,
    ) -> ODLExtractionResult:
        """Extract structured Markdown, JSON elements, and assets for a PDF in S3."""
        if self.extension != ".pdf":
            raise ValueError(f"extract_pdf requires a .pdf key, got {self.extension!r}")
        aws = self.aws_client or AWSClient()
        doc_id = self.document_id or Path(self.s3_key).stem
        is_confidential = self.confidential if confidential is None else confidential
        version = source_version or self.source_version
        return PDFExtractor(aws_client=aws).extract_pdf(
            self.s3_bucket,
            self.s3_key,
            doc_id,
            save_images=save_images,
            hybrid=hybrid,
            confidential=is_confidential,
            source_version=version,
        )

    def _extract_by_extension(self, raw: bytes) -> tuple[str, dict[str, Any], tuple[dict[str, Any], ...]]:
        ext = self.extension

        if ext in PLAIN_TEXT_EXTENSIONS:
            text, encoding = _decode_text(raw)
            return text, {"format": ext.lstrip("."), "encoding": encoding}, (
                {"id": "text-1", "type": "text", "content": text},
            )
        if ext == ".csv":
            return _extract_csv(raw)
        if ext in {".xlsx", ".xlsm"}:
            return _extract_xlsx(raw)
        if ext == ".xls":
            return _extract_xls(raw)
        if ext == ".docx":
            return _extract_docx(raw)
        if ext == ".pptx":
            return _extract_pptx(raw)

        raise ValueError(f"Unsupported file extension: {ext}")

    def extract(self) -> ExtractedDocument:
        """Validate, extract content from S3, and return it in ExtractedDocument format."""
        if self.extension == ".pdf":
            pdf_result = self.extract_pdf()
            status: Literal["complete", "incomplete", "failed"] = (
                "incomplete" if pdf_result.incomplete else "complete"
            )
            logger.info(
                "extractor.extracted_pdf bucket=%s key=%s chars=%d status=%s",
                self.s3_bucket,
                self.s3_key,
                len(pdf_result.markdown),
                status,
            )
            return ExtractedDocument(
                s3_key=self.s3_key,
                s3_bucket=self.s3_bucket,
                extension=self.extension,
                content=pdf_result.markdown,
                document_id=pdf_result.document_id,
                content_type="application/pdf",
                source_version=pdf_result.source_version or self.source_version,
                native_structure={"format": "pdf", "pages": pdf_result.page_metadata.get("pages", [])},
                ordered_blocks=pdf_result.ordered_blocks,
                page_data=pdf_result.page_metadata,
                assets=tuple(pdf_result.image_s3_keys),
                unresolved_images=pdf_result.unresolved_images,
                extraction_status=status,
                incomplete_reasons=pdf_result.incomplete_reasons,
            )

        limit = self.max_size_bytes if self.max_size_bytes is not None else settings.PDF_MAX_SIZE_BYTES
        obj = self.s3_client.get_bounded(self.s3_key, max_bytes=limit, bucket_name=self.s3_bucket)
        validated = validate_file_bytes(
            obj.body,
            Path(self.s3_key).name,
            content_type=obj.content_type,
            max_size_bytes=limit,
        )
        content, structure, blocks = self._extract_by_extension(obj.body)
        status = "incomplete" if not content.strip() else "complete"
        reasons = ("empty_content",) if not content.strip() else ()
        logger.info(
            "extractor.extracted bucket=%s key=%s ext=%s chars=%d status=%s",
            obj.bucket,
            obj.key,
            self.extension,
            len(content),
            status,
        )
        return ExtractedDocument(
            s3_key=obj.key,
            s3_bucket=obj.bucket,
            extension=self.extension,
            content=content,
            document_id=self.document_id,
            content_type=obj.content_type,
            size_bytes=obj.content_length if obj.content_length is not None else validated.size_bytes,
            source_version=self.source_version or validated.sha256,
            native_structure=structure,
            ordered_blocks=blocks,
            extraction_status=status,
            incomplete_reasons=reasons,
        )

    def extract_text(self) -> str:
        """Convenience wrapper returning only the extracted text."""
        return self.extract().content
