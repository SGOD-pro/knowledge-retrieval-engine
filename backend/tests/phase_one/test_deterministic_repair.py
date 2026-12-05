"""Unit tests for deterministic-first repair rules (R01-R14) and Phase 1 verification gates."""

from unittest.mock import MagicMock

from phase1.coverage import classify_block
from phase1.deterministic_repair import resolve_proposals, run_deterministic_repair
from phase1.deterministic_rules import RuleProposal
from phase1.pdf_extractor import ODLExtractionResult
from phase1.pdf_repair import PDFRepair
from phase1.publication import align_lines, reconcile_markdown
from phase1.repair_models import RepairPatch
from phase1.repair_verifier import verify_source_patch


def test_r01_broken_numbered_list_headings_converted_and_real_headings_preserved():
    lines = [
        "# 1. First item\n",
        "# 2. Second item\n",
        "# 3. Third item\n",
        "## 1 Introduction\n",
    ]
    report = run_deterministic_repair(lines, [])
    edits = {s: rep for s, _, rep in report.range_edits}
    assert edits[0] == "- 1. First item\n"
    assert edits[1] == "- 2. Second item\n"
    assert edits[2] == "- 3. Third item\n"
    assert 3 not in edits


def test_r02_and_r05_caption_demotion_and_false_bullet_removal():
    lines = [
        "### Figure 3: Synthetic Dataset\n",
        "- Table 1: Summary of metrics.\n",
        "- Real list item\n",
    ]
    report = run_deterministic_repair(lines, [])
    edits = {s: rep for s, _, rep in report.range_edits}
    assert edits[0] == "Figure 3: Synthetic Dataset\n"
    assert edits[1] == "Table 1: Summary of metrics.\n"
    assert 2 not in edits


def test_r03_r04_r06_paragraph_continuity_and_footnote_guard():
    blocks = [
        {"id": "p1", "type": "paragraph", "page": 1, "bbox": [72, 100, 300, 120], "content": "The model attends to"},
        {"id": "p2", "type": "paragraph", "page": 1, "bbox": [74, 130, 300, 150], "content": "all tokens in parallel."},
        {"id": "p3", "type": "paragraph", "page": 1, "bbox": [72, 160, 300, 180], "content": "Next page starts here"},
        {"id": "p4", "type": "paragraph", "page": 2, "bbox": [72, 100, 300, 120], "content": "continuing smoothly."},
        {"id": "fn1", "type": "paragraph", "page": 2, "bbox": [72, 700, 300, 720], "content": "*Equal contribution."},
    ]
    report = run_deterministic_repair([], blocks)
    by_rule = {(o.rule_id, o.target_id): o.reason for o in report.outcomes}
    assert by_rule[("R03", "p1")] == "same_column_continuation_verified"
    assert by_rule[("R04", "p3")] == "cross_page_continuation_verified"
    assert by_rule[("R06", "p4")] == "footnote_kept_separate"


def test_r07_r08_r09_visual_grid_ticks_and_repeated_headers():
    blocks = [
        {"id": "t-empty", "type": "table", "page": 3, "rows": [["", ""], ["", ""]], "headers": None},
        {"id": "ticks", "type": "caption", "page": 3, "content": "0 25 50 75 100 125 150"},
        {"id": "hf1", "type": "paragraph", "page": 1, "content": "Journal of ML 2026"},
        {"id": "hf2", "type": "paragraph", "page": 2, "content": "Journal of ML 2026"},
        {"id": "hf3", "type": "paragraph", "page": 3, "content": "Journal of ML 2026"},
    ]
    report = run_deterministic_repair([], blocks)
    assert report.block_updates["t-empty"]["exclusion_reason"] == "visual_grid_not_table"
    assert report.block_updates["ticks"]["figure_axis_ticks"] is True
    assert report.block_updates["hf1"]["running_header_footer"] is True


def test_r11_r12_r13_r14_normalization_and_dedup():
    lines = [
        "efﬁcient &amp; clean\n",
        "```\n",
        "code &amp; efﬁcient\n",
        "```\n",
        "Algorithm 1: Attention\n",
        "> **Image description (AI-generated):** A chart.\n",
        "> **Image description (AI-generated):** A chart.\n",
    ]
    report = run_deterministic_repair(lines, [])
    edits = {s: rep for s, _, rep in report.range_edits}
    assert edits[0] == "efficient & clean\n"
    assert 2 not in edits  # inside code fence must stay untouched
    assert edits[6] == ""  # duplicate AI description removed
    assert any(o.rule_id == "R13" for o in report.outcomes)


