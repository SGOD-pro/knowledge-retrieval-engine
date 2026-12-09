from pathlib import Path


def test_offline_recovery_keeps_physical_blank_pages_and_marks_layout_unverified():
    from phase1.extraction.offline_pdf import extract_positioned_pdf

    pdf = Path(__file__).resolve().parents[3] / (
        "data/non_pdf_formats/CR640_20026D3C6848957549C28BC67D580FE05683.pdf"
    )
    markdown, publication = extract_positioned_pdf(pdf)
    assert markdown.strip()
    assert publication["document_status"] == "PARTIAL"
    assert publication["source_pages"] == list(range(1, 71))
    assert any(issue.get("page") == 1 and issue["reason"] == "offline_pdf_text_layer_missing"
               for issue in publication["unresolved"])
    assert any(issue["reason"] == "offline_visual_layout_unverified" for issue in publication["unresolved"])
    assert all(block["bbox"] and block["locator"] for block in publication["blocks"])
    assert all(block["type"] == "paragraph" for block in publication["blocks"])


def test_pdf_text_with_illegal_xml_glyph_is_retained_as_unresolved():
    from phase1.extraction.offline_pdf import extract_positioned_pdf

    pdf = Path(__file__).resolve().parents[3] / "data/academic_research/set_aside/2501.05730v1.pdf"
    _, publication = extract_positioned_pdf(pdf)
    affected = [block for block in publication["blocks"] if "\ufffd" in block["content"]]
    assert affected
    assert all(block["structural_unresolved_reason"] == "offline_text_requires_layout_review" for block in affected)


def test_offline_architecture_labels_and_captions_are_withheld_from_narrative():
    from phase1.extraction.offline_pdf import extract_positioned_pdf

    pdf = Path(__file__).resolve().parents[3] / "data/academic_research/set_aside/2103.16775v1.pdf"
    _, publication = extract_positioned_pdf(pdf)
    blocks = {row["id"]: row for row in publication["blocks"]}
    for ident in ("local-4-96-1", "local-4-97-1", "local-16-1-1", "local-16-2-1", "local-39-9-1"):
        assert blocks[ident]["structural_unresolved_reason"] == "offline_text_requires_layout_review"
    assert all(row.get("structural_unresolved_reason")
               for row in blocks.values() if row["content"].startswith(("Figure 2:", "Figure 11:")))


def test_offline_pdf_reads_left_column_before_the_right_continuation():
    from phase1.extraction.offline_pdf import extract_positioned_pdf

    pdf = next((Path(__file__).resolve().parents[3] / "data").rglob("2501.05730v1.pdf"))
    _, publication = extract_positioned_pdf(pdf)
    first_page = [block["content"] for block in publication["blocks"] if block["page"] == 1]
    introduction = first_page.index("1. Introduction")
    continuation = next(i for i, text in enumerate(first_page) if text.startswith("capture long-range dependencies"))
    abstract = next(i for i, text in enumerate(first_page) if text.startswith("The self-attention (SA) mechanism"))
    assert abstract < introduction < continuation


def test_offline_column_heading_owns_the_right_column_continuation():
    from phase1.extraction.offline_pdf import extract_positioned_pdf
    from phase2.chunking.service import ContextAwareChunker

    pdf = next((Path(__file__).resolve().parents[3] / "data").rglob("2501.05730v1.pdf"))
    markdown, publication = extract_positioned_pdf(pdf)
    doc = ContextAwareChunker().chunk(markdown, publication)
    heading = next(block for block in doc["blocks"].values() if block["content"] == "1. Introduction")
    continuation = next(block["id"] for block in doc["blocks"].values()
                        if block["content"].startswith("capture long-range dependencies"))
    section, = (row for row in doc["sections"] if row["id"] == heading["id"])
    assert continuation in section["block_ids"]


def test_offline_single_column_font_promoted_headings_and_subsection_lists():
    from phase1.extraction.offline_pdf import extract_positioned_pdf
    from phase1.publication.source_sections import restore_source_sections
    from phase1.repair.structure.layout import read_page_layout

    newsletter = next((Path(__file__).resolve().parents[3] / "data").rglob("Newsletter-NITI-SandhanOct-25.pdf"))
    _, publication = extract_positioned_pdf(newsletter)
    ndap = next(b for b in publication["blocks"]
                if b["page"] == 5 and b["content"] == "National Data and Analytics Platform Initiative")
    assert ndap["type"] == "heading"
    assert "structural_unresolved_reason" not in ndap

    p2304 = next((Path(__file__).resolve().parents[3] / "data").rglob("2304.10557v6.pdf"))
    restored = restore_source_sections(
        [{"id": "blk-8", "type": "list item", "page": 2,
          "content": "1.1 Input data format: sets or sequences of tokens",
          "bbox": [56.693, 657.705, 295.696, 671.962]}],
        lambda page: read_page_layout(p2304, page),
    )
    assert restored[0]["type"] == "heading"
    assert restored[0]["level"] == 3
