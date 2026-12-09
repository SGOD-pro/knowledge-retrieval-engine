from pathlib import Path

from phase1.extraction.tabular import _extract_xlsx
from phase2.chunking.narrative import chunk_text
from phase2.chunking.service import ContextAwareChunker
from phase2.embedding.preparation.builder import build_embedding_inputs


def chunk(*blocks, max_tokens=180, overlap_tokens=0):
    return ContextAwareChunker(max_tokens=max_tokens, overlap_tokens=overlap_tokens).chunk("", {
        "publication_schema": 2, "document_id": "doc", "filename": "paper.pdf",
        "source_version": "v1", "published_version": "p1",
        "blocks": [{"page": 1, **block} for block in blocks],
    })


def test_overlap_never_starts_at_the_tail_of_a_sentence():
    first = "First sentence uses many words. "
    last = "Second sentence stands alone."
    doc = chunk({"id": "p", "type": "paragraph", "content": first + last},
                max_tokens=40, overlap_tokens=12)
    assert [chunk_text(row, doc["blocks"]) for row in doc["chunks"]] == [first, last]


def test_short_tail_keeps_the_preceding_complete_sentence_when_it_fits():
    first = "First sentence explains the result. "
    second = "Second sentence gives evidence. "
    tail = "Done."
    doc = chunk({"id": "p", "type": "paragraph", "content": first + second + tail},
                max_tokens=len(first + second))
    assert [chunk_text(row, doc["blocks"]) for row in doc["chunks"]] == [first, second + tail]
    assert [row["spans"] for row in doc["chunks"]] == [
        [{"block_id": "p", "start": 0, "end": len(first)}],
        [{"block_id": "p", "start": len(first), "end": len(first + second + tail)}],
    ]


def test_narrative_neighbors_do_not_cross_section_boundaries():
    doc = chunk(
        {"id": "head", "type": "heading", "level": 1, "content": "Results"},
        {"id": "p", "type": "paragraph", "content": "The result is recorded."},
        {"id": "appendix", "type": "heading", "level": 1, "content": "Appendix"},
        {"id": "q", "type": "paragraph", "content": "A brief note."},
    )
    assert [row["heading_ids"] for row in doc["chunks"]] == [["head"], ["appendix"]]
    assert all(link["strength"] == "explicit" for row in build_embedding_inputs(doc)["inputs"]
               for link in row["relationships"])


def test_main_reference_does_not_bind_to_a_figure_only_available_in_appendix():
    doc = chunk(
        {"id": "main", "type": "heading", "level": 1, "content": "Results"},
        {"id": "text", "type": "paragraph", "content": "See Figure 2 for the main result."},
        {"id": "app", "type": "heading", "level": 1, "content": "Appendix"},
        {"id": "fig", "type": "figure", "page": 2, "bbox": [0, 1, 10, 20],
         "caption": "Figure 2: Appendix example", "alt_text": "An appendix example."},
        {"id": "note", "type": "paragraph", "page": 2, "content": "See Figure 2 for this example."},
    )
    prose = [row for row in build_embedding_inputs(doc)["inputs"] if row["type"] == "narrative"]
    assert [[link["target_id"] for link in row["relationships"] if link["kind"] == "explicit_reference"]
            for row in prose] == [[], ["fig"]]


def test_native_excel_preserves_the_numeric_measure_in_the_first_row():
    fixture = Path(__file__).resolve().parents[3] / "data/non_pdf_formats/sample.xlsx"
    _, structure, blocks = _extract_xlsx(fixture.read_bytes())
    first = structure["sheets"][0]
    assert first["headers"] == ["Column 1", "Column 2"]
    assert first["rows"] == [{"row_number": 1, "cells": ["Revenue", 100]}]
    assert blocks[0]["row_count"] == 1


def test_model_description_is_not_visual_evidence_without_source_verification():
    publication = {
        "publication_schema": 2, "document_id": "doc", "filename": "paper.pdf",
        "source_version": "v1", "published_version": "p1",
        "blocks": [{"id": "image", "type": "image", "page": 1, "bbox": [5, 5, 30, 30]}],
        "figures": {"image": {"figure_id": "image", "page": 1, "source_version": "v1",
                              "description": "An unsupported account of the plot."}},
    }
    doc = ContextAwareChunker().chunk("", publication)
    figure = doc["blocks"]["image"]
    assert figure["status"] == "unresolved"
    assert figure["reason"] == "visual_description_unverified"
    assert figure["description_provenance"] == "generated_unverified"
    assert "image" not in doc["typed_evidence_ids"]


