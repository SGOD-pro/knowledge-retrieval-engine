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
        assert rep.indexed_documents == 8
        assert rep.partial_documents == 12
        assert rep.unavailable_documents == 0
        assert rep.total_indexed_records == 1122
        assert rep.total_deduplicated_records == 2
        assert rep.total_excluded_rejected == 61
        assert rep.total_excluded_unresolved == 373
        assert rep.total_excluded_failed == 0

        # Idempotent re-index replaces generation and cleans up old generation points
        rep2 = index_workspace(
            OUTPUT_DIR,
            workspace_id="qualification",
            cache=cache,
            store=store,
            index_state_dir=tmp_path / "idx_state",
        )
        assert rep2.total_indexed_records == 1122
        assert rep2.total_deleted_stale == 1122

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


def test_interrupted_multibatch_replacement_preserves_previous_generation(tmp_path):
    cache = EmbeddingCache.load(CACHE_FILE)
    doc_dir = OUTPUT_DIR / "2103.16775v1"  # 212 admitted records -> multiple batches
    idx_dir = tmp_path / "idx"
    cfg = DenseIndexConfig(batch_size=50)
    store = QdrantDenseIndexStore(path=tmp_path / "qdrant")
    try:
        r1 = index_document(doc_dir, workspace_id="qualification", cache=cache, store=store, config=cfg, index_state_dir=idx_dir)
        assert r1.indexed_count == 212
        gen1 = r1.index_generation

        r_data = json.loads((doc_dir / "embedding_readiness.json").read_text())
        q_vec = cache.get(r_data["records"][0]["cache_key"]).vector

        # Simulate crash during 2nd upsert batch of replacement generation
        orig_upsert = store.client.upsert
        calls = 0

        def failing_upsert(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("mid-batch crash")
            return orig_upsert(*args, **kwargs)

        store.client.upsert = failing_upsert
        with pytest.raises(OSError, match="mid-batch crash"):
            index_document(doc_dir, workspace_id="qualification", cache=cache, store=store, config=cfg, index_state_dir=idx_dir)
        store.client.upsert = orig_upsert

        # Previous generation must remain active, complete, and searchable; unpublished batch invisible
        assert store.get_active_generation("qualification", "2103.16775v1") == gen1
        hits = search_dense_index(q_vec, workspace_id="qualification", store=store, config=cfg, limit=5, document="2103.16775v1")
        assert hits and all(h.index_generation == gen1 for h in hits)
        all_active_pts = store.list_document_points(cfg, "qualification", "2103.16775v1", index_generation=gen1)
        assert len(all_active_pts) == 212
    finally:
        store.close()


def test_concurrent_replacement_and_search_during_publication(tmp_path):
    from concurrent.futures import ThreadPoolExecutor

    cache = EmbeddingCache.load(CACHE_FILE)
    doc_dir = OUTPUT_DIR / "2501.09166v1"  # 25 records
    cfg = DenseIndexConfig(batch_size=5)
    store = QdrantDenseIndexStore()
    try:
        r0 = index_document(doc_dir, workspace_id="qualification", cache=cache, store=store, config=cfg)
        r_data = json.loads((doc_dir / "embedding_readiness.json").read_text())
        q_vec = cache.get(r_data["records"][0]["cache_key"]).vector

        seen_generations = set()
        errors = []

        def writer():
            for _ in range(3):
                index_document(doc_dir, workspace_id="qualification", cache=cache, store=store, config=cfg)

        def reader():
            for _ in range(15):
                hits = search_dense_index(q_vec, workspace_id="qualification", store=store, config=cfg, limit=25, document="2501.09166v1")
                gens = {h.index_generation for h in hits}
                if len(hits) != 25 or len(gens) != 1:
                    errors.append((len(hits), gens))
                seen_generations.update(gens)

        with ThreadPoolExecutor(max_workers=3) as pool:
            f1 = pool.submit(writer)
            f2 = pool.submit(writer)
            f3 = pool.submit(reader)
            f1.result()
            f2.result()
            f3.result()

        assert not errors, f"Reader observed non-atomic state: {errors}"
        assert len(seen_generations) >= 1
    finally:
        store.close()


def test_consumed_structural_fragments_counted_as_structural_exclusions():
    from phase2.embedding import embed_workspace

    cache = EmbeddingCache.load(CACHE_FILE)
    rep = embed_workspace(OUTPUT_DIR, workspace_id="qualification", gate=None, execute=False, cache=cache)
    assert rep.structural_exclusions_inputs == 1181
    assert rep.genuine_unresolved_inputs == 367
