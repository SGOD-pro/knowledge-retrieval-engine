import io
import json
import shutil
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import pytest
from aws.payroll import Usage
from phase2.embedding.batch import (
    _KNOWN_REJECTED_INPUT_IDS,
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

_DOC_BUDGET = Usage(calls=50, input_tokens=50_000, output_tokens=0, cost_usd=Decimal("0.01"))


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


def test_known_rejected_inputs_blocked_even_without_manifest():
    # Without gate, all 3 known rejected inputs (2203:231, 2103:1218, NFRA:208) must still be rejected
    rep_no_gate = embed_workspace(OUTPUT_DIR, workspace_id="qualification", gate=None, execute=False)
    admitted_ids = {rec.input_id for doc in rep_no_gate.documents for rec in doc.records}
    assert not (_KNOWN_REJECTED_INPUT_IDS & admitted_ids)


def test_corrupted_inherited_headings_sanitized_and_hashes_recomputed(tmp_path):
    # NFRA has inherited garbled KrutiDev heading on clean descendants
    nfra_res = embed_document(OUTPUT_DIR / "2022050694-NFRA-Annual-Report", workspace_id="ws", gate=None, execute=False)
    assert nfra_res.auto_admitted_count > 0
    for rec in nfra_res.records:
        cache_item = next(
            r for r in json.loads((OUTPUT_DIR / "2022050694-NFRA-Annual-Report" / "embedding_inputs.json").read_text())["inputs"]
            if r["id"] == rec.input_id
        )
        if "fjiksVZ" in cache_item["text"]:
            # Sanitized payload_sha256 differs from preserved original_content_sha256
            assert rec.original_content_sha256 == cache_item["content_sha256"]
            assert rec.payload_sha256 != rec.original_content_sha256
            assert rec.sanitized is True


def test_unseen_document_with_real_source_provenance_without_manual_manifest(tmp_path):
    # Copy real 2501.09166v1 artifacts (real blocks, sections, source_version, published_version) as an unseen doc
    src = OUTPUT_DIR / "2501.09166v1"
    dst = tmp_path / "2501.09166v1"
    shutil.copytree(src, dst)

    cache_path = tmp_path / "vectors.json"
    readiness_dir = tmp_path / "readiness"
    c = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(30)), config=TitanEmbeddingConfig(min_interval_s=0.0))
    res = embed_document(
        dst, workspace_id="ws-unseen", gate=None, execute=True, client=c,
        cache=EmbeddingCache(), cache_path=cache_path, doc_budget=_DOC_BUDGET, readiness_dir=readiness_dir,
    )
    assert res.source_verified_count == 0
    assert res.auto_admitted_count == 25
    assert res.rejected_count == 0
    assert res.genuine_unresolved_count == 0
    assert res.readiness_status == "READY"
    assert cache_path.exists()
    assert (readiness_dir / "2501.09166v1" / "embedding_readiness.json").exists()
    assert (readiness_dir / "2501.09166v1" / "embedding_payloads.json").exists()


def test_durable_persistence_required_before_provider_calls(tmp_path, monkeypatch):
    readiness_dir = tmp_path / "readiness"
    fake = _FakeInvokeModel(lambda _c, _b: _ok_body(20))
    c = TitanEmbeddingClient(fake, config=TitanEmbeddingConfig(min_interval_s=0.0))

    # Missing cache_path must fail BEFORE any provider call
    with pytest.raises(ValueError, match="cache_path is required"):
        embed_document(
            OUTPUT_DIR / "survay", workspace_id="ws-nopersist", gate=None, execute=True,
            client=c, cache=EmbeddingCache(), cache_path=None, doc_budget=_DOC_BUDGET, readiness_dir=readiness_dir,
        )
    assert fake.calls == 0
    assert not (readiness_dir / "survay" / "embedding_readiness.json").exists()

    # Interrupted cache.save blocks readiness publication
    def fail_save(_self, _path):
        raise OSError("disk full")

    monkeypatch.setattr(EmbeddingCache, "save", fail_save)
    with pytest.raises(OSError, match="disk full"):
        embed_document(
            OUTPUT_DIR / "survay", workspace_id="ws-fail", gate=None, execute=True,
            client=c, cache=EmbeddingCache(), cache_path=tmp_path / "c.json", doc_budget=_DOC_BUDGET, readiness_dir=readiness_dir,
        )
    assert not (readiness_dir / "survay" / "embedding_readiness.json").exists()


