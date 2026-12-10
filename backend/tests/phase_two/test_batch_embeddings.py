import io
import json
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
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


def test_automated_admission_and_false_positive_audit():
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    cache = EmbeddingCache.load(CACHE_FILE)

    # Automated admission (default): admits source_verified (15) + clean auto_admitted, rejects policy/manual defects
    rep_auto = embed_workspace(OUTPUT_DIR, workspace_id="qualification", gate=gate, execute=False, cache=cache)
    assert rep_auto.executed is False
    assert rep_auto.source_verified_inputs == 15
    assert rep_auto.auto_admitted_inputs > 1000
    assert rep_auto.rejected_inputs >= 3
    assert rep_auto.rejected_inputs < 70  # Down from 139 false positives
    assert rep_auto.structural_exclusions_inputs > 0
    assert rep_auto.genuine_unresolved_inputs > 0
    assert rep_auto.structural_exclusions_inputs + rep_auto.genuine_unresolved_inputs == rep_auto.excluded_inputs
    assert rep_auto.cache_hits == 15

    # Strict manual-gate mode keeps auto_admitted evidence in pending_review
    rep_manual = embed_workspace(
        OUTPUT_DIR, workspace_id="qualification", gate=gate, require_manual_gate=True, execute=False, cache=cache,
    )
    assert rep_manual.source_verified_inputs == 15
    assert rep_manual.auto_admitted_inputs == 0
    assert rep_manual.pending_review_inputs == rep_auto.auto_admitted_inputs


def test_unseen_document_admission_without_manual_manifest(tmp_path):
    doc_dir = tmp_path / "unseen_doc"
    doc_dir.mkdir()
    text_good = "Section 1\nClean body paragraph with verified provenance."
    csha_good = sha256(text_good.encode("utf-8")).hexdigest()
    text_bad_table = 'Header\nRow 1: [{"text":""}]'
    csha_bad = sha256(text_bad_table.encode("utf-8")).hexdigest()
    chunked_bytes = b'{"blocks":[]}'
    (doc_dir / "chunked.json").write_bytes(chunked_bytes)
    emb_payload = {
        "canonical_artifact": {"integrity": "upstream_digests_verified", "sha256": sha256(chunked_bytes).hexdigest()},
        "inputs": [
            {
                "id": "unseen-good-1", "status": "eligible", "type": "narrative",
                "content_sha256": csha_good, "text": text_good,
                "source": {"source_version": "sv-1", "published_version": "pv-1", "heading_path": ["Section 1"]},
            },
            {
                "id": "unseen-bad-table", "status": "eligible", "type": "table",
                "content_sha256": csha_bad, "text": text_bad_table,
                "source": {"source_version": "sv-1", "published_version": "pv-1", "heading_path": ["Header"]},
            },
            {
                "id": "unseen-unres", "status": "excluded", "type": "formula",
                "reason": "formula_structure_unverified",
            },
        ],
    }
    emb_bytes = json.dumps(emb_payload).encode("utf-8")
    (doc_dir / "embedding_inputs.json").write_bytes(emb_bytes)
    (doc_dir / "qualification.json").write_text(json.dumps({"manifest_sha256": sha256(emb_bytes).hexdigest()}))

    cache = EmbeddingCache()
    c = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(12)), config=TitanEmbeddingConfig(min_interval_s=0.0))
    res = embed_document(
        doc_dir, workspace_id="ws-unseen", execute=True, client=c, cache=cache,
        cache_path=tmp_path / "c.json", doc_budget=_DOC_BUDGET, readiness_dir=tmp_path,
    )
    assert res.source_verified_count == 0
    assert res.auto_admitted_count == 1
    assert res.rejected_count == 1
    assert res.genuine_unresolved_count == 1
    assert res.embedded_count == 1
    assert res.readiness_status == "PARTIAL"  # genuine_unresolved_count == 1


def test_stale_approvals_missing_artifacts_and_interrupted_persistence(tmp_path, monkeypatch):
    gate = ApprovedInputGate.from_manifest(MANIFEST)
    sample_id = next(iter(r.input_id for r in gate.approved_by_id.values() if r.document == "sample"))

    stale_pub = ApprovedInputGate(
        approved_by_id={sample_id: replace(gate.approved_by_id[sample_id], published_version="stale-pub")},
        excluded_failed_ids=gate.excluded_failed_ids,
        excluded_reasons=gate.excluded_reasons,
    )
    with pytest.raises(ValueError, match="stale_published_version_approval"):
        embed_document(OUTPUT_DIR / "sample", workspace_id="ws", gate=stale_pub, execute=False)

    missing_dir = tmp_path / "missing_doc"
    missing_dir.mkdir()
    with pytest.raises(ValueError, match="missing_upstream_artifacts"):
        embed_document(missing_dir, workspace_id="ws", gate=gate, execute=False)

    def fail_save(_self, _path):
        raise OSError("disk full")

    monkeypatch.setattr(EmbeddingCache, "save", fail_save)
    c1 = TitanEmbeddingClient(_FakeInvokeModel(lambda _c, _b: _ok_body(20)), config=TitanEmbeddingConfig(min_interval_s=0.0))
    readiness_dir = tmp_path / "readiness"
    with pytest.raises(OSError, match="disk full"):
        embed_document(
            OUTPUT_DIR / "survay", workspace_id="ws-fail", gate=gate, require_manual_gate=True,
            execute=True, client=c1, cache=EmbeddingCache(), cache_path=tmp_path / "c.json",
            doc_budget=_DOC_BUDGET, readiness_dir=readiness_dir,
        )
    assert not (readiness_dir / "survay" / "embedding_readiness.json").exists()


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
