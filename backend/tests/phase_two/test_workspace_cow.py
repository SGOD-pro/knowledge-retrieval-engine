"""Integration tests for Single-Writer Copy-on-Write Workspace Snapshots and atomic gates."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from phase2.indexing.contracts import DenseIndexConfig
from phase2.indexing.lexical_store import BM25LexicalIndexStore
from phase2.indexing.store import QdrantDenseIndexStore
from phase2.knowledge_map import KnowledgeMapStore
from phase2.pipeline import (
    CombinedBaselinePipeline,
    CommittedSnapshotReader,
    PublicationCommitStore,
    PublicationConflictError,
    UnauthorizedPublicationError,
)
from phase2.pipeline.contracts import CommitPointer
from tests.phase_two.test_combined_pipeline import _prepare_cached_doc_dir


def _make_pipeline(tmp_path: Path, cache_path: Path):
    cs = PublicationCommitStore(tmp_path / "commit.sqlite")
    km = KnowledgeMapStore(tmp_path / "km.sqlite")
    dense = QdrantDenseIndexStore(path=tmp_path / "qdrant")
    lexical = BM25LexicalIndexStore(path=tmp_path / "bm25")
    pipeline = CombinedBaselinePipeline(
        commit_store=cs,
        knowledge_map=km,
        dense_store=dense,
        dense_config=DenseIndexConfig(),
        lexical_store=lexical,
        embedding_cache_path=cache_path,
    )
    reader = CommittedSnapshotReader(cs, knowledge_map=km, dense_store=dense, lexical_store=lexical)
    return cs, km, dense, lexical, pipeline, reader


def test_cow_101st_document_does_not_reprocess_existing_100(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cache_path = tmp_path / "cache.json"
    cs, km, dense, lexical, pipeline, reader = _make_pipeline(tmp_path, cache_path)

    docs_root = tmp_path / "docs"
    for i in range(100):
        d = _prepare_cached_doc_dir(
            docs_root,
            name=f"doc_{i:03d}",
            workspace_id="ws-cow",
            source_version="sv1",
            published_version="pv1",
            body_text=f"Document {i:03d} revenue was {10 + i} million USD.",
            cache_path=cache_path,
            vector_seed=float(i + 1),
        )
        res = pipeline.publish_document(d, workspace_id="ws-cow")
        assert res.status == "PUBLISHED", f"{d.name}: {res.failure_reason}"

    snap_100 = reader.workspace_snapshot("ws-cow")
    assert snap_100 is not None
    assert snap_100.revision == 100
    assert len(snap_100.entries) == 100
    refs_100 = snap_100.entry_map()

    # Spy on dense upsert_records to prove the 101st document only indexes itself.
    upsert_docs: list[str] = []
    orig_upsert = dense.upsert_records

    def _spy_upsert(cfg, records, vectors_by_key):
        for rec in records:
            upsert_docs.append(rec.document)
        return orig_upsert(cfg, records, vectors_by_key)

    monkeypatch.setattr(dense, "upsert_records", _spy_upsert)

    doc_101 = _prepare_cached_doc_dir(
        docs_root,
        name="doc_100",
        workspace_id="ws-cow",
        source_version="sv1",
        published_version="pv1",
        body_text="Document 100 incremental CoW addition.",
        cache_path=cache_path,
        vector_seed=101.0,
    )
    t0 = time.perf_counter()
    res_101 = pipeline.publish_document(doc_101, workspace_id="ws-cow")
    latency_ms = (time.perf_counter() - t0) * 1000.0
    assert res_101.status == "PUBLISHED"
    assert upsert_docs == ["doc_100"], f"Expected only doc_100 indexed, saw {upsert_docs}"

    snap_101 = reader.workspace_snapshot("ws-cow")
    assert snap_101 is not None
    assert snap_101.revision == 101
    assert len(snap_101.entries) == 101
    refs_101 = snap_101.entry_map()
    for doc_id, old_ref in refs_100.items():
        assert refs_101[doc_id] == old_ref, f"Existing entry {doc_id} changed during 101st add"
    assert latency_ms >= 0.0

    # Replace doc_050: only doc_050 changes; all other 100 entries remain identical.
    upsert_docs.clear()
    doc_050_v2 = _prepare_cached_doc_dir(
        docs_root,
        name="doc_050",
        workspace_id="ws-cow",
        source_version="sv2",
        published_version="pv2",
        body_text="Document 050 replaced content.",
        cache_path=cache_path,
        vector_seed=250.0,
    )
    assert pipeline.publish_document(doc_050_v2, workspace_id="ws-cow").status == "PUBLISHED"
    assert upsert_docs == ["doc_050"]
    snap_102 = reader.workspace_snapshot("ws-cow")
    assert snap_102 is not None and snap_102.revision == 102
    assert snap_102.entry_map()["doc_050"].source_version == "sv2"
    assert snap_102.entry_map()["doc_000"] == refs_100["doc_000"]


def test_cow_deletion_revocation_failed_publish_and_pinned_snapshot_cleanup(tmp_path: Path) -> None:
    cache_path = tmp_path / "cache.json"
    cs, km, dense, lexical, pipeline, reader = _make_pipeline(tmp_path, cache_path)

    d1 = _prepare_cached_doc_dir(tmp_path, name="doc_a", source_version="sv1", published_version="pv1", cache_path=cache_path, vector_seed=1.0)
    d2 = _prepare_cached_doc_dir(tmp_path, name="doc_b", source_version="sv1", published_version="pv1", body_text="Second doc.", cache_path=cache_path, vector_seed=2.0)
    r1 = pipeline.publish_document(d1, workspace_id="ws-a")
    r2 = pipeline.publish_document(d2, workspace_id="ws-a")
    assert r1.status == "PUBLISHED" and r2.status == "PUBLISHED"
    gen1_dense = r1.commit_pointer.dense_generation
    assert gen1_dense is not None

    # Failed replacement leaves active WorkspaceSnapshot untouched.
    d1_bad = _prepare_cached_doc_dir(tmp_path, name="doc_a", source_version="sv_bad", published_version="pv_bad", body_text="Bad replacement.", cache_path=cache_path, vector_seed=9.0)
    failed = pipeline.publish_document(
        d1_bad,
        workspace_id="ws-a",
        stage_runner=lambda _st: (_ for _ in ()).throw(ValueError("permanent failure during replacement")),
    )
    assert failed.status == "FAILED"
    snap_before = reader.workspace_snapshot("ws-a")
    assert snap_before is not None and set(snap_before.entry_map()) == {"doc_a", "doc_b"}

    # Pinned workspace snapshot protects gen1_dense and snapshot row during replacement + cleanup.
    d1_v2 = _prepare_cached_doc_dir(tmp_path, name="doc_a", source_version="sv2", published_version="pv2", body_text="Updated doc_a.", cache_path=cache_path, vector_seed=3.0)
    with cs.pinned_workspace_pointers("ws-a"):
        r1_v2 = pipeline.publish_document(d1_v2, workspace_id="ws-a")
        assert r1_v2.status == "PUBLISHED"
        pts = dense.list_document_points(DenseIndexConfig(), "ws-a", "doc_a")
        assert gen1_dense in {str((p.payload or {}).get("index_generation")) for p in pts}
        assert any(s.snapshot_id == snap_before.snapshot_id for s in cs.list_workspace_snapshots("ws-a"))

    # After pin release, cleanup removes stale generation and unreferenced snapshots.
    pipeline._post_commit_cleanup(
        "ws-a", "doc_a", "doc_a",
        keep_dense_gen=r1_v2.commit_pointer.dense_generation,
        keep_bm25_gen=r1_v2.commit_pointer.bm25_generation,
    )
    pts_after = dense.list_document_points(DenseIndexConfig(), "ws-a", "doc_a")
    assert {str((p.payload or {}).get("index_generation")) for p in pts_after} == {r1_v2.commit_pointer.dense_generation}
    assert len(cs.list_workspace_snapshots("ws-a")) == 1

    # Immediate logical deletion removes doc_a from WorkspaceSnapshot while preserving doc_b.
    pipeline.revoke_or_delete("ws-a", "doc_a", reason="user_deleted")
    snap_del = reader.workspace_snapshot("ws-a")
    assert snap_del is not None and set(snap_del.entry_map()) == {"doc_b"}
    assert reader.get_source("ws-a", "doc_a") is None
    assert reader.get_source("ws-a", "doc_b") is not None

    # Workspace revocation blocks all reads and future commits.
    pipeline.revoke_workspace("ws-a")
    assert reader.workspace_snapshot("ws-a") is None
    assert reader.get_source("ws-a", "doc_b") is None
    with pytest.raises(UnauthorizedPublicationError):
        cs.commit(
            CommitPointer(
                workspace_id="ws-a", document_id="doc_c", search_key="doc_c",
                kind="document", status="ACTIVE", publication_id="pub_c",
                source_version="sv1", published_version="pv1",
                knowledge_map_digest="a" * 64, committed_at="2026-12-11T00:00:00Z",
            )
        )


def test_cleanup_claimed_generation_rejected_and_staged_protected_before_upsert(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cache_path = tmp_path / "cache.json"
    cs, km, dense, lexical, pipeline, reader = _make_pipeline(tmp_path, cache_path)
    assert cs.try_claim_cleanup("ws-a", "doc_x", "claimed-gen-1")
    with pytest.raises(PublicationConflictError):
        cs.commit(
            CommitPointer(
                workspace_id="ws-a", document_id="doc_x", search_key="doc_x",
                kind="document", status="ACTIVE", publication_id="pub_x",
                source_version="sv1", published_version="pv1",
                dense_generation="claimed-gen-1",
                knowledge_map_digest="a" * 64, committed_at="2026-12-11T00:00:00Z",
            )
        )

    # Verify newly staged generation is in protected_generations() BEFORE Qdrant upsert runs.
    d1 = _prepare_cached_doc_dir(tmp_path, name="doc_p", cache_path=cache_path, vector_seed=5.0)
    protected_at_upsert: list[set[str]] = []
    orig_upsert = dense.upsert_records

    def _check_protected(cfg, records, vectors_by_key):
        if records:
            protected_at_upsert.append(cs.protected_generations("ws-a", "doc_p"))
        return orig_upsert(cfg, records, vectors_by_key)

    monkeypatch.setattr(dense, "upsert_records", _check_protected)
    res = pipeline.publish_document(d1, workspace_id="ws-a")
    assert res.status == "PUBLISHED" and res.commit_pointer is not None
    assert protected_at_upsert and res.commit_pointer.dense_generation in protected_at_upsert[0]