def test_stale_approvals_strict_manual_gate_and_partial_recovery(tmp_path):
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    sample_id = next(iter(r.input_id for r in gate.approved_by_id.values() if r.document == "sample"))

    for field, val, match in (
        ("published_version", "stale-pub", "stale_published_version_approval"),
        ("source_version", "stale-src", "stale_source_version_approval"),
        ("content_sha256", "0" * 64, "stale_content_approval"),
        ("manifest_sha256", "0" * 64, "stale_manifest_approval"),
    ):
        stale_gate = ApprovedInputGate(
            approved_by_id={sample_id: replace(gate.approved_by_id[sample_id], **{field: val})},
            excluded_failed_ids=gate.excluded_failed_ids,
            excluded_reasons=gate.excluded_reasons,
        )
        with pytest.raises(ValueError, match=match):
            embed_document(OUTPUT_DIR / "sample", workspace_id="ws", gate=stale_gate, execute=False)

    # Strict manual gating keeps unpinned eligible inputs in pending_review
    rep_manual = embed_workspace(
        OUTPUT_DIR, workspace_id="qualification", gate=gate, require_manual_gate=True, execute=False,
    )
    assert rep_manual.source_verified_inputs == 15
    assert rep_manual.auto_admitted_inputs == 0
    assert rep_manual.pending_review_inputs > 1000

    # Partial failure recovery
    doc_dir = OUTPUT_DIR / "1706.03762v7"
    cache = EmbeddingCache()
    cache_path = tmp_path / "resume.json"
    c1 = TitanEmbeddingClient(
        _FakeInvokeModel(lambda call, _b: {"body": io.BytesIO(b"bad")} if call == 2 else _ok_body(30)),
        config=TitanEmbeddingConfig(min_interval_s=0.0),
    )
    r1 = embed_document(
        doc_dir, workspace_id="ws-rec", gate=gate, require_manual_gate=True, execute=True,
        client=c1, cache=cache, cache_path=cache_path, doc_budget=_DOC_BUDGET, readiness_dir=tmp_path,
    )
    assert r1.embedded_count == 2
    assert r1.failed_count == 1
    assert r1.readiness_status == "PARTIAL"

    c2 = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(30)), config=TitanEmbeddingConfig(min_interval_s=0.0))
    r2 = embed_document(
        doc_dir, workspace_id="ws-rec", gate=gate, require_manual_gate=True, execute=True,
        client=c2, cache=EmbeddingCache.load(cache_path), cache_path=cache_path, doc_budget=_DOC_BUDGET, readiness_dir=tmp_path,
    )
    assert r2.cached_count == 2
    assert r2.embedded_count == 1
    assert r2.calls_attempted == 1


def test_rejected_evidence_prevents_ready_status(tmp_path):
    # 2203.14263v1 has rejected sparse tables -> cannot reach READY even if all admitted inputs embed
    c = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(20)), config=TitanEmbeddingConfig(min_interval_s=0.0))
    res = embed_document(
        OUTPUT_DIR / "2203.14263v1", workspace_id="ws-part", gate=None, execute=True,
        client=c, cache=EmbeddingCache(), cache_path=tmp_path / "c.json",
        doc_budget=Usage(calls=200, input_tokens=200_000, output_tokens=0, cost_usd=Decimal("0.05")),
        readiness_dir=tmp_path / "r",
    )
    assert res.rejected_count > 0
    assert res.readiness_status == "PARTIAL"


def test_cli_nonzero_exit_on_incomplete_execution(monkeypatch):
    gate = ApprovedInputGate.from_manifest(MANIFEST)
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
