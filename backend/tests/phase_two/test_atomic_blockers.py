"""Deterministic reproduction and regression tests for the four atomic blockers at ac7248e."""

from __future__ import annotations

import threading
from hashlib import sha256
from pathlib import Path

import pytest

from phase2.indexing.contracts import DenseIndexConfig
from phase2.indexing.lexical_store import BM25LexicalIndexStore
from phase2.indexing.store import QdrantDenseIndexStore
from phase2.knowledge_map import KnowledgeMapStore
from phase2.knowledge_map.contracts import (
    ColumnRef,
    DocumentMap,
    EndpointRef,
    EvidenceRef,
    IndexRef,
    LocalRelationship,
    SectionRef,
    SheetRef,
    VerifiedRelationship,
    VersionedEndpoint,
)
from phase2.pipeline import (
    CombinedBaselinePipeline,
    CommittedSnapshotReader,
    PublicationCommitStore,
)
from phase2.pipeline.contracts import CommitPointer
from tests.phase_two.test_combined_pipeline import _prepare_cached_doc_dir


def _build_large_map(
    *,
    workspace_id: str = "ws-a",
    document_id: str = "doc_large",
    source_version: str = "sv1",
    published_version: str = "pv1",
    section_count: int = 1050,
    sheet_count: int = 110,
    evidence_count: int = 60,
    rel_count: int = 60,
) -> DocumentMap:
    sections = tuple(
        SectionRef(
            id=f"sec-{i:04d}",
            title=f"Section {i:04d}",
            level=1,
            page_refs=(1,),
            heading_path=(f"Section {i:04d}",),
        )
        for i in range(section_count)
    )
    sheets = tuple(
        SheetRef(
            id=f"sheet-{i:03d}",
            name=f"Sheet {i:03d}",
            source_sheet=i + 1,
            row_count=1,
            coverage="complete",
            columns=(
                ColumnRef(
                    id=f"col-{i:03d}",
                    name=f"Metric {i:03d}",
                    source_column=i + 1,
                    types=("decimal",),
                ),
            ),
        )
        for i in range(sheet_count)
    )
    evidence = tuple(
        EvidenceRef(
            id=f"ev-{i:03d}",
            type="narrative",
            page_refs=(1,),
            heading_ids=("sec-0000",),
        )
        for i in range(evidence_count)
    )
    edges = tuple(
        LocalRelationship(
            kind="section",
            source=EndpointRef(kind="evidence", id="ev-000"),
            target=EndpointRef(kind="section", id=f"sec-{i:04d}"),
            strength="explicit",
        )
        for i in range(rel_count)
    )
    d_digest = sha256(f"d-{source_version}".encode("utf-8")).hexdigest()
    b_digest = sha256(f"b-{source_version}".encode("utf-8")).hexdigest()
    return DocumentMap(
        workspace_id=workspace_id,
        document_id=document_id,
        source_version=source_version,
        published_version=published_version,
        filename=f"{document_id}.pdf",
        document_type="pdf",
        search_key=document_id,
        dense=IndexRef(status="INDEXED", generation="dg1", digest=d_digest, indexed_count=1),
        bm25=IndexRef(status="INDEXED", generation="bg1", digest=b_digest, indexed_count=1),
        sections=sections,
        sheets=(),
        evidence=evidence,
        edges=edges,
    )


def _collect_all(fetch_page, *args, **kwargs):
    items = []
    cursor = None
    seen_cursors: set[str] = set()
    while True:
        page = fetch_page(*args, cursor=cursor, **kwargs)
        items.extend(page.items)
        if page.next_after is None:
            break
        assert page.next_after not in seen_cursors
        seen_cursors.add(page.next_after)
        cursor = page.next_after
    return items