def test_formula_reuses_the_adjacent_source_defined_symbols():
    doc = chunk(
        {"id": "form", "type": "formula", "bbox": [20, 75, 70, 86], "content": "y = mx + c"},
        {"id": "prose", "type": "paragraph", "bbox": [10, 50, 120, 70],
         "content": "Where m is the slope and c is the intercept. We measured both."},
    )
    formula = next(row for row in build_embedding_inputs(doc)["inputs"] if row["type"] == "formula")
    assert "Where m is the slope and c is the intercept." in formula["text"]
    assert "We measured both." not in formula["text"]
    assert {"kind": "referred_to_by", "target_id": "prose", "strength": "proximity"} in formula["relationships"]


def test_embedding_part_does_not_invent_a_separator_outside_its_source_spans():
    from phase2.embedding.preparation.budget import _narrative_parts

    blocks = {"a": {"content": "One."}, "b": {"content": "Two. Next."}}
    spans = [{"block_id": "a", "start": 0, "end": 4}, {"block_id": "b", "start": 0, "end": 10}]
    parts = list(_narrative_parts(spans, blocks, 8))
    assert parts[0] == ("One.", [spans[0]])


def test_explicit_alphabetic_number_targets_the_correct_appendix_equation():
    doc = chunk(
        {"id": "main", "type": "heading", "level": 1, "content": "Results"},
        {"id": "prose", "type": "paragraph", "content": "See Eq. (A1) for the full derivation."},
        {"id": "app", "type": "heading", "level": 1, "content": "Appendix A. Proof"},
        {"id": "eq", "type": "formula", "page": 2, "label": "A1", "content": "x = y + 1"},
    )
    record = next(item for item in build_embedding_inputs(doc)["inputs"] if item["type"] == "narrative")
    assert {"kind": "explicit_reference", "target_id": "eq", "strength": "explicit"} in record["relationships"]


def test_hash_shaped_values_do_not_verify_an_unbound_visual_description():
    from phase1.publication.coverage import classify_block

    block = {"id": "fig", "type": "figure", "page": 1, "bbox": [10, 10, 20, 20]}
    figures = {"fig": {"figure_id": "fig", "page": 1, "source_version": "v1",
                       "description": "A contrived description.",
                       "verification": {"kind": "source_transcription", "pdf_sha256": "0" * 64,
                                        "crop_sha256": "1" * 64}}}
    assert classify_block(block, figures, "v1", attach_description=True) == (
        "unresolved", "visual_description_unverified",
    )


def test_formula_commands_do_not_count_as_defined_symbols():
    doc = chunk(
        {"id": "form", "type": "formula", "bbox": [20, 75, 70, 86], "content": r"\frac{x}{y}=z"},
        {"id": "body", "type": "paragraph", "bbox": [10, 50, 120, 70],
         "content": "Where a is the reported value."},
    )
    formula = next(row for row in build_embedding_inputs(doc)["inputs"] if row["type"] == "formula")
    assert "reported value" not in formula["text"]


def test_structured_caption_value_does_not_abort_an_unresolved_figure():
    doc = chunk(
        {"id": "body", "type": "paragraph", "content": "See Figure 1."},
        {"id": "fig", "type": "figure", "caption": {"content": "Figure 1"}},
    )
    manifest = build_embedding_inputs(doc)
    assert [row["status"] for row in manifest["inputs"]] == ["eligible", "excluded"]


def test_positioned_display_requires_verified_expression_structure():
    doc = chunk(
        {"id": "positioned", "type": "formula", "label": "2",
         "content": "     N\ny =  X  x\n    i=1", "formula_provenance": "source_positioned_glyphs"},
        {"id": "structured", "type": "formula", "content": r"$$y=\sum_{i=1}^N x_i$$"},
    )
    records = {row["source"]["anchor_id"]: row for row in build_embedding_inputs(doc)["inputs"]}
    assert records["positioned"]["reason"] == "formula_structure_unverified"
    assert records["positioned"]["text"] is None
    assert records["structured"]["status"] == "eligible"

    # A schema 2.0 artifact built before the publication guard can still be read.
    doc["blocks"]["positioned"]["status"] = "evidence"
    doc["blocks"]["positioned"].pop("reason")
    doc["typed_evidence_ids"].append("positioned")
    doc["unresolved"] = []
    old_records = {row["source"]["anchor_id"]: row for row in build_embedding_inputs(doc)["inputs"]}
    assert old_records["positioned"]["reason"] == "formula_structure_unverified"
    assert old_records["positioned"]["text"] is None


def test_corrupt_pdf_glyphs_do_not_enter_narrative_inputs():
    doc = chunk({"id": "damaged", "type": "paragraph", "content": "Terms satisfy x = \ue000."})
    records = build_embedding_inputs(doc)["inputs"]
    assert all(row["text"] is None for row in records)
    assert "damaged" in {row["source"]["anchor_id"] for row in records}
