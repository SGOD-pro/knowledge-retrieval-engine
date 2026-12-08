"""Local Word and PowerPoint decoding."""
import io
from typing import Any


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
