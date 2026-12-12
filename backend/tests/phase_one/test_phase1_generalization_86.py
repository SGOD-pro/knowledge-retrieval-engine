"""Regression tests for the generalized Phase 1 fixes across the 86 live PDF exclusions."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

from pypdf import PdfWriter

from phase1.publication.coverage import classify_block
from phase1.publication.repaired import project_repair
from phase1.publication.source_displays import recover_numbered_displays
from phase1.publication.source_sections import restore_source_sections
from phase1.repair.contracts import HeadingProposal, RepairPatch, _DamagedRegion, _Heading
from phase1.repair.deterministic.service import DeterministicRepairReport
from phase1.repair.line_detection import record_unaligned_figures
from phase1.repair.plan import FigureTargets, RepairChanges, RepairPlan
from phase1.repair.region_detection import add_missing_pages
from phase1.repair.structure.layout import PageLayout, SourceText
from phase1.repair.structure.positioned_tables import table_from_caption
from phase1.repair.verification import verify_source_patch
from phase1.repair.vision.rendering import PdfPageInfo
from phase2.embedding.admission import STRUCTURAL_EXCLUSION_REASONS


def _span(text: str, x: float, y: float, w: float = 20.0, h: float = 10.0) -> SourceText:
    return SourceText(text=text, x=x, y=y, width=w, height=h)


def test_subtitle_heading_nfkc_caption_value_panel_and_anti_hallucination() -> None:
    height = 792.0
    layout = PageLayout(
        height=height,
        rows=(
            (_span("ﬁgure 1. Credit spreads", 72.0, 100.0, 120.0, 10.0),),
            (_span("42.5%", 72.0, 140.0, 35.0, 10.0),),
            (_span("Box 5.1. Survey", 72.0, 180.0, 95.0, 10.0),),
        ),
        horizontal_rules=(),
    )
    blocks = [
        {"id": "h-cap", "type": "heading", "level": "Subtitle", "page": 1, "content": "Figure 1. Credit spreads", "bbox": [72.0, height - 110.0, 192.0, height - 100.0]},
        {"id": "h-val", "type": "heading", "level": "Subtitle", "page": 1, "content": "42.5%", "bbox": [72.0, height - 150.0, 107.0, height - 140.0]},
        {"id": "h-box", "type": "heading", "level": "Subtitle", "page": 1, "content": "Box 5.1. Survey",
         "bbox": [72.0, height - 190.0, 167.0, height - 180.0], "parent_id": "box"},
        {"id": "h-unmatched", "type": "heading", "level": "Subtitle", "page": 1, "content": "Invented Title", "bbox": [72.0, height - 250.0, 167.0, height - 240.0]},
        {"id": "box", "type": "text block", "page": 1, "bbox": [60.0, 470.0, 200.0, 630.0],
         "child_ids": ["h-box"]},
    ]
    out = restore_source_sections(blocks, lambda _p: layout)
    assert out[0]["type"] == "caption" and "level" not in out[0]
    assert out[1]["type"] == "paragraph" and out[1]["heading_provenance"] == "source_demoted_value"
    assert out[2]["type"] == "paragraph" and out[2]["structural_role"] == "panel_heading"
    # Unmatched Subtitle stays unresolved rather than inventing a heading level.
    assert classify_block(out[3], {}, "sv1") == ("unresolved", "heading_alignment_missing")

    # Hallucinated heading or wrong heading level is rejected by verification.
    h = _Heading(line=1, level=2, text="1.1 Subheading", page=1, odl_level=2, target_id="h-1")
    assert h.repair_with(HeadingProposal(2, "Completely Hallucinated")) is None
    assert h.repair_with(HeadingProposal(5, "1.1 Subheading")) is None


def test_numbered_display_gap_pua_brackets_and_fabricated_operands() -> None:
    height = 792.0
    # Eq (12) with 11 pt gap (< 2.5 * 9 = 22.5 pt, >= 1.0 * 9 = 9 pt) and Eq (20) with tall PUA brackets.
    layout = PageLayout(
        height=height,
        rows=(
            (_span("r(x, y)", 150.0, 200.0, 40.0, 9.0), _span("=", 200.0, 200.0, 8.0, 9.0), _span("log p(y|x)", 220.0, 200.0, 60.0, 9.0), _span("(12)", 291.0, 200.0, 18.0, 9.0)),
            (_span("\uf8ee", 140.0, 300.0, 8.0, 20.0), _span("L(x)", 155.0, 305.0, 30.0, 9.0), _span("=", 190.0, 305.0, 8.0, 9.0), _span("0", 205.0, 305.0, 8.0, 9.0), _span("\uf8f9", 220.0, 300.0, 8.0, 20.0), _span("(20)", 250.0, 305.0, 18.0, 9.0)),
        ),
        horizontal_rules=(),
    )
    blocks = [
        {"id": "p-12", "type": "paragraph", "page": 15, "content": "r(x, y) = log p(y|x)", "bbox": [150.0, height - 209.0, 280.0, height - 200.0]},
        {"id": "display-15-20-30500", "type": "formula", "page": 15, "label": "20", "content": "L(x) = 0", "bbox": [155.0, height - 314.0, 268.0, height - 305.0], "formula_provenance": "source_positioned_glyphs"},
        {"id": "p-pua-left", "type": "paragraph", "page": 15, "content": "\uf8ee L(x)", "bbox": [140.0, height - 320.0, 185.0, height - 295.0]},
    ]
    out = recover_numbered_displays(blocks, lambda _p: layout)
    assert any(b.get("id", "").startswith("display-15-12-") for b in out)
    pua = next(b for b in out if b["id"] == "p-pua-left")
    assert pua.get("exclusion_reason") == "source_display_component"
    assert classify_block(pua, {}, "sv1") == ("excluded", "source_display_component")

    # Fabricated formula operands/numbers must fail source verification.
    patch = RepairPatch(
        target_id="f-1",
        workspace_id="ws-1",
        source_version="sv1",
        kind="formula",
        replacement="x = y + 999",
    )
    ok, reason = verify_source_patch(
        patch,
        "x = y + 1",
        expected_target_id="f-1",
        expected_workspace_id="ws-1",
        expected_source_version="sv1",
    )
    assert ok is False and reason is not None


def test_empty_right_edge_cell_without_source_context_and_borderless_prose_table() -> None:
    proof_sq = {
        "id": "tbl-proof",
        "type": "table",
        "page": 6,
        "bbox": [496.7, 475.2, 503.5, 482.0],
        "rows": [{"type": "table row", "cells": [{"type": "table cell", "kids": []}]}],
    }
    assert classify_block(proof_sq, {}, "sv1") == ("unresolved", "table_cells_empty")
    assert "proof_end_symbol" in STRUCTURAL_EXCLUSION_REASONS

    large_empty = {
        "id": "tbl-empty",
        "type": "table",
        "page": 6,
        "bbox": [72.0, 200.0, 500.0, 400.0],
        "rows": [{"type": "table row", "cells": [{"type": "table cell", "kids": []}]}],
    }
    assert classify_block(large_empty, {}, "sv1") == ("unresolved", "table_cells_empty")

    # Borderless prose comparison table below caption (Prompt, DPO, PPO).
    layout = PageLayout(
        height=792.0,
        rows=(
            (_span("Table 5: Qualitative comparison", 72.0, 100.0, 328.0, 10.0),),
            (_span("Prompt", 72.0, 120.0, 40.0, 10.0), _span("DPO", 180.0, 120.0, 30.0, 10.0), _span("PPO", 300.0, 120.0, 30.0, 10.0)),
            (_span("Summarize news", 72.0, 134.0, 80.0, 10.0), _span("Concise factual summary", 180.0, 134.0, 100.0, 10.0), _span("Verbose partial summary", 300.0, 134.0, 100.0, 10.0)),
            (_span("Explain code", 72.0, 148.0, 70.0, 10.0), _span("Clear step explanation", 180.0, 148.0, 100.0, 10.0), _span("Skipped edge cases", 300.0, 148.0, 95.0, 10.0)),
        ),
        horizontal_rules=(),
    )
    tbl = table_from_caption(layout, (72.0, 792.0 - 110.0, 400.0, 792.0 - 100.0))
    assert tbl is not None
    assert tbl.headers == ("Prompt", "DPO", "PPO")
    assert len(tbl.rows) == 2


def test_unaligned_image_crop_scheduling_and_fragment_bbox_preservation(tmp_path: Path) -> None:
    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n")
    source = SimpleNamespace(
        source_pdf=pdf_path,
        physical_pages={1: PdfPageInfo(page=1, mediabox=(0.0, 0.0, 612.0, 792.0), cropbox=(0.0, 0.0, 612.0, 792.0), rotation=0)},
        figure_blocks={
            "fig-onpage": {"id": "fig-onpage", "type": "image", "page": 1, "bbox": [72.0, 200.0, 300.0, 400.0], "content": ""},
            "fig-offpage": {"id": "fig-offpage", "type": "image", "page": 1, "bbox": [-50.0, 200.0, -10.0, 400.0], "content": ""},
        },
        page_layout=lambda _p: None,
    )
    targets = FigureTargets()
    changes = RepairChanges()
    record_unaligned_figures(source, targets, changes)
    assert "fig-onpage" in targets.source_figures
    assert "fig-offpage" not in targets.source_figures
    assert any(issue.target_id == "fig-offpage" and issue.reason == "figure_not_aligned_to_markdown" for issue in changes.issues)

    # Fragment description with reg.bbox=None preserves source ordinal bbox in project_repair.
    structured = [{
        "id": "10", "type": "paragraph", "page": 7, "bbox": [72.0, 100.0, 300.0, 250.0],
        "content": "Fragment text", "parent_id": None, "locator": {"page": 7, "bbox": [72.0, 100.0, 300.0, 250.0]},
    }]
    reg = _DamagedRegion(target_id="10", kind="image", start_line=0, end_line=1, suspect_text="Fragment text", page=7, bbox=None)
    proj = project_repair(
        final_markdown="Fragment text\n",
        region_origins={0: 1},
        conflicts=set(),
        edits={},
        matched_blocks={0: 0},
        structured=structured,
        det_report=DeterministicRepairReport(),
        unresolved_table_fragments={},
        all_regions=[reg],
        fragment_figures={},
        local_tables={},
        published_regions={"10": "> **Image description (AI-generated):** A chart."},
        positioned_tables={},
        geometric_figures={},
        figure_blocks={},
        page_layout=None,
        figure_descriptions={},
        document_id="doc-1",
        active_version=sha256(b"sv1").hexdigest()[:16],
        issues=[],
    )
    assert proj.blocks[0]["bbox"] == [72.0, 100.0, 300.0, 250.0]


def test_verified_blank_page_skips_missing_page_dispatch(tmp_path: Path) -> None:
    pdf_path = tmp_path / "blank.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=612.0, height=792.0)
    with pdf_path.open("wb") as fh:
        writer.write(fh)

    source = SimpleNamespace(
        source_pdf=pdf_path,
        physical_pages={1: PdfPageInfo(page=1, mediabox=(0.0, 0.0, 612.0, 792.0), cropbox=(0.0, 0.0, 612.0, 792.0), rotation=0)},
        pages_in_odl=set(),
        page_first_line={},
        lines=[],
        page_layout=lambda _p: PageLayout(height=792.0, rows=(), horizontal_rules=()),
    )
    plan = RepairPlan()
    add_missing_pages(source, plan)
    assert 1 in plan.verified_blank_pages
    assert plan.damaged_regions == []
