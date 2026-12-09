import json
from dataclasses import replace
from decimal import Decimal
from pathlib import Path

import pytest
from aws.bedrock import BedrockModelName, BedrockThrottled, BedrockToolUseError
from aws.payroll import Usage
from botocore.exceptions import ClientError
from phase1.repair.vision.qualification import (
    BoundedRegion,
    RepairKind,
    build_qualification_plan,
)
from phase1.repair.vision.qualification_dispatch import (
    VerifiedRepairCache,
    execute_qualification_batch,
    load_qualification_manifest,
)
from phase1.repair.vision.rendering import inspect_pdf_pages

REPO_ROOT = Path(__file__).resolve().parents[3]
MANIFEST = REPO_ROOT / "docs" / "reviews" / "2026-12-09-pdf-qualification-batch.json"
DATA_DIR = REPO_ROOT / "data"


class _FakeBedrock:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []

    def invoke(self, model, prompt, *, system=None, image=None, max_output_tokens=1024,
               temperature=0.0, tool_config=None, before_attempt=None):
        self.calls.append((model, prompt, image, tool_config))
        finish = before_attempt(0) if before_attempt is not None else None
        nxt = self._responses.pop(0)
        if isinstance(nxt, Exception):
            if finish is not None:
                finish(None, True)
            raise nxt
        if finish is not None:
            raw = {"usage": {"inputTokens": nxt.input_tokens, "outputTokens": nxt.output_tokens}}
            finish(raw, False)
        return nxt


def _reply(text="", *, tool_use=None, in_tok=320, out_tok=48, stop_reason="tool_use"):
    from aws.bedrock import BedrockResponse
    return BedrockResponse(
        text=text,
        input_tokens=in_tok,
        output_tokens=out_tok,
        max_output_tokens=256,
        model=BedrockModelName.NOVA_LITE,
        usage_status="reported",
        stop_reason=stop_reason,
        tool_use=tool_use,
    )


def _pdf_map(names):
    found = {}
    for name in names:
        matches = list(DATA_DIR.rglob(f"{name}.pdf"))
        if matches:
            found[name] = matches[0]
    return found


def test_pinned_manifest_dry_run_validates_hashes_and_optimizes_tokens():
    plans = load_qualification_manifest(MANIFEST)
    pdfs = _pdf_map(plans.keys())
    assert len(pdfs) == 6
    result = execute_qualification_batch(plans, pdfs, execute=False)
    assert result.executed is False
    assert result.total_requests == 7
    assert result.total_attempts == 0
    assert result.actual_input_tokens is None
    # Optimized estimates and reservations are both well below the old 24,668 fixed bound
    assert result.estimated_input_tokens < 10_000
    assert result.reserved_input_tokens < 20_000
    assert result.estimated_input_tokens < result.reserved_input_tokens


def test_rejects_tampered_source_version_and_crop_hash():
    plans = load_qualification_manifest(MANIFEST)
    first_name = "2304.10557v6"
    pdfs = _pdf_map([first_name])
    bad_plan = replace(plans[first_name], source_version="0" * 64)
    with pytest.raises(ValueError, match="source_version_mismatch"):
        execute_qualification_batch({first_name: bad_plan}, pdfs, execute=False)

    req = plans[first_name].requests[0]
    bad_crop = replace(req.regions[0], crop_sha256="f" * 64)
    bad_crop_plan = replace(plans[first_name], requests=(replace(req, regions=(bad_crop,)),))
    with pytest.raises(ValueError, match="crop_hash_mismatch"):
        execute_qualification_batch({first_name: bad_crop_plan}, pdfs, execute=False)


