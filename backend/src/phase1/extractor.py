"""Extract validated content and native structure from S3 objects."""

import csv
from dataclasses import dataclass, field
import io
import logging
from pathlib import Path
from typing import Any, Literal

from aws.infra import AWSClient
from aws.s3 import S3Client
from config import settings
from phase1.pdf_extractor import ODLExtractionResult, PDFExtractor
from phase1.validation import PLAIN_TEXT_EXTENSIONS, validate_file_bytes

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


def _decode_text(raw: bytes, *, allow_latin1: bool = False) -> tuple[str, str]:
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig"), "utf-8-sig"
    try:
        return raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        if allow_latin1:
            return raw.decode("latin-1"), "latin-1"
        raise


def _extract_csv(raw: bytes) -> tuple[str, dict[str, Any], tuple[dict[str, Any], ...]]:
    text, encoding = _decode_text(raw, allow_latin1=True)
    rows = list(csv.reader(io.StringIO(text, newline="")))
    headers = rows[0] if rows else []
    data_rows = rows[1:] if len(rows) > 1 else []
    rendered = "\n".join(", ".join(row) for row in rows)
    structure = {
        "format": "csv",
        "encoding": encoding,
        "headers": headers,
        "row_count": len(data_rows),
        "rows": [{"row_number": idx + 2, "cells": row} for idx, row in enumerate(data_rows)],
    }
    blocks = (
        {
            "id": "csv-table-1",
            "type": "table",
            "headers": headers,
            "row_count": len(data_rows),
        },
    )
    return rendered, structure, blocks


def _extract_xlsx(raw: bytes) -> tuple[str, dict[str, Any], tuple[dict[str, Any], ...]]:
    import openpyxl

    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    sheets: list[dict[str, Any]] = []
    blocks: list[dict[str, Any]] = []
    lines: list[str] = []
    try:
        for idx, sheet in enumerate(wb.worksheets, start=1):
            rows: list[list[Any]] = []
            for row in sheet.iter_rows(values_only=True):
                if any(cell is not None for cell in row):
                    cleaned = ["" if cell is None else cell for cell in row]
                    rows.append(cleaned)
                    lines.append(", ".join(str(c) for c in cleaned))
            headers = [str(c) for c in rows[0]] if rows else []
            data_rows = rows[1:] if len(rows) > 1 else []
            sheets.append({
                "name": sheet.title,
                "sheet_index": idx,
                "headers": headers,
                "row_count": len(data_rows),
                "rows": [{"row_number": r_idx + 2, "cells": r} for r_idx, r in enumerate(data_rows)],
            })
            blocks.append({
                "id": f"sheet-{idx}",
                "type": "table",
                "sheet_name": sheet.title,
                "headers": headers,
                "row_count": len(data_rows),
            })
    finally:
        wb.close()
    return "\n".join(lines), {"format": "xlsx", "sheets": sheets}, tuple(blocks)


def _extract_xls(raw: bytes) -> tuple[str, dict[str, Any], tuple[dict[str, Any], ...]]:
    import xlrd

    wb = xlrd.open_workbook(file_contents=raw)
    sheets: list[dict[str, Any]] = []
    blocks: list[dict[str, Any]] = []
    lines: list[str] = []
    for idx, sheet in enumerate(wb.sheets(), start=1):
        rows: list[list[Any]] = []
        for r in range(sheet.nrows):
            vals = [sheet.cell_value(r, c) for c in range(sheet.ncols)]
            if any(v != "" for v in vals):
                rows.append(vals)
                lines.append(", ".join(str(v) for v in vals))
        headers = [str(c) for c in rows[0]] if rows else []
        data_rows = rows[1:] if len(rows) > 1 else []
        sheets.append({
            "name": sheet.name,
            "sheet_index": idx,
            "headers": headers,
            "row_count": len(data_rows),
            "rows": [{"row_number": r_idx + 2, "cells": r} for r_idx, r in enumerate(data_rows)],
        })
        blocks.append({
            "id": f"sheet-{idx}",
            "type": "table",
            "sheet_name": sheet.name,
            "headers": headers,
            "row_count": len(data_rows),
        })
    return "\n".join(lines), {"format": "xls", "sheets": sheets}, tuple(blocks)


