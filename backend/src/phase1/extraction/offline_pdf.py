"""Recover the local PDF text layer with explicit, partial layout coverage."""

import re
import subprocess
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree

from phase1.publication.identity import publication_version

_NS = {"pdf": "http://www.w3.org/1999/xhtml"}
_PROSE = re.compile(r"[^\W\d_]{3,}")
_CAPTION = re.compile(r"^\s*(?:fig(?:ure)?\.?|table)\s+[A-Z]?\d[\w.]*\s*[:.]", re.I)
_INVALID_XML = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]")


def _continuous_prose(lines):
    return (
        bool(lines) and not _CAPTION.match(lines[0])
        and all(len(_PROSE.findall(line)) >= 5 for line in lines[:-1])
        and sum(len(_PROSE.findall(line)) for line in lines) >= 8
        and bool(re.search(r"""[.!?]["'”’)\]]*\s*$""", lines[-1]))
        and all("\ufffd" not in line for line in lines)
    )


def _bbox(element, height):
    return [
        round(float(element.attrib["xMin"]), 3), round(height - float(element.attrib["yMax"]), 3),
        round(float(element.attrib["xMax"]), 3), round(height - float(element.attrib["yMin"]), 3),
    ]


def _paragraphs(page, number):
    height = float(page.attrib["height"])
    for flow_index, flow in enumerate(page.findall("pdf:flow", _NS), 1):
        for block_index, source in enumerate(flow.findall("pdf:block", _NS), 1):
            lines = [" ".join(word.text or "" for word in line.findall("pdf:word", _NS)).strip()
                     for line in source.findall("pdf:line", _NS)]
            lines = [line for line in lines if line]
            text = "\n".join(lines)
            if not text:
                continue
            block = {
                "id": f"local-{number}-{flow_index}-{block_index}", "page": number, "type": "paragraph",
                "content": text, "bbox": _bbox(source, height),
                "locator": {"page": number, "flow": flow_index, "block": block_index},
                "text_provenance": "pdf_text_layer",
            }
            if not _continuous_prose(lines):
                block["structural_unresolved_reason"] = "offline_text_requires_layout_review"
            yield block


def extract_positioned_pdf(pdf: Path):
    """Extract positioned text locally. OCR, graphics and grid fidelity remain unqualified."""
    source_hash = sha256(pdf.read_bytes()).hexdigest()
    extraction = subprocess.run(
        ["pdftotext", "-enc", "UTF-8", "-bbox-layout", str(pdf.resolve()), "-"],
        capture_output=True, check=True, timeout=120,
    )
    xml = _INVALID_XML.sub("\ufffd", extraction.stdout.decode("utf-8", errors="replace"))
    root = ElementTree.fromstring(xml)
    pages = root.findall("pdf:body/pdf:doc/pdf:page", _NS)
    if not pages:
        raise ValueError("Offline extraction returned no physical pages")

    blocks = []
    issues = [{"kind": "extraction", "reason": "offline_visual_layout_unverified"}]
    for number, page in enumerate(pages, 1):
        page_blocks = list(_paragraphs(page, number))
        if not page_blocks:
            issues.append({"kind": "missing_page", "page": number, "reason": "offline_pdf_text_layer_missing"})
        blocks.extend(page_blocks)
    markdown = "\n\n".join(block["content"] for block in blocks) + "\n" if blocks else ""
    document_id = f"pdf-{source_hash[:24]}"
    for block in blocks:
        block["source_version"] = source_hash
    version = publication_version(document_id, source_hash, markdown, blocks, {})
    for block in blocks:
        block["published_version"] = version
    return markdown, {
        "publication_schema": 2, "filename": pdf.name, "document_id": document_id,
        "source_version": source_hash, "source_sha256": source_hash, "published_version": version,
        "blocks": blocks, "source_pages": list(range(1, len(pages) + 1)), "figures": {},
        "unresolved": issues, "document_status": "PARTIAL" if blocks else "FAILED",
        "extraction_provenance": "poppler_pdftotext_bbox_layout",
    }