def test_committed_knowledge_map_pagination_and_stale_cursor(tmp_path: Path) -> None:
    cs = PublicationCommitStore(tmp_path / "commit.sqlite")
    km = KnowledgeMapStore(tmp_path / "km.sqlite")
    doc_map = _build_large_map()
    staged = km.stage(doc_map)
    cs.commit(
        CommitPointer(
            workspace_id="ws-a",
            document_id="doc_large",
            search_key="doc_large",
            kind="document",
            status="ACTIVE",
            publication_id="pub1",
            source_version="sv1",
            published_version="pv1",
            dense_generation="dg1",
            bm25_generation="bg1",
            knowledge_map_digest=sha256(staged.document.model_dump_json().encode("utf-8")).hexdigest(),
            committed_at="2026-12-11T00:00:00Z",
        ),
    )
    reader = CommittedSnapshotReader(cs, knowledge_map=km)

    sections = _collect_all(reader.find_sections, "ws-a", "Section", limit=100)
    assert len(sections) == 1050
    assert len({hit.reference.endpoint.id for hit in sections}) == 1050

    evidence = _collect_all(reader.list_evidence, "ws-a", "doc_large", limit=20)
    assert len(evidence) == 60
    assert len({hit.reference.endpoint.id for hit in evidence}) == 60

    ref = VersionedEndpoint(
        workspace_id="ws-a",
        document_id="doc_large",
        source_version="sv1",
        published_version="pv1",
        endpoint=EndpointRef(kind="evidence", id="ev-000"),
    )
    rels = _collect_all(reader.relationships, "ws-a", ref, limit=20)
    assert len(rels) == 60
    assert len({hit.id for hit in rels}) == 60

    first_page = reader.find_sections("ws-a", "Section", limit=50)
    assert first_page.next_after is not None
    with pytest.raises(ValueError):
        reader.find_sections("ws-b", "Section", limit=50, cursor=first_page.next_after)
    with pytest.raises(ValueError):
        reader.find_sections("ws-a", "Other", limit=50, cursor=first_page.next_after)
    with pytest.raises(ValueError):
        reader.find_sections("ws-a", "Section", limit=50, cursor="not-a-valid-cursor")

    # Replace committed snapshot -> old cursor becomes stale and must be rejected.
    doc_map_v2 = _build_large_map(source_version="sv2", published_version="pv2", section_count=55, sheet_count=5, evidence_count=5, rel_count=5)
    staged_v2 = km.stage(doc_map_v2)
    cs.commit(
        CommitPointer(
            workspace_id="ws-a",
            document_id="doc_large",
            search_key="doc_large",
            kind="document",
            status="ACTIVE",
            publication_id="pub2",
            source_version="sv2",
            published_version="pv2",
            dense_generation="dg2",
            bm25_generation="bg2",
            knowledge_map_digest=sha256(staged_v2.document.model_dump_json().encode("utf-8")).hexdigest(),
            committed_at="2026-12-11T00:00:00Z",
        ),
        expected_previous_publication_id="pub1",
    )
    with pytest.raises(ValueError):
        reader.find_sections("ws-a", "Section", limit=50, cursor=first_page.next_after)


def test_committed_cross_document_relationship_discovery_and_invalidation(tmp_path: Path) -> None:
    cache_path = tmp_path / "cache.json"
    doc_a = _prepare_cached_doc_dir(tmp_path, name="doc_a", cache_path=cache_path, vector_seed=1.0)
    doc_b = _prepare_cached_doc_dir(
        tmp_path,
        name="doc_b",
        source_version="sv1b",
        published_version="pv1b",
        body_text="Capital expenditures totaled 8 million USD in FY25.",
        cache_path=cache_path,
        vector_seed=2.0,
    )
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

    res_a = pipeline.publish_document(doc_a, workspace_id="ws-a")
    res_b = pipeline.publish_document(doc_b, workspace_id="ws-a")
    assert res_a.status == "PUBLISHED" and res_b.status == "PUBLISHED"

    reader = CommittedSnapshotReader(cs, knowledge_map=km, dense_store=dense, lexical_store=lexical)
    ev_a = reader.list_evidence("ws-a", "doc_a").items[0].reference
    ev_b = reader.list_evidence("ws-a", "doc_b").items[0].reference

    rel_id = km.add_verified_relationship(
        "ws-a",
        VerifiedRelationship(
            source=ev_a,
            target=ev_b,
            verification_ref="analyst_verified_v1",
        ),
    )
    assert rel_id

    page = reader.relationships("ws-a", ev_a, limit=50)
    cross_hits = [h for h in page.items if isinstance(h.relationship, VerifiedRelationship)]
    assert len(cross_hits) == 1
    assert cross_hits[0].relationship.target == ev_b
    assert cross_hits[0].relationship.verification_ref == "analyst_verified_v1"

    # Workspace isolation
    assert reader.relationships("ws-other", ev_a).items == ()

    # Replace doc_b -> relationship bound to sv1b/pv1b is invalidated
    doc_b_v2 = _prepare_cached_doc_dir(
        tmp_path,
        name="doc_b",
        source_version="sv2b",
        published_version="pv2b",
        body_text="Capital expenditures revised to 9 million USD in FY25.",
        cache_path=cache_path,
        vector_seed=3.0,
    )
    assert pipeline.publish_document(doc_b_v2, workspace_id="ws-a").status == "PUBLISHED"
    page_next_after_replace = reader.relationships("ws-a", ev_a, limit=50)
    assert [h for h in page_next_after_replace.items if isinstance(h.relationship, VerifiedRelationship)] == []