def _extract_docx(raw: bytes) -> tuple[str, dict[str, Any], tuple[dict[str, Any], ...]]:
    from docx import Document
    from docx.oxml.table import CT_Tbl
    from docx.oxml.text.paragraph import CT_P
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    doc = Document(io.BytesIO(raw))
    blocks: list[dict[str, Any]] = []
    lines: list[str] = []
    order = 0

    for child in doc.element.body.iterchildren():
        if isinstance(child, CT_P):
            para = Paragraph(child, doc)
            text = para.text.strip()
            if not text:
                continue
            order += 1
            style_name = para.style.name if para.style is not None else ""
            if style_name.startswith("Heading "):
                try:
                    level = int(style_name.split()[-1])
                except ValueError:
                    level = 1
                blocks.append({"id": f"docx-{order}", "type": "heading", "level": level, "content": text})
                lines.append(f"{'#' * max(1, min(level, 6))} {text}")
            else:
                blocks.append({"id": f"docx-{order}", "type": "paragraph", "content": text})
                lines.append(text)
        elif isinstance(child, CT_Tbl):
            table = Table(child, doc)
            rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
            if not rows:
                continue
            order += 1
            blocks.append({"id": f"docx-{order}", "type": "table", "rows": rows})
            for row in rows:
                lines.append(" | ".join(row))

    return "\n".join(lines), {"format": "docx", "block_count": len(blocks)}, tuple(blocks)


def _extract_pptx(raw: bytes) -> tuple[str, dict[str, Any], tuple[dict[str, Any], ...]]:
    from pptx import Presentation

    prs = Presentation(io.BytesIO(raw))
    slides_data: list[dict[str, Any]] = []
    blocks: list[dict[str, Any]] = []
    lines: list[str] = []

    for slide_num, slide in enumerate(prs.slides, start=1):
        slide_texts: list[str] = []
        slide_tables: list[list[list[str]]] = []
        slide_charts: list[dict[str, Any]] = []
        title_text = slide.shapes.title.text.strip() if slide.shapes.title and slide.shapes.title.text else ""
        if title_text:
            lines.append(f"## Slide {slide_num}: {title_text}")

        for shape in slide.shapes:
            if shape.has_text_frame and shape.text_frame.text.strip():
                txt = shape.text_frame.text.strip()
                slide_texts.append(txt)
                if txt != title_text:
                    lines.append(txt)
                blocks.append({
                    "id": f"slide-{slide_num}-text-{len(blocks) + 1}",
                    "type": "text",
                    "slide": slide_num,
                    "content": txt,
                })
            if shape.has_table:
                rows = [[cell.text.strip() for cell in row.cells] for row in shape.table.rows]
                slide_tables.append(rows)
                blocks.append({
                    "id": f"slide-{slide_num}-table-{len(blocks) + 1}",
                    "type": "table",
                    "slide": slide_num,
                    "rows": rows,
                })
                for row in rows:
                    lines.append(" | ".join(row))
            if getattr(shape, "has_chart", False):
                chart_title = ""
                if shape.chart.has_title and shape.chart.chart_title.has_text_frame:
                    chart_title = shape.chart.chart_title.text_frame.text.strip()
                slide_charts.append({"title": chart_title})
                blocks.append({
                    "id": f"slide-{slide_num}-chart-{len(blocks) + 1}",
                    "type": "chart",
                    "slide": slide_num,
                    "title": chart_title,
                })

        notes = ""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            notes = slide.notes_slide.notes_text_frame.text.strip()
            if notes:
                lines.append(f"Notes: {notes}")
                blocks.append({
                    "id": f"slide-{slide_num}-notes",
                    "type": "notes",
                    "slide": slide_num,
                    "content": notes,
                })

        slides_data.append({
            "slide_number": slide_num,
            "title": title_text,
            "texts": slide_texts,
            "tables": slide_tables,
            "charts": slide_charts,
            "notes": notes,
        })

    return "\n".join(lines), {"format": "pptx", "slides": slides_data}, tuple(blocks)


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