def test_deduplication_preserves_targets_and_caches_only_accepted():
    pdf = _pdf_map(["2304.10557v6"])["2304.10557v6"]
    pages = inspect_pdf_pages(pdf)
    regions = [
        BoundedRegion("eq-a", 3, (166.51, 592.88, 275.41, 623.42), RepairKind.FORMULA),
        BoundedRegion("eq-b", 3, (166.51, 592.88, 275.41, 623.42), RepairKind.FORMULA),
    ]
    plan = build_qualification_plan(pdf, pages, regions, model="apac.amazon.nova-lite-v1:0", prompt_version="v1")
    assert plan.duplicates_avoided == 1
    assert plan.requests[0].regions[0].target_ids == ("eq-a", "eq-b")

    cache = VerifiedRepairCache()
    # First: model returns ungrounded numbers -> rejected, NOT cached
    bad_client = _FakeBedrock([
        _reply(tool_use={"name": "submit_formula_repair", "input": {"status": "repaired", "latex": "$$x = 999999$$"}}),
    ])
    res1 = execute_qualification_batch(
        {"2304.10557v6": plan}, {"2304.10557v6": pdf},
        execute=True, cache=cache, bedrock_factory=lambda: bad_client,
        original_texts={"eq-a": "$$x = 1$$"},
    )
    assert res1.accepted_count == 0
    assert not cache.keys()

    # Second: model returns verified formula -> accepted, cached, both targets preserved
    good_client = _FakeBedrock([
        _reply(tool_use={"name": "submit_formula_repair", "input": {"status": "repaired", "latex": "$$x = 1$$"}}),
    ])
    res2 = execute_qualification_batch(
        {"2304.10557v6": plan}, {"2304.10557v6": pdf},
        execute=True, cache=cache, bedrock_factory=lambda: good_client,
        original_texts={"eq-a": "$$x = 1$$"},
    )
    assert res2.accepted_count == 2
    assert len(cache.keys()) == 1

    # Third: cache hit with zero Bedrock calls
    res3 = execute_qualification_batch(
        {"2304.10557v6": plan}, {"2304.10557v6": pdf},
        execute=True, cache=cache, bedrock_factory=lambda: _FakeBedrock([]),
    )
    assert res3.documents["2304.10557v6"].cache_hits == 1
    assert res3.total_attempts == 0


def test_retries_throttling_and_budgets_are_accounted():
    plans = load_qualification_manifest(MANIFEST)
    name = "2304.10557v6"
    sub_plan = {name: plans[name]}
    pdfs = _pdf_map([name])

    # Tool-use error triggers fallback retry -> 2 attempts, 1 retry, both billed
    retry_client = _FakeBedrock([
        BedrockToolUseError("bad tool"),
        _reply(text=json.dumps({"status": "unreadable", "latex": ""}), in_tok=300, out_tok=20),
    ])
    res = execute_qualification_batch(
        sub_plan, pdfs, execute=True, bedrock_factory=lambda: retry_client,
        doc_budget=Usage(calls=5, input_tokens=10_000, output_tokens=2_000, cost_usd=Decimal("0.05")),
        batch_budget=Usage(calls=5, input_tokens=10_000, output_tokens=2_000, cost_usd=Decimal("0.05")),
    )
    item = res.documents[name].items[0]
    assert item.status == "rejected"
    assert item.reason == "model_reported_unreadable"
    assert item.attempts == 2
    assert item.retries == 1
    assert res.total_retries == 1

    # Throttled call fails safely
    throttled_client = _FakeBedrock([BedrockThrottled("throttled")])
    res_thr = execute_qualification_batch(sub_plan, pdfs, execute=True, bedrock_factory=lambda: throttled_client)
    assert res_thr.documents[name].items[0].status == "failed"
    assert res_thr.documents[name].items[0].reason == "bedrock_throttled"

    # Tight budget blocks before dispatch
    res_bgt = execute_qualification_batch(
        sub_plan, pdfs, execute=True, bedrock_factory=lambda: _FakeBedrock([]),
        batch_budget=Usage(calls=1, input_tokens=10, output_tokens=10, cost_usd=Decimal("0.000001")),
    )
    assert res_bgt.documents[name].items[0].status == "failed"
    assert res_bgt.documents[name].items[0].reason == "budget_exceeded"
