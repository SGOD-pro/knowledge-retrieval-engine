"""Tests for Converse toolConfig, strict JSON/fence fallback, flattened tables, and 1706.03762v7 replay."""

import gzip
import json
from pathlib import Path

from aws.bedrock import BedrockClient
from phase1.pdf_extractor import ODLExtractionResult, _pages
from phase1.pdf_repair import PDFRepair, parse_repair_json


def _tool_response(name: str, payload: dict, *, in_tok: int = 100, out_tok: int = 30) -> dict:
    return {
        "output": {"message": {"content": [{"toolUse": {"toolUseId": "t1", "name": name, "input": payload}}]}},
        "usage": {"inputTokens": in_tok, "outputTokens": out_tok},
        "stopReason": "tool_use",
    }


def _text_response(text: str, *, in_tok: int = 100, out_tok: int = 30) -> dict:
    return {
        "output": {"message": {"content": [{"text": text}]}},
        "usage": {"inputTokens": in_tok, "outputTokens": out_tok},
        "stopReason": "end_turn",
    }


def test_parse_repair_json_modes_and_rejections():
    # Valid toolUse
    ok, err = parse_repair_json("", tool_use={"name": "submit_region_repair", "input": {"status": "repaired"}}, expected_tool_name="submit_region_repair")
    assert ok == {"status": "repaired"} and err is None

    # Wrong tool name
    bad, err = parse_repair_json("", tool_use={"name": "other_tool", "input": {}}, expected_tool_name="submit_region_repair")
    assert bad is None and err == "wrong_tool_name"

    # Plain JSON
    ok, err = parse_repair_json('  {"patches": []}  ')
    assert ok == {"patches": []} and err is None

    # Single anchored full-response fence
    ok, err = parse_repair_json("```json\n{\"patches\": []}\n```")
    assert ok == {"patches": []} and err is None

    # Reject trailing prose, duplicate keys, and truncated JSON
    assert parse_repair_json('{"a": 1}\nHere is your JSON.')[0] is None
    assert parse_repair_json('{"a": 1, "a": 2}')[1] == "duplicate_key"
    assert parse_repair_json('{"patches": [{"target_id": "h1"')[1] == "malformed_or_truncated_json"


def test_prose_mention_of_table_does_not_trigger_repair():
    md = "# Section\n\nAs noted in Table 1, self-attention is O(1) sequential operations.\n"
    extraction = ODLExtractionResult("doc", md, [{"type": "heading", "content": "Section", "page number": 1}], [], {}, {"pages": [1]})
    repair = PDFRepair(lambda: (_ for _ in ()).throw(AssertionError("Bedrock should not be called")))
    res = repair.repair(extraction, stubbed=True)
    assert res.markdown == md
    assert res.telemetry is not None and res.telemetry.calls_attempted == 0


def test_forged_evidence_text_is_rejected_by_source_only_verification(tmp_path):
    from phase1.repair_verifier import verify_source_patch
    from phase1.repair_models import RepairPatch

    patch = RepairPatch(
        target_id="table-1",
        workspace_id="ws",
        source_version="v1",
        kind="table",
        replacement="| Model | BLEU |\n| --- | --- |\n| Transformer | 99.9 |",
        evidence_text="Transformer 99.9",  # Forged! 99.9 is not in original or PDF
    )
    ok, reason = verify_source_patch(
        patch,
        "Table 1: Model BLEU\nTransformer 28.4",
        expected_target_id="table-1",
        expected_workspace_id="ws",
        expected_source_version="v1",
        independent_source_text="Transformer 28.4",
    )
    assert not ok and reason == "ungrounded_numeric_value"


