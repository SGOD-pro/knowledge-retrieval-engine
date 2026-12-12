"""Tests for Converse toolConfig, strict JSON/fence fallback, flattened tables, and 1706.03762v7 replay."""

from dataclasses import replace
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

from PIL import Image
from pypdf import PdfReader
import pytest

from aws.bedrock import BedrockClient
from phase1.extraction.odl import ODLExtractionResult, _pages
from phase1.repair.provider_responses import parse_repair_json
from phase1.repair.service import PDFRepair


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
    from phase1.repair.verification import verify_source_patch
    from phase1.repair.contracts import RepairPatch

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


PDF_PATH = Path(__file__).resolve().parents[3] / "data/academic_research/1706.03762v7.pdf"
ODL_PATH = Path(__file__).resolve().parents[1] / "fixtures/1706.03762v7_odl.json.gz"

# Transcribed from the typeset equations on physical page 6.
EXPECTED_EQUATIONS = (
    r"PE_{(pos,2i)} = \sin(pos/10000^{2i/d_{model}})",
    r"PE_{(pos,2i+1)} = \cos(pos/10000^{2i/d_{model}})",
)
FRACTION_PROPOSAL = (
    r"\[P\!E_{(pos, 2i)}=\operatorname{sin}\left(\frac{pos}{10000^{\frac{2i}{d_{\mathrm{model}}}}}\right)\]"
    "\n"
    r"\[PE_{(pos, 2i+1)}=\cos\left(\dfrac{pos}{10000^{2i/d_{\text{model}}}}\right)\]"
)
EXPECTED_HEADINGS = (
    (2, "5 Training", "This section describes the training regime for our models."),
    (3, "5.4 Regularization", "We employ three types of regularization during training:"),
)
CAPTION_STARTS = {
    13: "Figure 3: An example of the attention mechanism following long-distance dependencies",
    14: "Figure 4: Two attention heads, also in layer 5 of 6, apparently involved in anaphora resolution.",
    15: "Figure 5: Many of the attention heads exhibit behaviour that seems related to the structure of the sentence.",
}
TABLE_ROWS = {
    "table-170": (
        ("Self-Attention", "O(n^{2} · d)", "O(1)", "O(1)"),
        ("Recurrent", "O(n · d^{2})", "O(n)", "O(n)"),
        ("Convolutional", "O(k · n · d^{2})", "O(1)", "O(log_{k}(n))"),
        ("Self-Attention (restricted)", "O(r · n · d)", "O(1)", "O(n/r)"),
    ),
    "table-234": (
        ("ByteNet [18]", "23.75", "", "", ""),
        ("Deep-Att + PosUnk [39]", "", "39.2", "", "1.0 · 10^{20}"),
        ("GNMT + RL [38]", "24.6", "39.92", "2.3 · 10^{19}", "1.4 · 10^{20}"),
        ("ConvS2S [9]", "25.16", "40.46", "9.6 · 10^{18}", "1.5 · 10^{20}"),
        ("MoE [32]", "26.03", "40.56", "2.0 · 10^{19}", "1.2 · 10^{20}"),
        ("Deep-Att + PosUnk Ensemble [39]", "", "40.4", "", "8.0 · 10^{20}"),
        ("GNMT + RL Ensemble [38]", "26.30", "41.16", "1.8 · 10^{20}", "1.1 · 10^{21}"),
        ("ConvS2S Ensemble [9]", "26.36", "41.29", "7.7 · 10^{19}", "1.2 · 10^{21}"),
        ("Transformer (base model)", "27.3", "38.1", "3.3 · 10^{18}"),
        ("Transformer (big)", "28.4", "41.8", "2.3 · 10^{19}"),
    ),
}


def load_paper_extraction():
    item = json.loads(gzip.decompress(ODL_PATH.read_bytes()))
    elements = item["elements"]
    return ODLExtractionResult(
        "1706.03762v7", item["markdown"], elements, item["assets"], item,
        {"pages": sorted(_pages(elements))}, source_version="replay-v1",
    )


