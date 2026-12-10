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


def test_offline_heading_promotion_requires_positioned_prose_context(tmp_path):
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

    from phase1.extraction.offline_pdf import extract_positioned_pdf
    from phase2.chunking.service import ContextAwareChunker

    writer = PdfWriter()
    page = writer.add_blank_page(width=600, height=800)
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({
            NameObject("/F1"): DictionaryObject({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            }),
        }),
    })
    contents = DecodedStreamObject()
    contents.set_data(b"""
        BT /F1 24 Tf 50 740 Td (Flow Overview) Tj ET
        BT /F1 10 Tf 50 704 Td (By Example Author) Tj ET
        BT /F1 10 Tf 50 655 Td (This paragraph explains how the system handles ordinary inputs.) Tj ET
        50 490 300 100 re S
        BT /F1 18 Tf 60 555 Td (Source A) Tj ET
        BT /F1 10 Tf 65 515 Td (16.0) Tj ET
        BT /F1 18 Tf 255 555 Td (Destination B) Tj ET
        BT /F1 10 Tf 260 515 Td (16.0) Tj ET
    """)
    page[NameObject("/Contents")] = writer._add_object(contents)
    pdf = tmp_path / "flows.pdf"
    writer.write(pdf)

    markdown, publication = extract_positioned_pdf(pdf)
    result = ContextAwareChunker().chunk(markdown, publication)
    assert result["status"] == "PARTIAL"
    assert [row["content"] for row in result["blocks"].values() if row["type"] == "heading"] == ["Flow Overview"]
    for label in ("Source A", "Destination B"):
        block = next(row for row in result["blocks"].values() if row["content"] == label)
        assert block["status"] == "unresolved"
    assert not result["typed_evidence_ids"]
    assert not publication["figures"]


def test_offline_document_level_visual_gap_reaches_embedding_and_lexical_readiness(tmp_path):
    from main import _publish_artifacts
    from phase2.embedding.batch import embed_document
    from phase2.embedding.preparation.builder import encode_manifest, load_embedding_inputs
    from phase2.indexing.lexical_service import index_document_lexical
    from phase2.indexing.lexical_store import BM25LexicalIndexStore

    text = "This complete paragraph is supported by the positioned PDF text layer."
    publication = {
        "publication_schema": 2, "document_id": "source", "source_version": "v1", "published_version": "v2",
        "filename": "sample.pdf", "document_status": "PARTIAL", "source_pages": [1],
        "blocks": [{"id": "text", "type": "paragraph", "content": text, "page": 1}],
        "unresolved": [{"kind": "extraction", "reason": "offline_visual_layout_unverified"}],
    }
    _publish_artifacts(tmp_path, text, publication)
    manifest = load_embedding_inputs(tmp_path / "chunked.json")
    (tmp_path / "embedding_inputs.json").write_bytes(encode_manifest(manifest))
    result = embed_document(tmp_path, workspace_id="test")
    lexical = index_document_lexical(tmp_path, workspace_id="test", store=BM25LexicalIndexStore(path=tmp_path / "lexical"))
    assert result.approved_count == lexical.indexed_count == 1
    assert result.excluded_count == lexical.excluded_unresolved_count == 0
    assert lexical.status == "PARTIAL"
    assert result.coverage_blockers == lexical.coverage_blockers == ("offline_visual_layout_unverified",)


def test_offline_pdf_with_only_unverified_labels_is_partial_and_has_no_chunks():
    from phase2.chunking.service import ContextAwareChunker

    result = ContextAwareChunker().chunk("A label", {
        "publication_schema": 2, "document_id": "diagram", "source_version": "v1", "published_version": "v2",
        "filename": "diagram.pdf", "document_status": "PARTIAL", "source_pages": [1],
        "extraction_provenance": "poppler_pdftotext_bbox_layout",
        "blocks": [{"id": "label", "type": "paragraph", "content": "A label", "page": 1,
                    "structural_unresolved_reason": "offline_text_requires_layout_review"}],
        "unresolved": [{"kind": "extraction", "reason": "offline_visual_layout_unverified"}],
    })
    assert result["status"] == "PARTIAL"
    assert not result["chunks"]
    assert not result["typed_evidence_ids"]
