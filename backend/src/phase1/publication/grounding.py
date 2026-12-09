"""Apply source-backed evidence repairs to both fresh and replayed PDFs."""

from dataclasses import replace
from functools import cache
from hashlib import sha256

from phase1.publication.coverage import annotate_blocks
from phase1.publication.identity import canonical_headings, publication_version
from phase1.publication.source_displays import recover_numbered_displays
from phase1.publication.source_sections import restore_source_sections
from phase1.publication.source_tables import recover_source_tables
from phase1.publication.source_visuals import bind_source_figures
from phase1.repair.structure.layout import read_page_layout
from phase1.repair.structure.positioned_tables import rule_collector
from pypdf import PdfReader


def ground_source_blocks(blocks, page_layout):
    blocks = bind_source_figures(blocks, page_layout)
    blocks = restore_source_sections(blocks, page_layout)
    blocks = recover_source_tables(blocks, page_layout)
    return recover_numbered_displays(blocks, page_layout)


def ground_publication(markdown, publication, pdf):
    source_hash = sha256(pdf.read_bytes()).hexdigest()
    if publication.get("source_sha256") not in (None, source_hash):
        raise ValueError("Source PDF digest does not match the publication")
    if publication.get("filename") not in (None, pdf.name):
        raise ValueError("Source PDF filename does not match the publication")

    @cache
    def reader():
        return PdfReader(pdf)

    @cache
    def page_layout(page):
        layout = read_page_layout(pdf, page) if page is not None else None
        if layout is None or not any("=" in span.text for row in layout.rows for span in row):
            return layout
        pdf_page = reader().pages[page - 1]
        rules, visit = rule_collector(float(pdf_page.mediabox.top), min_width=3)
        pdf_page.extract_text(visitor_operand_before=visit)
        return replace(layout, math_rules=tuple(rule for rule in rules if rule[2] - rule[0] < 40))

    figures = publication.get("figures") or {}
    source_version = publication["source_version"]
    blocks = ground_source_blocks([dict(block) for block in publication["blocks"]], page_layout)
    for block in blocks:
        if block.get("source_version", source_version) != source_version:
            raise ValueError("Source block version does not match the publication")
        block["source_version"] = source_version
    annotate_blocks(blocks, figures, source_version)
    version = publication_version(publication["document_id"], source_version, markdown, blocks, figures)
    for block in blocks:
        block["published_version"] = version
    status = publication.get("document_status")
    if status == "COMPLETE" and any(block["status"] == "unresolved" for block in blocks):
        status = "PARTIAL"
    return {
        **publication, "filename": pdf.name, "source_sha256": source_hash, "blocks": blocks,
        "published_version": version, "document_status": status,
        "headings": canonical_headings(markdown, blocks, source_version, version),
    }
