"""Regressions for source-grounded headings and mathematical proof markers."""

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from phase1.extraction.odl import ODLExtractionResult
from phase1.publication.coverage import classify_block
from phase1.publication.grounding import ground_publication, ground_source_blocks
from phase1.publication.projection import reconcile_markdown
from phase1.publication.source_sections import restore_source_sections
from phase1.repair.source import read_source
from phase1.repair.structure.layout import PageLayout, SourceText


@pytest.mark.parametrize(
    ("left", "start", "drawing", "expected"),
    [
        (223, "Proof. We use the stated assumption.", "223 250 7 7 re S", "proof_end_symbol"),
        (223, "Proof. We use the stated assumption.",
         "223 250 m 230 250 l S 230 250 m 230 257 l S "
         "230 257 m 223 257 l S 223 257 m 223 250 l S", "proof_end_symbol"),
        (453, "Instructions. Follow the stated directions.", "453 250 7 7 re S", "table_cells_empty"),
        (223, "Proof. We use the stated assumption.", "223 250 7 7 re f", "table_cells_empty"),
        (223, "Proof. We use the stated assumption.", "223 235 7 7 re S", "table_cells_empty"),
        (223, "Proof. We use the stated assumption.",
         "223 250 m 230 250 l S 230 250 m 230 257 l S 230 257 m 223 257 l S", "table_cells_empty"),
        (453, "Proof. We use the stated assumption.", "453 250 7 7 re S", "table_cells_empty"),
    ],
)
def test_proof_square_requires_source_outline_and_proof_context(tmp_path, left, start, drawing, expected):
    writer = PdfWriter()
    page = writer.add_blank_page(width=520, height=340)
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({
            NameObject("/F1"): DictionaryObject({
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }),
        }),
    })
    contents = DecodedStreamObject()
    contents.set_data(f"""
        BT /F1 10 Tf 55 280 Td ({start}) Tj ET
        BT /F1 10 Tf 55 266 Td (A known equality suffices for the result.) Tj ET
        BT /F1 10 Tf 55 250 Td (The desired statement follows.) Tj ET
        {drawing}
    """.encode("ascii"))
    page[NameObject("/Contents")] = writer._add_object(contents)
    pdf = tmp_path / "source.pdf"
    writer.write(pdf)
    blocks = [{
        "id": "square", "type": "table", "page": 1, "bbox": [left, 250, left + 7, 257],
        "rows": [{"cells": [{"kids": []}]}],
    }]
    result = ground_publication("", {"document_id": "doc", "source_version": "source", "blocks": blocks}, pdf)
    block = result["blocks"][0]
    assert block["status"] == ("excluded" if expected == "proof_end_symbol" else "unresolved")
    assert block["reason"] == expected
    native = {**blocks[0], "page number": 1, "bounding box": blocks[0]["bbox"]}
    repair_source = read_source(ODLExtractionResult("doc", "", [native], [], {}, {}), pdf)
    grounded, = ground_source_blocks(repair_source.structured, repair_source.page_layout)
    assert classify_block(grounded, {}, "source") == (block["status"], expected)


def test_exact_source_agreement_does_not_make_document_subtitles_panel_headings():
    layout = PageLayout(720, (
        (SourceText("A report on observed outcomes", 40, 100, 190, 15),),
        (SourceText("Financial conditions inside a callout", 40, 280, 200, 15),),
        (SourceText("Box 3. An introduction", 40, 500, 130, 15),),
    ))
    genuine = {
        "id": "subtitle", "type": "heading", "level": "Subtitle", "page": 1, "parent_id": "group",
        "content": "A report on observed outcomes", "bbox": [40, 605, 230, 620],
    }
    titled_in_panel = {
        "id": "callout-title", "type": "heading", "level": "Subtitle", "page": 1, "parent_id": "aside",
        "content": "Financial conditions inside a callout", "bbox": [40, 425, 240, 440],
    }
    unbounded = {**titled_in_panel, "id": "outside-aside", "parent_id": "unbounded-aside"}
    ambiguous_box = {**genuine, "id": "box-like-title", "parent_id": None,
                     "content": "Box 3. An introduction", "bbox": [40, 205, 170, 220]}
    blocks = [
        {"id": "group", "type": "text block", "page": 1, "bbox": [20, 500, 400, 700],
         "child_ids": ["subtitle"]},
        genuine,
        {"id": "aside", "type": "aside", "page": 1, "bbox": [20, 320, 400, 450],
         "child_ids": ["callout-title"]},
        titled_in_panel,
        {"id": "unbounded-aside", "type": "aside", "page": 1, "bbox": [20, 320, 400, 410],
         "child_ids": ["outside-aside"]},
        unbounded,
        ambiguous_box,
    ]
    by_id = {block["id"]: block for block in restore_source_sections(blocks, lambda _: layout)}
    assert by_id["subtitle"] == genuine
    assert by_id["callout-title"]["type"] == "paragraph"
    assert by_id["callout-title"]["structural_role"] == "panel_heading"
    assert by_id["outside-aside"] == unbounded
    assert by_id["box-like-title"] == ambiguous_box
    _, aligned = reconcile_markdown("## A report on observed outcomes\n", blocks)
    aligned_by_id = {block["id"]: block for block in restore_source_sections(aligned, lambda _: layout)}
    assert aligned_by_id["subtitle"]["type"] == "heading"
    assert aligned_by_id["subtitle"]["level"] == 2
