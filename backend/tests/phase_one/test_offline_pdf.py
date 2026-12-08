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