class PaperReplayRuntime:
    def __init__(self, formula=FRACTION_PROPOSAL):
        self.formula = formula
        self.fragment_images = {}

    def converse(self, **kwargs):
        prompt = kwargs["messages"][0]["content"][0]["text"]
        if "nova-micro" in kwargs["modelId"]:
            # Replay a model that assigns levels but leaves merged text intact.
            patches = [
                {"target_id": h["target_id"], "level": 2 if h["text"].startswith("5 Training") else h["level"],
                 "title": h["text"]}
                for h in json.loads(prompt)
            ]
            return _tool_response("submit_heading_repairs", {"patches": patches}, in_tok=400, out_tok=90)
        if not prompt.startswith("{"):
            return _text_response("Boxes and arrows connect the labeled stages.", in_tok=1400, out_tok=20)
        meta = json.loads(prompt)
        if "fragments" in meta:
            image = kwargs["messages"][0]["content"][1]["image"]["source"]["bytes"]
            self.fragment_images[meta["page"]] = sha256(image).hexdigest()
            descriptions = {
                13: "Colored lines fan out from ‘making’ toward ‘more’ and ‘difficult’.",
                14: "The upper plot shows many connections. The lower plot links ‘its’ strongly to ‘Law’ and ‘application’.",
                15: "Green links fill the upper plot, while red links fill the lower plot.",
            }
            return _tool_response("submit_fragment_batch_repair", {"patches": [
                {"status": "repaired", "target_id": fragment["target_id"], "replacement": descriptions[meta["page"]]}
                for fragment in meta["fragments"]
            ]}, in_tok=1600, out_tok=80)
        assert meta["kind"] == "formula", meta
        image = kwargs["messages"][0]["content"][1]["image"]["source"]["bytes"]
        with Image.open(BytesIO(image)) as crop:
            self.formula_crop_size = crop.size
        return _tool_response("submit_region_repair", {
            "status": "repaired",
            **{key: meta[key] for key in ("target_id", "workspace_id", "source_version", "kind")},
            "replacement": self.formula,
            "evidence_text": "Model evidence is deliberately irrelevant.",
        }, in_tok=1200, out_tok=110)


def repair_paper(runtime=None, *, budget=None):
    # The archived ODL image URLs are unnecessary when the original PDF is available.
    extraction = replace(load_paper_extraction(), image_s3_keys=[])
    factory = (lambda: BedrockClient(runtime)) if runtime is not None else BedrockClient
    return PDFRepair(factory).repair(
        extraction, source_pdf=PDF_PATH, workspace_id="phase-one-verification",
        stubbed=runtime is not None, budget=budget,
    )


@pytest.fixture(scope="module")
def paper_replay():
    runtime = PaperReplayRuntime()
    return repair_paper(runtime), runtime


def assert_paper_equations(result):
    block = next(block for block in result.blocks if block["id"] == "formula-183")
    assert block["type"] == "formula" and block["page"] == 6
    expected = "\n\n".join(f"$$\n{equation}\n$$" for equation in EXPECTED_EQUATIONS)
    assert block["content"] == expected
    assert f"\n{expected}\n\nwhere pos is the position" in result.markdown
    assert not any("100002i" in str(block["content"]) for block in result.blocks)
    outcome = next(row for row in result.target_outcomes if row["target_id"] == "formula-183")
    assert outcome["accepted"], outcome


def test_paper_publishes_both_source_equations(paper_replay):
    result, runtime = paper_replay
    assert_paper_equations(result)
    assert not hasattr(runtime, "formula_crop_size")
    assert all(call.repair_kind != "formula" for call in result.telemetry.call_records)


@pytest.mark.parametrize(("old", "new"), [
    ("pos,2i+1", "pos,2i"),
    ("^{2i/d_", "^{i/d_"),
    (r"10000^{2i/d_{model}}", r"10000^{2i}/d_{model}"),
    (r"pos/10000^{2i/d_{model}}", r"10000^{2i/d_{model}}/pos"),
    (r"2i/d_{model}", r"2i/(d_{model}+1)"),
    (r"\cos", r"\sin"),
    (r"10000^{2i/d_{model}}", r"10000(2i/d_{model})"),
    (r"10000^", r"1000^"),
    (r",\quad " + EXPECTED_EQUATIONS[1], ""),
], ids=["index", "exponent", "exponent-grouping", "division", "denominator", "function",
        "missing-power", "base", "missing-equation"])
def test_paper_rejects_mathematically_wrong_equation_proposals(old, new):
    valid = "$$" + r",\quad ".join(EXPECTED_EQUATIONS) + "$$"
    proposal = valid.replace(old, new, 1)
    assert proposal != valid
    from phase1.repair.contracts import RepairPatch
    from phase1.repair.verification import verify_source_patch

    raw = load_paper_extraction().markdown.splitlines()[182:191]
    assert not verify_source_patch(
        RepairPatch("f", "ws", "v1", "formula", proposal), "\n".join(raw),
        expected_target_id="f", expected_workspace_id="ws", expected_source_version="v1",
    )[0]