def test_1706_03762v7_offline_replay_recovers_headings_equations_and_tables():
    repo_root = Path(__file__).resolve().parents[2]
    odl_path = Path(__file__).parent / "fixtures/1706.03762v7_odl.json.gz"
    pdf_path = repo_root / "data/academic_research/1706.03762v7.pdf"
    if not odl_path.exists():
        import pytest
        pytest.skip("1706.03762v7_odl.json.gz fixture not present on disk")
    item = json.loads(gzip.decompress(odl_path.read_bytes()))
    elems = item["elements"]
    extraction = ODLExtractionResult(
        "1706.03762v7",
        item["markdown"],
        elems,
        item["assets"],
        item,
        {"pages": sorted(_pages(elems))},
        source_version="replay-v1",
    )
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16

    class ReplayRuntime:
        def converse(self, **kwargs):
            model = kwargs["modelId"]
            txt = kwargs["messages"][0]["content"][0]["text"]
            if "nova-micro" in model:
                items = json.loads(txt)
                patches = []
                for h in items:
                    t = h["text"]
                    if t.startswith("5 Training"):
                        patches.append({"target_id": h["target_id"], "level": 2, "title": "5 Training"})
                    elif t.startswith("5.4 Regularization"):
                        patches.append({"target_id": h["target_id"], "level": 3, "title": "5.4 Regularization"})
                    elif t == "Attention Is All You Need":
                        patches.append({"target_id": h["target_id"], "level": 1, "title": t})
                return _tool_response("submit_heading_repairs", {"patches": patches}, in_tok=400, out_tok=90)
            if txt.startswith("{"):
                meta = json.loads(txt)
                if "fragments" in meta:
                    patches = [
                        {
                            "status": "repaired",
                            "target_id": f["target_id"],
                            "replacement": f"> **Figure labels ({f['target_id']}):** {f['suspect_text'].splitlines()[0]}",
                        }
                        for f in meta["fragments"]
                    ]
                    return _tool_response("submit_fragment_batch_repair", {"patches": patches}, in_tok=1600, out_tok=80)
                kind = meta["kind"]
                if kind == "formula":
                    rep = "$$PE_{(pos,2i)} = \\sin(pos/10000^{2i/d_{model}}),\\quad PE_{(pos,2i+1)} = \\cos(pos/10000^{2i/d_{model}})$$"
                    ev = "PE(pos,2i) sin 10000 2i model PE(pos,2i+1) cos"
                elif "Table 1:" in meta["suspect_text"]:
                    rep = "| Layer Type | Complexity per Layer | Sequential Operations | Maximum Path Length |\n| --- | --- | --- | --- |\n| Self-Attention | O(n2 · d) | O(1) | O(1) |"
                    ev = "Layer Type Complexity per Layer Sequential Operations Maximum Path Length Self-Attention O(n2 · d) O(1) O(1)"
                else:
                    rep = "| Model | EN-DE BLEU | EN-FR BLEU |\n| --- | --- | --- |\n| Transformer (base model) | 27.3 | 38.1 |\n| Transformer (big) | 28.4 | 41.8 |"
                    ev = "Model EN-DE EN-FR Transformer (base model) 27.3 38.1 Transformer (big) 28.4 41.8"
                return _tool_response("submit_region_repair", {
                    "status": "repaired",
                    "target_id": meta["target_id"],
                    "workspace_id": meta["workspace_id"],
                    "source_version": meta["source_version"],
                    "kind": kind,
                    "replacement": rep,
                    "evidence_text": ev,
                }, in_tok=1200, out_tok=110)
            return _text_response("Transformer architecture diagram.", in_tok=1400, out_tok=20)

    res = PDFRepair(lambda: BedrockClient(ReplayRuntime()), load_image=lambda _: png).repair(
        extraction,
        source_pdf=pdf_path,
        workspace_id="replay-ws",
        source_version="replay-v1",
        stubbed=True,
    )
    assert "# Attention Is All You Need" in res.markdown
    assert "## 5 Training" in res.markdown
    assert "### 5.4 Regularization" in res.markdown
    assert "PE_{(pos,2i)}" in res.markdown and "PE_{(pos,2i+1)}" in res.markdown
    assert "| Layer Type | Complexity per Layer |" in res.markdown
    assert "<th>Training Cost (FLOPs) EN-DE</th><th>Training Cost (FLOPs) EN-FR</th>" in res.markdown
    assert '<td colspan="2">2.3 · 10^{19}</td>' in res.markdown
    for table_id, row_count in (("table-170", 4), ("table-234", 10)):
        table = next(block for block in res.blocks if block["id"] == table_id)
        assert len(table["rows"]) == row_count
        assert table["content"] in res.markdown
        assert next(row for row in res.target_outcomes if row["target_id"] == table_id)["path"] == "source_word_positions"
    assert "Residual Dropout We apply dropout" in res.markdown
    assert res.markdown.count("> **Image description (AI-generated):**") == 3
    assert len(extraction.page_metadata["pages"]) == 15
    assert res.telemetry is not None
    print("\n" + res.telemetry.format_summary())


def test_cli_budget_blocks_over_budget_request_before_bedrock(tmp_path, monkeypatch):
    from phase1 import pdf_repair

    called = []

    class FakeRuntime:
        def converse(self, **kwargs):
            called.append(kwargs)
            return _text_response("ok")

    monkeypatch.setattr(pdf_repair, "AWSClient", lambda: object())
    monkeypatch.setattr(
        pdf_repair.PDFExtractor,
        "extract_pdf",
        lambda self, *a, **kw: ODLExtractionResult(
            "doc-cli",
            "# Title\n\n###### Ambiguous\n",
            [{"type": "heading", "content": "Ambiguous", "page number": 1}],
            [],
            {},
            {"pages": [1]},
        ),
    )
    out_md = tmp_path / "out.md"
    try:
        pdf_repair.main(
            ["--s3-key", "uploads/ws/doc/a.pdf", "--output", str(out_md), "--max-calls", "0"],
            bedrock_factory=lambda: BedrockClient(FakeRuntime()),
        )
    except SystemExit:
        pass
    assert called == []


def test_formula_order_mismatch_is_rejected():
    from phase1.repair_models import RepairPatch
    from phase1.repair_verifier import verify_source_patch

    patch = RepairPatch(
        target_id="formula-1",
        workspace_id="ws",
        source_version="v1",
        kind="formula",
        replacement="$$cos(pos/10000) = PE(pos, 2i)$$",  # rearranged: cos before PE
    )
    ok, reason = verify_source_patch(
        patch,
        "PE(pos,2i) = sin(pos/100002i/d)",
        expected_target_id="formula-1",
        expected_workspace_id="ws",
        expected_source_version="v1",
    )
    assert not ok and reason == "formula_order_mismatch"

