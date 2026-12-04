"""Extract text content from S3 objects based on file extension."""

import csv
from dataclasses import dataclass, field
import io
import logging
from pathlib import Path

from aws.infra import AWSClient
from aws.s3 import S3Client
from config import settings
from ingestion.pdf_extractor import ODLExtractionResult, PDFExtractor

__all__ = [
    "DocumentExtractor",
    "ExtractedDocument",
    "ODLExtractionResult",
]

logger = logging.getLogger(__name__)

_PLAIN_TEXT_EXTENSIONS = frozenset({
    ".txt",
    ".md",
    ".json",
    ".ps1",
    ".psm1",
    ".psd1",
    ".sh",
    ".bash",
    ".zsh",
    ".bat",
    ".cmd",
    ".vbs",
    ".vbe",
    ".js",
    ".jse",
    ".wsf",
    ".wsh",
    ".py",
    ".rb",
    ".pl",
    ".php",
})


@dataclass(frozen=True)
class ExtractedDocument:
    """Fixed output format returned by DocumentExtractor.extract."""

    s3_key: str
    s3_bucket: str
    extension: str
    content: str
    document_id: str | None = None
    content_type: str | None = None
    size_bytes: int | None = None


@dataclass
class DocumentExtractor:
    """Fetches a file via S3Client (or PDFExtractor for PDFs) and extracts text by extension."""

    s3_key: str
    s3_bucket: str | None = None
    document_id: str | None = None
    s3_client: S3Client | None = None
    aws_client: AWSClient | None = None
    extension: str = field(init=False)

    def __post_init__(self) -> None:
        self.extension = Path(self.s3_key).suffix.lower()
        self.s3_bucket = self.s3_bucket or settings.S3_BUCKET_NAME
        if self.s3_client is None:
            s3_boto = self.aws_client.s3() if self.aws_client is not None else None
            self.s3_client = S3Client(s3_client=s3_boto, bucket_name=self.s3_bucket)

    def extract_pdf(self, save_images: bool | None = None) -> ODLExtractionResult:
        """Extract structured Markdown, JSON elements, and assets for a PDF in S3."""
        if self.extension != ".pdf":
            raise ValueError(f"extract_pdf requires a .pdf key, got {self.extension!r}")
        aws = self.aws_client or AWSClient()
        doc_id = self.document_id or Path(self.s3_key).stem
        return PDFExtractor(aws_client=aws).extract_pdf(
            self.s3_bucket, self.s3_key, doc_id, save_images=save_images
        )

    def _extract_by_extension(self, raw: bytes) -> str:
        ext = self.extension

        if ext in _PLAIN_TEXT_EXTENSIONS:
            return raw.decode("utf-8", errors="replace")

        if ext == ".csv":
            stream = io.StringIO(raw.decode("utf-8", errors="replace"), newline="")
            return "\n".join(", ".join(row) for row in csv.reader(stream))

        if ext in {".xlsx", ".xlsm"}:
            import openpyxl

            wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
            try:
                return "\n".join(
                    ", ".join("" if cell is None else str(cell) for cell in row)
                    for sheet in wb.worksheets
                    for row in sheet.iter_rows(values_only=True)
                    if any(cell is not None for cell in row)
                )
            finally:
                wb.close()

        if ext == ".xls":
            import xlrd

            wb = xlrd.open_workbook(file_contents=raw)
            return "\n".join(
                ", ".join(str(sheet.cell_value(r, c)) for c in range(sheet.ncols))
                for sheet in wb.sheets()
                for r in range(sheet.nrows)
                if any(sheet.cell_value(r, c) != "" for c in range(sheet.ncols))
            )

        if ext == ".docx":
            from docx import Document

            return "\n".join(p.text for p in Document(io.BytesIO(raw)).paragraphs if p.text)

        if ext == ".pptx":
            from pptx import Presentation

            return "\n".join(
                shape.text_frame.text
                for slide in Presentation(io.BytesIO(raw)).slides
                for shape in slide.shapes
                if shape.has_text_frame and shape.text_frame.text
            )

        raise ValueError(f"Unsupported file extension: {ext}")

    def extract(self) -> ExtractedDocument:
        """Extract content from S3 and return it in ExtractedDocument format."""
        if self.extension == ".pdf":
            pdf_result = self.extract_pdf()
            logger.info(
                "extractor.extracted_pdf bucket=%s key=%s chars=%d",
                self.s3_bucket,
                self.s3_key,
                len(pdf_result.markdown),
            )
            return ExtractedDocument(
                s3_key=self.s3_key,
                s3_bucket=self.s3_bucket,
                extension=self.extension,
                content=pdf_result.markdown,
                document_id=pdf_result.document_id,
                content_type="application/pdf",
            )

        obj = self.s3_client.get(self.s3_key, bucket_name=self.s3_bucket)
        content = self._extract_by_extension(obj.body)
        logger.info("extractor.extracted bucket=%s key=%s ext=%s chars=%d", obj.bucket, obj.key, self.extension, len(content))
        return ExtractedDocument(
            s3_key=obj.key,
            s3_bucket=obj.bucket,
            extension=self.extension,
            content=content,
            document_id=self.document_id,
            content_type=obj.content_type,
            size_bytes=obj.content_length if obj.content_length is not None else len(obj.body),
        )

    def extract_text(self) -> str:
        """Convenience wrapper returning only the extracted text."""
        return self.extract().content