def test_conflict_resolution_rejects_lower_priority_overlap():
    p_high = RuleProposal("R10", "t1", "table", 2, 5, "high\n", priority=90)
    p_low = RuleProposal("R01", "l1", "list_item", 3, 4, "low\n", priority=50)
    edits, resolved, conflicts = resolve_proposals([p_low, p_high])
    assert len(edits) == 1
    assert resolved == {"t1"}
    assert len(conflicts) == 1
    assert conflicts[0].status == "rejected"
    assert conflicts[0].reason == "conflict_overlap"


def test_publication_aligns_semantic_odl_heading_levels_and_nested_lists():
    lines = ["# Paper Title", "## Abstract", "1. First", "Continuation", "2. Second", "3. Third"]
    blocks = [
        {"id": "h1", "type": "heading", "level": "Doctitle", "content": "Paper Title"},
        {"id": "h2", "type": "heading", "level": "Subtitle", "content": "Abstract"},
        {"id": "lst", "type": "list", "child_ids": ["i1", "p1", "i2", "i3"]},
        {"id": "i1", "type": "heading", "content": "1. First"},
        {"id": "p1", "type": "paragraph", "content": "Continuation"},
        {"id": "i2", "type": "heading", "content": "2. Second"},
        {"id": "i3", "type": "heading", "content": "3. Third"},
    ]
    anchors = align_lines(blocks, lines, dict(enumerate(lines)))
    assert anchors[0] == 0
    assert anchors[1] == 1
    md, reconciled = reconcile_markdown("\n".join(lines), blocks)
    by_id = {b["id"]: b for b in reconciled}
    assert by_id["h1"]["level"] == 1
    assert by_id["h2"]["level"] == 2
    assert by_id["i1"]["type"] == "list item"
    assert "- 1. First" in md


def test_coverage_rejects_empty_cell_table_grid():
    empty_table = {"id": "t1", "type": "table", "page": 3, "rows": [["", ""]], "headers": None}
    real_table = {"id": "t2", "type": "table", "page": 3, "rows": [[{"text": "95.0"}]], "headers": ["Acc"]}
    assert classify_block(empty_table, {}, "v1") == ("unresolved", "table_cells_empty")
    assert classify_block(real_table, {}, "v1") == ("evidence", None)


def test_verifier_supports_html_tables_and_rejects_operator_or_paragraph_loss():
    html_patch = RepairPatch("t1", "ws", "v1", "table", "<table><thead><tr><th>A</th></tr></thead><tbody><tr><td colspan=\"1\">42</td></tr></tbody></table>")
    ok, reason = verify_source_patch(
        html_patch, "A 42", expected_target_id="t1", expected_workspace_id="ws", expected_source_version="v1",
    )
    assert ok and reason is None

    bad_para = RepairPatch("p1", "ws", "v1", "paragraph", "shortened text")
    ok2, reason2 = verify_source_patch(
        bad_para, "shortened original text", expected_target_id="p1", expected_workspace_id="ws", expected_source_version="v1",
    )
    assert not ok2 and reason2 == "paragraph_content_loss"


def test_deterministic_only_mode_makes_zero_bedrock_calls():
    factory = MagicMock()
    extraction = ODLExtractionResult(
        document_id="doc-1",
        markdown="# Title\n\n### Figure 1: Chart\n",
        elements=[
            {"id": "h1", "type": "heading", "level": "Doctitle", "page number": 1, "content": "Title"},
            {"id": "f1", "type": "heading", "level": "Subtitle", "page number": 1, "content": "Figure 1: Chart"},
        ],
        image_s3_keys=[],
        raw_json={},
        page_metadata={"reported_page_count": 1},
        source_version="v1",
    )
    result = PDFRepair(factory).repair(extraction, deterministic_only=True)
    factory.assert_not_called()
    assert result.telemetry is not None
    assert result.telemetry.calls_attempted == 0
    assert "Figure 1: Chart" in result.markdown
    assert "### Figure 1: Chart" not in result.markdown