def assert_paper_figures(result):
    pdf = PdfReader(PDF_PATH)
    figures = [row for row in result.figure_descriptions.values() if row["page"] in CAPTION_STARTS]
    assert sorted(row["page"] for row in figures) == [13, 14, 15]
    for row in figures:
        caption = row["caption"]
        assert caption.startswith(CAPTION_STARTS[row["page"]])
        source = " ".join(pdf.pages[row["page"] - 1].extract_text().split())
        assert caption == source[source.index(CAPTION_STARTS[row["page"]]):].removesuffix(f" {row['page']}")
        description = row["description"]
        assert description and description not in caption
        rendered = f"> **Image description (AI-generated):** {description}"
        assert f"{rendered}\n\n{caption}" in result.markdown
        assert result.markdown.count(rendered) == 1
        block = next(block for block in result.blocks if block["id"] == row["figure_id"])
        assert (block["type"], block["page"], block["content"], block["caption"]) == (
            "figure", row["page"], rendered, caption,
        )
    appendix = result.markdown.split("Fast and accurate shift-reduce constituent parsing.", 1)[1]
    assert appendix.count("> **Image description (AI-generated):**") == 3
    assert re.search(r"^#{1,6} .*Input.Input", appendix, re.MULTILINE) is None
    assert not any("Input-Input" in str(block["content"]) for block in result.blocks if block["type"] == "heading")
    assert "Fast and accurate shift-reduce constituent parsing." in result.markdown


def assert_visible_figure_details(result):
    descriptions = {
        row["page"]: row["description"].lower()
        for row in result.figure_descriptions.values() if row["page"] in CAPTION_STARTS
    }
    # Visual checks from the figures themselves, independent of the replay responses.
    assert "making" in descriptions[13] and ("more" in descriptions[13] or "difficult" in descriptions[13])
    assert ("upper" in descriptions[14] or "top" in descriptions[14]) and (
        "lower" in descriptions[14] or "bottom" in descriptions[14]
    )
    assert "its" in descriptions[14] and ("law" in descriptions[14] or "application" in descriptions[14])
    assert "green" in descriptions[15] and "red" in descriptions[15]


def test_paper_publishes_one_description_per_source_caption(paper_replay):
    result, runtime = paper_replay
    assert_paper_figures(result)
    assert_visible_figure_details(result)
    for record in result.figure_descriptions.values():
        if record["page"] in CAPTION_STARTS:
            assert record["generation_origin"] == "source_page"
            assert record["image_sha256"] == runtime.fragment_images[record["page"]]
            assert "crop_sha256" not in record and "verification" not in record


def assert_paper_headings(result):
    for level, title, body in EXPECTED_HEADINGS:
        assert f"\n{'#' * level} {title}\n\n{body}\n" in result.markdown
        assert [(h["level"], h["text"]) for h in result.headings if h["text"].startswith(title + " ") or h["text"] == title] == [(level, title)]
        assert [b["type"] for b in result.blocks if b["content"] == title] == ["heading"]
        assert [b["type"] for b in result.blocks if b["content"] == body] == ["paragraph"]
        assert all(b["content"] != f"{title} {body}" for b in result.blocks)
    assert "Residual Dropout We apply dropout" in result.markdown


def test_paper_publishes_exact_source_headings(paper_replay):
    assert_paper_headings(paper_replay[0])


def assert_paper_tables_and_usage(result):
    for table_id, rows in TABLE_ROWS.items():
        table = next(block for block in result.blocks if block["id"] == table_id)
        assert tuple(tuple(cell["text"] for cell in row) for row in table["rows"]) == rows
        assert result.markdown.count(table["content"]) == 1
        assert next(row for row in result.target_outcomes if row["target_id"] == table_id)["path"] == "source_word_positions"
    assert table["headers"] == ("Model", "BLEU EN-DE", "BLEU EN-FR", "Training Cost (FLOPs) EN-DE", "Training Cost (FLOPs) EN-FR")
    assert [[cell["colspan"] for cell in row] for row in table["rows"][-2:]] == [[1, 1, 1, 2]] * 2
    assert '<td colspan="2">3.3 · 10^{18}</td>' in result.markdown
    assert '<td colspan="2">2.3 · 10^{19}</td>' in result.markdown
    outcomes = {row["target_id"]: row for row in result.target_outcomes}
    calls = result.telemetry.call_records
    fragment_calls = [call for call in calls if call.repair_kind == "key_value"]
    assert sorted({outcomes[target]["page"] for target in call.target_ids}.pop() for call in fragment_calls) == [13, 14, 15]
    assert all(len({outcomes[target]["page"] for target in call.target_ids}) == 1 for call in fragment_calls)
    assert all(call.repair_kind != "table" for call in calls)
    assert not any(
        "Operations Self-Attention" in str(block["content"]) or "EN-DE EN-FR EN-DE EN-FR ByteNet" in str(block["content"])
        for block in result.blocks
    )


def test_paper_keeps_complete_tables_and_page_batches(paper_replay):
    assert_paper_tables_and_usage(paper_replay[0])


def test_cli_budget_blocks_over_budget_request_before_bedrock(tmp_path, monkeypatch):
    from phase1.repair import cli as pdf_repair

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
    from phase1.repair.contracts import RepairPatch
    from phase1.repair.verification import verify_source_patch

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
    assert not ok and reason == "formula_structure_mismatch"

