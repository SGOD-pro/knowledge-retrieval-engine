import io
import json
from decimal import Decimal
from pathlib import Path

import pytest
from aws.payroll import Usage
from phase2.embedding.batch import (
    ApprovedInputGate,
    embed_document,
    embed_workspace,
    main as batch_cli_main,
)
from phase2.embedding.cache import EmbeddingCache
from phase2.embedding.titan import TITAN_V2_DIMENSIONS, TitanEmbeddingClient, TitanEmbeddingConfig

REPO_ROOT = Path(__file__).resolve().parents[3]
OUTPUT_DIR = REPO_ROOT / "backend" / "output"
MANIFEST = REPO_ROOT / "docs" / "reviews" / "2026-12-10-titan-v2-approved-inputs.json"
CACHE_FILE = OUTPUT_DIR / "titan_v2_verified_cache.json"

_WS_BUDGET = Usage(calls=50, input_tokens=50_000, output_tokens=0, cost_usd=Decimal("0.01"))
_DOC_BUDGET = Usage(calls=20, input_tokens=20_000, output_tokens=0, cost_usd=Decimal("0.005"))


class _FakeInvokeModel:
    def __init__(self, handler):
        self._handler = handler
        self.calls = 0

    def invoke_model(self, *, modelId, contentType, accept, body):
        self.calls += 1
        return self._handler(self.calls, json.loads(body))


def _ok_body(tokens=25):
    vec = [1.0] + [0.0] * (TITAN_V2_DIMENSIONS - 1)
    return {"body": io.BytesIO(json.dumps({"embedding": vec, "inputTextTokenCount": tokens}).encode())}


def test_corpus_dry_run_reuses_15_vectors_and_separates_unapproved():
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    cache = EmbeddingCache.load(CACHE_FILE)

    rep_gated = embed_workspace(OUTPUT_DIR, workspace_id="qualification", gate=gate, execute=False, cache=cache)
    assert rep_gated.executed is False
    assert rep_gated.total_documents == 20
    assert rep_gated.approved_inputs == 15
    assert rep_gated.cache_hits == 15
    assert rep_gated.required_calls == 0
    assert rep_gated.unapproved_inputs == rep_gated.structurally_eligible_inputs - 15
    assert rep_gated.excluded_inputs > 0

    # Without gate and without approve_all_eligible=True, 0 inputs are approved (fail closed)
    rep_none = embed_workspace(OUTPUT_DIR, workspace_id="qualification", execute=False, cache=cache)
    assert rep_none.approved_inputs == 0
    assert rep_none.required_calls == 0

    # Full corpus structurally-eligible dry run
    rep_full = embed_workspace(OUTPUT_DIR, workspace_id="qualification", approve_all_eligible=True, execute=False, cache=cache)
    assert rep_full.approved_inputs == rep_full.structurally_eligible_inputs
    assert rep_full.cache_hits == 15
    assert rep_full.required_calls > 0
    assert Decimal(rep_full.max_possible_cost_usd) > Decimal(0)
    assert batch_cli_main(["--output-dir", str(OUTPUT_DIR), "--approval-manifest", str(MANIFEST), "--cache-file", str(CACHE_FILE)]) == 0


def test_resumable_partial_failure_and_truthful_readiness(tmp_path):
    doc_dir = OUTPUT_DIR / "1706.03762v7"
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    cache = EmbeddingCache()

    # Fail on 2nd call -> PARTIAL readiness, 2 embedded, 1 failed
    def flaky(call, _body):
        if call == 2:
            return {"body": io.BytesIO(b"not-json")}
        return _ok_body(40)

    c1 = TitanEmbeddingClient(_FakeInvokeModel(flaky), config=TitanEmbeddingConfig(min_interval_s=0.0))
    r1 = embed_document(
        doc_dir, workspace_id="ws-resume", gate=gate, execute=True,
        client=c1, cache=cache, doc_budget=_DOC_BUDGET, readiness_dir=tmp_path,
    )
    assert r1.approved_count == 3
    assert r1.embedded_count == 2
    assert r1.failed_count == 1
    assert r1.readiness_status == "PARTIAL"
    saved_readiness = json.loads((tmp_path / "1706.03762v7" / "embedding_readiness.json").read_text())
    assert saved_readiness["readiness_status"] == "PARTIAL"

    # Resume with healthy client -> 2 cached, 1 newly embedded -> READY
    fake2 = _FakeInvokeModel(lambda _c, _b: _ok_body(40))
    c2 = TitanEmbeddingClient(fake2, config=TitanEmbeddingConfig(min_interval_s=0.0))
    r2 = embed_document(
        doc_dir, workspace_id="ws-resume", gate=gate, execute=True,
        client=c2, cache=cache, doc_budget=_DOC_BUDGET, readiness_dir=tmp_path,
    )
    assert r2.cached_count == 2
    assert r2.embedded_count == 1
    assert r2.calls_attempted == 1
    assert r2.unapproved_count == 42
    assert r2.readiness_status == "PARTIAL"  # 42 structurally eligible inputs remain unapproved

    # survay.csv has 1 eligible == 1 approved -> reaches READY
    c_s = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(20)), config=TitanEmbeddingConfig(min_interval_s=0.0))
    r_s = embed_document(
        OUTPUT_DIR / "survay", workspace_id="ws-resume", gate=gate, execute=True,
        client=c_s, cache=cache, doc_budget=_DOC_BUDGET, readiness_dir=tmp_path,
    )
    assert r_s.unapproved_count == 0
    assert r_s.readiness_status == "READY"


def test_mandatory_budgets_and_workspace_isolation(tmp_path):
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    with pytest.raises(ValueError, match="Explicit positive doc_budget"):
        embed_document(OUTPUT_DIR / "sample", workspace_id="ws", gate=gate, execute=True)
    with pytest.raises(ValueError, match="Explicit positive workspace_budget"):
        embed_workspace(OUTPUT_DIR, workspace_id="ws", gate=gate, execute=True, doc_budget=_DOC_BUDGET)

    # Workspace isolation: cache from ws-1 does not hit in ws-2
    cache = EmbeddingCache()
    c_a = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(15)), config=TitanEmbeddingConfig(min_interval_s=0.0))
    r_a = embed_document(OUTPUT_DIR / "sample", workspace_id="ws-1", gate=gate, execute=True, client=c_a, cache=cache, doc_budget=_DOC_BUDGET)
    assert r_a.embedded_count == 1

    c_b = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(15)), config=TitanEmbeddingConfig(min_interval_s=0.0))
    r_b = embed_document(OUTPUT_DIR / "sample", workspace_id="ws-2", gate=gate, execute=True, client=c_b, cache=cache, doc_budget=_DOC_BUDGET)
    assert r_b.embedded_count == 1
    assert r_b.cached_count == 0