def test_cleanup_race_between_protected_generations_and_deletion(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cache_path = tmp_path / "cache.json"
    doc_a = _prepare_cached_doc_dir(tmp_path, name="doc_a", source_version="sv1", published_version="pv1", cache_path=cache_path)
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

    res1 = pipeline.publish_document(doc_a, workspace_id="ws-a")
    assert res1.commit_pointer is not None
    gen1_dense = res1.commit_pointer.dense_generation
    assert gen1_dense is not None

    # Publish v2 without cleanup so gen1_dense remains in Qdrant as a candidate stale generation.
    doc_a_v2 = _prepare_cached_doc_dir(
        tmp_path,
        name="doc_a",
        source_version="sv2",
        published_version="pv2",
        body_text="Updated revenue figure 45 million USD.",
        cache_path=cache_path,
        vector_seed=2.0,
    )
    monkeypatch.setattr(pipeline, "_post_commit_cleanup", lambda *args, **kwargs: ())
    res2 = pipeline.publish_document(doc_a_v2, workspace_id="ws-a")
    assert res2.commit_pointer is not None
    gen2_dense = res2.commit_pointer.dense_generation
    assert gen2_dense is not None
    monkeypatch.undo()

    # Deterministic barrier: pause right next_after protected_generations() returns, before Qdrant deletion.
    entered_protected = threading.Event()
    allow_delete = threading.Event()
    orig_protected = cs.protected_generations

    def _barrier_protected(ws: str, doc: str) -> set[str]:
        res = orig_protected(ws, doc)
        entered_protected.set()
        assert allow_delete.wait(timeout=5.0)
        return res

    monkeypatch.setattr(cs, "protected_generations", _barrier_protected)

    warnings_holder: list[tuple[str, ...]] = []

    def _run_cleanup() -> None:
        warnings_holder.append(
            CombinedBaselinePipeline._post_commit_cleanup(
                pipeline,
                "ws-a",
                "doc_a",
                "doc_a",
                keep_dense_gen=gen2_dense,
                keep_bm25_gen=res2.commit_pointer.bm25_generation,
            )
        )

    t = threading.Thread(target=_run_cleanup)
    t.start()
    assert entered_protected.wait(timeout=5.0)
    # Concurrent reader pins gen1_dense AFTER protected_generations() returned!
    cs.pin_generation("late-pin", "ws-a", "doc_a", gen1_dense)
    allow_delete.set()
    t.join(timeout=5.0)

    pts = dense.list_document_points(DenseIndexConfig(), "ws-a", "doc_a")
    gens_present = {str((pt.payload or {}).get("index_generation")) for pt in pts}
    assert gen1_dense in gens_present, "Cleanup deleted a generation pinned next_after protected_generations()"


def test_execution_state_settlement_failure_next_after_durable_commit(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cache_path = tmp_path / "cache.json"
    doc_a = _prepare_cached_doc_dir(tmp_path, name="doc_a", cache_path=cache_path)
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

    orig_save = cs.save_execution_state
    calls = {"n": 0}

    def _fail_settlement_once(state):
        if state.status == "COMMITTED" and calls["n"] == 0:
            calls["n"] += 1
            raise RuntimeError("transient execution state settlement failure")
        return orig_save(state)

    monkeypatch.setattr(cs, "save_execution_state", _fail_settlement_once)

    res = pipeline.publish_document(doc_a, workspace_id="ws-a")
    assert res.status == "PUBLISHED"
    assert res.commit_pointer is not None
    assert len(res.attempts) == 0, "Already committed publication must not be retried"

    # Committed generations must still exist in Dense and BM25 stores.
    pts = dense.list_document_points(DenseIndexConfig(), "ws-a", "doc_a")
    assert {str((pt.payload or {}).get("index_generation")) for pt in pts} == {res.commit_pointer.dense_generation}


def test_committed_dataset_column_pagination_over_100(tmp_path: Path) -> None:
    from phase2.datasets import DatasetRegistry, JsonlDatasetProvider

    csv_path = tmp_path / "wide.csv"
    headers = ",".join(f"metric_{i:03d}" for i in range(110))
    values = ",".join(str(i) for i in range(110))
    csv_path.write_text(f"{headers}\n{values}\n", encoding="utf-8")

    cs = PublicationCommitStore(tmp_path / "commit.sqlite")
    reg = DatasetRegistry(tmp_path / "registry.sqlite")
    km = KnowledgeMapStore(tmp_path / "km.sqlite", registry=reg)
    dense = QdrantDenseIndexStore(path=tmp_path / "qdrant")
    lexical = BM25LexicalIndexStore(path=tmp_path / "bm25")
    pipeline = CombinedBaselinePipeline(
        commit_store=cs,
        knowledge_map=km,
        dense_store=dense,
        dense_config=DenseIndexConfig(),
        lexical_store=lexical,
        dataset_registry=reg,
        dataset_provider=JsonlDatasetProvider(reg),
    )
    res = pipeline.publish_dataset(
        workspace_id="ws-a",
        document_id="wide_ds",
        source_path=csv_path,
        artifact_output_root=tmp_path / "ds_out",
        header_policy="first_row",
        schema_authorized=True,
    )
    assert res.status in {"PUBLISHED", "DEGRADED"}
    reader = CommittedSnapshotReader(
        cs, knowledge_map=km, dense_store=dense, lexical_store=lexical, dataset_registry=reg,
    )
    cols = _collect_all(reader.find_columns, "ws-a", "metric_", document_id="wide_ds", limit=30)
    assert len(cols) == 110
    assert len({hit.reference.endpoint.id for hit in cols}) == 110
    sheets = _collect_all(reader.list_sheets, "ws-a", "wide_ds", limit=10)
    assert len(sheets) == 1

