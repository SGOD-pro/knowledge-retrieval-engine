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
            # Sanitized hash differs from contaminated original hash
            assert rec.content_sha256 != cache_item["content_sha256"]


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


def test_durable_persistence_required_and_rejected_blocks_ready(tmp_path, monkeypatch):
    readiness_dir = tmp_path / "readiness"
    c = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(20)), config=TitanEmbeddingConfig(min_interval_s=0.0))

    # Missing cache_path blocks readiness publication
    with pytest.raises(ValueError, match="cache_path is required"):
        embed_document(
            OUTPUT_DIR / "survay", workspace_id="ws-nopersist", gate=None, execute=True,
            client=c, cache=EmbeddingCache(), cache_path=None, doc_budget=_DOC_BUDGET, readiness_dir=readiness_dir,
        )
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
