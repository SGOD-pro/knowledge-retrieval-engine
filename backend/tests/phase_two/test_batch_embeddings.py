import io
import json
from dataclasses import replace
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


def test_corpus_dry_run_separates_approved_rejected_unresolved_pending():
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    assert len(gate.excluded_failed_ids) == 3
    cache = EmbeddingCache.load(CACHE_FILE)

    rep_gated = embed_workspace(OUTPUT_DIR, workspace_id="qualification", gate=gate, execute=False, cache=cache)
    assert rep_gated.executed is False
    assert rep_gated.total_documents == 20
    assert rep_gated.approved_inputs == 15
    assert rep_gated.rejected_inputs >= 3
    assert rep_gated.unresolved_inputs == rep_gated.excluded_inputs
    assert rep_gated.pending_review_inputs > 0
    assert rep_gated.cache_hits == 15
    assert rep_gated.required_calls == 0

    # Even with approve_all_eligible=True and gate=None, policy rejects the 3 known bad inputs
    rep_full = embed_workspace(OUTPUT_DIR, workspace_id="qualification", approve_all_eligible=True, execute=False, cache=cache)
    assert rep_full.rejected_inputs >= 3
    assert rep_full.approved_inputs + rep_full.rejected_inputs == rep_full.structurally_eligible_inputs
    assert batch_cli_main(["--output-dir", str(OUTPUT_DIR), "--approval-manifest", str(MANIFEST), "--cache-file", str(CACHE_FILE)]) == 0


def test_stale_approvals_and_missing_artifacts_fail_closed(tmp_path):
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    sample_id = next(iter(r.input_id for r in gate.approved_by_id.values() if r.document == "sample"))

    stale_pub = ApprovedInputGate(
        approved_by_id={sample_id: replace(gate.approved_by_id[sample_id], published_version="stale-pub")},
        excluded_failed_ids=gate.excluded_failed_ids,
        excluded_reasons=gate.excluded_reasons,
    )
    with pytest.raises(ValueError, match="stale_published_version_approval"):
        embed_document(OUTPUT_DIR / "sample", workspace_id="ws", gate=stale_pub, execute=False)

    stale_manifest = ApprovedInputGate(
        approved_by_id={sample_id: replace(gate.approved_by_id[sample_id], manifest_sha256="0" * 64)},
        excluded_failed_ids=gate.excluded_failed_ids,
        excluded_reasons=gate.excluded_reasons,
    )
    with pytest.raises(ValueError, match="stale_manifest_approval"):
        embed_document(OUTPUT_DIR / "sample", workspace_id="ws", gate=stale_manifest, execute=False)

    missing_dir = tmp_path / "missing_doc"
    missing_dir.mkdir()
    with pytest.raises(ValueError, match="missing_upstream_artifacts"):
        embed_document(missing_dir, workspace_id="ws", gate=gate, execute=False)


def test_interrupted_persistence_blocks_readiness_publication(tmp_path, monkeypatch):
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    cache = EmbeddingCache()
    cache_path = tmp_path / "cache.json"
    readiness_dir = tmp_path / "readiness"

    def fail_save(_self, _path):
        raise OSError("disk full")

    monkeypatch.setattr(EmbeddingCache, "save", fail_save)
    c1 = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(20)), config=TitanEmbeddingConfig(min_interval_s=0.0))
    with pytest.raises(OSError, match="disk full"):
        embed_document(
            OUTPUT_DIR / "survay", workspace_id="ws-fail", gate=gate, execute=True,
            client=c1, cache=cache, cache_path=cache_path, doc_budget=_DOC_BUDGET, readiness_dir=readiness_dir,
        )
    assert not (readiness_dir / "survay" / "embedding_readiness.json").exists()


def test_resumable_partial_failure_and_cli_nonzero_exit(tmp_path, monkeypatch):
    doc_dir = OUTPUT_DIR / "1706.03762v7"
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    cache = EmbeddingCache()
    cache_path = tmp_path / "atomic_cache.json"

    def flaky(call, _body):
        if call == 2:
            return {"body": io.BytesIO(b"not-json")}
        return _ok_body(40)

    c1 = TitanEmbeddingClient(_FakeInvokeModel(flaky), config=TitanEmbeddingConfig(min_interval_s=0.0))
    r1 = embed_document(
        doc_dir, workspace_id="ws-resume", gate=gate, execute=True,
        client=c1, cache=cache, cache_path=cache_path, doc_budget=_DOC_BUDGET, readiness_dir=tmp_path,
    )
    assert r1.readiness_status == "PARTIAL"
    assert cache_path.exists()

    # CLI returns 1 on --execute --require-complete when workspace has PARTIAL/NOT_READY docs
    monkeypatch.setattr(
        "phase2.embedding.batch.embed_workspace",
        lambda *a, **kw: replace(
            embed_workspace(OUTPUT_DIR, workspace_id="qualification", gate=gate, execute=False, cache=EmbeddingCache.load(CACHE_FILE)),
            executed=True, partial_documents=1,
        ),
    )
    assert batch_cli_main([
        "--output-dir", str(OUTPUT_DIR), "--approval-manifest", str(MANIFEST),
        "--execute", "--require-complete",
    ]) == 1
