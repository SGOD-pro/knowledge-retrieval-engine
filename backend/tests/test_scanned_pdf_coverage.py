"""Tests for scanned PDF page coverage, OCR/visual fallback, and failure exclusions."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw
from pypdf import PdfReader, PdfWriter

from ingestion.adapters import pdf_adapter


def _build_mixed_3page_pdf(tmp_path: Path) -> Path:
    img = Image.new("RGB", (800, 300), "white")
    draw = ImageDraw.Draw(img)
    draw.text((40, 40), "SCANNED AUDIT NOTE 2026\nFacility Code: ZETA-99\nVerified Output: 4250 kWh", fill="black")
    scan_pdf = tmp_path / "scan_page.pdf"
    img.save(scan_pdf, "PDF", resolution=150.0)

    writer = PdfWriter()
    sec_reader = PdfReader(str(Path(__file__).resolve().parents[2] / "data" / "financial_tables" / "SEC-Form-10Q.pdf"))
    writer.add_page(sec_reader.pages[0])
    writer.add_page(sec_reader.pages[2])
    scan_reader = PdfReader(str(scan_pdf))
    writer.add_page(scan_reader.pages[0])

    mixed_pdf = tmp_path / "mixed_3page.pdf"
    with open(mixed_pdf, "wb") as f:
        writer.write(f)
    return mixed_pdf


def test_scanned_page_failure_marks_incomplete_coverage_and_keeps_readable_pages(tmp_path: Path):
    mixed_pdf = _build_mixed_3page_pdf(tmp_path)
    with patch.object(pdf_adapter, "_extract_page_visual_or_ocr", return_value=None, create=True):
        chunks = pdf_adapter.parse(mixed_pdf, document_id="doc_mix_fail", workspace_id="ws_scan")

    pages = {c.page_number for c in chunks}
    assert 1 in pages and 2 in pages
    assert 3 not in pages
    assert chunks.incomplete_coverage is True
    assert any("Page 3" in ex for ex in chunks.exclusions)


def test_scanned_page_ocr_success_preserves_page_and_cites_page_3(tmp_path: Path):
    mixed_pdf = _build_mixed_3page_pdf(tmp_path)
    with patch.object(
        pdf_adapter,
        "_extract_page_visual_or_ocr",
        return_value="SCANNED AUDIT NOTE 2026\nFacility Code: ZETA-99\nVerified Output: 4250 kWh",
        create=True,
    ):
        chunks = pdf_adapter.parse(mixed_pdf, document_id="doc_mix_ok", workspace_id="ws_scan")

    assert chunks.incomplete_coverage is False
    assert chunks.exclusions == ()
    p3_chunks = [c for c in chunks if c.page_number == 3]
    assert len(p3_chunks) == 1
    assert "ZETA-99" in p3_chunks[0].text
    assert p3_chunks[0].location_reference == "Page: 3"
