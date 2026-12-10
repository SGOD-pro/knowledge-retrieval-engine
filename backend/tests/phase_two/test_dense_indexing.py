"""Direct pytest tests for Phase 2 dense vector indexing, isolation, deduplication, and recovery."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from phase2.embedding import EmbeddingCache
from phase2.indexing import (
    DenseIndexConfig,
    QdrantDenseIndexStore,
    index_document,
    index_workspace,
    remove_document_from_index,
    search_dense_index,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
OUTPUT_DIR = REPO_ROOT / "backend" / "output"
CACHE_FILE = OUTPUT_DIR / "titan_v2_verified_cache.json"


def test_full_corpus_indexing_deduplication_exclusions_and_exact_cosine_search(tmp_path):
    cache = EmbeddingCache.load(CACHE_FILE)
    store = QdrantDenseIndexStore()
    try:
        rep = index_workspace(
            OUTPUT_DIR,
            workspace_id="qualification",
            cache=cache,
            store=store,
            index_state_dir=tmp_path / "idx_state",
        )
        assert rep.total_documents == 20
        assert rep.indexed_documents == 7
        assert rep.partial_documents == 13
        assert rep.unavailable_documents == 0
        assert rep.total_indexed_records == 1122
        assert rep.total_deduplicated_records == 2
        assert rep.total_excluded_rejected == 61
        assert rep.total_excluded_unresolved == 375
        assert rep.total_excluded_failed == 0

        # Idempotent re-index yields zero stale deletions and identical counts
        rep2 = index_workspace(
            OUTPUT_DIR,
            workspace_id="qualification",
            cache=cache,
            store=store,
            index_state_dir=tmp_path / "idx_state",
        )
        assert rep2.total_indexed_records == 1122
        assert rep2.total_deleted_stale == 0

        # Deduplicated vector must resolve to both corresponding evidence records in search
        payloads_nfra = json.loads((OUTPUT_DIR / "2022050694-NFRA-Annual-Report" / "embedding_payloads.json").read_text())
        seen_hashes: dict[str, list[str]] = {}
        for doc_p in sorted(OUTPUT_DIR.glob("*/embedding_payloads.json")):
            for row in json.loads(doc_p.read_text()):
                seen_hashes.setdefault(row["payload_sha256"], []).append(row["input_id"])
        dup_sha, dup_ids = next((k, v) for k, v in seen_hashes.items() if len(v) > 1)
        dup_entry = next(e for e in cache._entries.values() if e.content_sha256 == dup_sha)

        hits = search_dense_index(dup_entry.vector, workspace_id="qualification", store=store, limit=5)
        hit_ids = {h.input_id for h in hits}
        assert set(dup_ids).issubset(hit_ids)
        assert hits[0].score > 0.9999

        # Workspace isolation: different workspace returns 0 hits
        other_hits = search_dense_index(dup_entry.vector, workspace_id="other-ws", store=store, limit=5)
        assert other_hits == []
    finally:
        store.close()


def test_stale_versions_model_mismatch_replacement_and_deletion(tmp_path):
    cache = EmbeddingCache.load(CACHE_FILE)
    doc_dir = tmp_path / "survay"
    shutil.copytree(OUTPUT_DIR / "survay", doc_dir)

    store = QdrantDenseIndexStore()
    try:
        # Workspace mismatch fails closed
        with pytest.raises(ValueError, match="workspace_id_mismatch"):
            index_document(doc_dir, workspace_id="wrong-ws", cache=cache, store=store)

        # Model dimension mismatch fails closed
        with pytest.raises(ValueError, match="model_config_mismatch"):
            index_document(
                doc_dir,
                workspace_id="qualification",
                cache=cache,
                store=store,
                config=DenseIndexConfig(dimensions=512),
            )

        # Stale payload hash fails closed
        p_path = doc_dir / "embedding_payloads.json"
        payloads = json.loads(p_path.read_text())
        orig_text = payloads[0]["text"]
        payloads[0]["text"] = orig_text + " tampered"
        p_path.write_text(json.dumps(payloads))
        with pytest.raises(ValueError, match="payload_sha256_mismatch"):
            index_document(doc_dir, workspace_id="qualification", cache=cache, store=store)

        # Restore valid payload, index, then replace input_id to verify stale point cleanup & deletion
        payloads[0]["text"] = orig_text
        p_path.write_text(json.dumps(payloads))
        idx_dir = tmp_path / "idx"
        r1 = index_document(doc_dir, workspace_id="qualification", cache=cache, store=store, index_state_dir=idx_dir)
        assert r1.status == "INDEXED"
        assert r1.indexed_count == 1
        assert (idx_dir / "survay" / "dense_index_manifest.json").is_file()

        # Replace with a new input_id sharing the same content_sha256/vector
        new_id = "embed-replaced-survay-v2"
        payloads[0]["input_id"] = new_id
        p_path.write_text(json.dumps(payloads))
        r_path = doc_dir / "embedding_readiness.json"
        readiness = json.loads(r_path.read_text())
        readiness["records"][0]["input_id"] = new_id
        r_path.write_text(json.dumps(readiness))

        r2 = index_document(doc_dir, workspace_id="qualification", cache=cache, store=store, index_state_dir=idx_dir)
        assert r2.deleted_stale_count == 1
        assert r2.indexed_count == 1
        pts = store.list_document_points(DenseIndexConfig(), "qualification", "survay")
        assert len(pts) == 1 and pts[0].payload["input_id"] == new_id

        removed = remove_document_from_index("qualification", "survay", store=store, index_state_dir=idx_dir)
        assert removed == 1
        assert store.list_document_points(DenseIndexConfig(), "qualification", "survay") == []
        assert not (idx_dir / "survay" / "dense_index_manifest.json").exists()
    finally:
        store.close()


def test_interrupted_publication_and_disk_restart_recovery(tmp_path, monkeypatch):
    cache = EmbeddingCache.load(CACHE_FILE)
    db_path = tmp_path / "qdrant_disk"
    idx_dir = tmp_path / "idx"

    store1 = QdrantDenseIndexStore(path=db_path)
    monkeypatch.setattr(store1, "upsert_records", lambda *_a, **_k: (_ for _ in ()).throw(OSError("disk error")))
    with pytest.raises(OSError, match="disk error"):
        index_document(
            OUTPUT_DIR / "MO_Post_2024_25",
            workspace_id="qualification",
            cache=cache,
            store=store1,
            index_state_dir=idx_dir,
        )
    assert not (idx_dir / "MO_Post_2024_25" / "dense_index_manifest.json").exists()
    store1.close()

    # Publish cleanly, close, reopen from disk, and verify search works across restart
    store2 = QdrantDenseIndexStore(path=db_path)
    res = index_document(
        OUTPUT_DIR / "MO_Post_2024_25",
        workspace_id="qualification",
        cache=cache,
        store=store2,
        index_state_dir=idx_dir,
    )
    assert res.status == "INDEXED"
    store2.close()

    store3 = QdrantDenseIndexStore(path=db_path)
    try:
        r_data = json.loads((OUTPUT_DIR / "MO_Post_2024_25" / "embedding_readiness.json").read_text())
        key = r_data["records"][0]["cache_key"]
        vec = cache.get(key).vector
        hits = search_dense_index(vec, workspace_id="qualification", store=store3, limit=1)
        assert len(hits) == 1
        assert hits[0].document == "MO_Post_2024_25"
        assert hits[0].score > 0.9999
    finally:
        store3.close()
