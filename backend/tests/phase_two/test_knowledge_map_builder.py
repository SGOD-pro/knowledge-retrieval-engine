from pathlib import Path

import pytest

from phase1.datasets import extract_dataset
from phase2.datasets import DatasetRegistry, JsonlDatasetProvider, index_registered_dataset_lexical
from phase2.indexing.lexical_store import BM25LexicalIndexStore
from phase2.knowledge_map.builder import build_dataset_map, build_document_map
from phase2.knowledge_map.contracts import DocumentMap, EndpointRef, LocalRelationship, VerifiedRelationship


OUTPUT = Path(__file__).resolve().parents[2] / "output"


def test_canonical_projection_preserves_hierarchy_without_storing_bodies():
    document = build_document_map(OUTPUT / "2501.09166v1", workspace_id="qualification")
    assert document.sections[0].id == "45"
    assert document.sections[1].parent_id == "45"
    assert document.sections[1].heading_path[0] == document.sections[0].title
    assert document.evidence[0].type == "narrative"
    assert any(edge.strength == "proximity" and edge.kind == "next_chunk_id" for edge in document.edges)
    assert any(edge.strength == "explicit" and edge.kind == "section" for edge in document.edges)
    assert not {"text", "content", "vector", "spans"} & document.evidence[0].model_dump().keys()
    assert document.dense.status == document.bm25.status == "UNAVAILABLE"


def test_contracts_reject_dangling_edges_and_cross_workspace_relationships():
    ref = EndpointRef(kind="evidence", id="missing")
    with pytest.raises(ValueError, match="Dangling"):
        DocumentMap(workspace_id="test", document_id="doc", filename="doc.pdf", document_type="pdf",
                    source_version="src", published_version="published", search_key="doc",
                    edges=(LocalRelationship(source=ref, target=EndpointRef(kind="block", id="also-missing"),
                                             kind="parent_id", strength="explicit"),))
    with pytest.raises(ValueError, match="workspace"):
        VerifiedRelationship(
            source={"workspace_id": "one", "document_id": "doc", "source_version": "1",
                    "published_version": "2", "endpoint": ref},
            target={"workspace_id": "two", "document_id": "other", "source_version": "1",
                    "published_version": "2", "endpoint": ref},
            verification_ref="approval-123",
        )


def test_existing_canonical_explicit_references_remain_distinct_from_proximity():
    document = build_document_map(OUTPUT / "2412.20875v1", workspace_id="qualification")
    assert {edge.kind for edge in document.edges if edge.strength == "explicit"} >= {
        "explicit_reference", "caption_id", "section",
    }
    assert all(edge.kind in {"next_chunk_id", "previous_chunk_id", "referred_to_by"}
               for edge in document.edges if edge.strength == "proximity")


def test_dataset_map_preserves_partial_sheet_coverage_and_verified_generation(tmp_path):
    corpus = OUTPUT.parents[1] / "data" / "non_pdf_formats" / "MO_Post_2024_25.csv"
    artifact = extract_dataset(corpus, tmp_path / "artifacts", workspace_id="one", document_id="doc",
                               schema_authorized=False)
    registry = DatasetRegistry(tmp_path / "registry.sqlite")
    provider = JsonlDatasetProvider(registry)
    store = BM25LexicalIndexStore()
    try:
        registration = registry.register(artifact.directory, workspace_id="one", document_id="doc",
                                         source_version=artifact.manifest.source_version)
        earlier = index_registered_dataset_lexical(registration, store=store, registry=registry)
        latest = index_registered_dataset_lexical(registration, store=store, registry=registry)
        with pytest.raises(ValueError, match="Stale BM25"):
            build_dataset_map(registry, provider, workspace_id="one", dataset_id=registration.dataset_id,
                              lexical_result=earlier, lexical_store=store)
        projected = build_dataset_map(registry, provider, workspace_id="one", dataset_id=registration.dataset_id,
                                      lexical_result=latest, lexical_store=store)
        sheet, = projected.sheets
        assert sheet.coverage == "partial"
        assert projected.coverage.unresolved == 1 and projected.coverage.status == "PARTIAL"
        assert projected.bm25.generation == latest.index_generation
        assert projected.dataset.capabilities.lexical_discovery
        assert tuple(col.name for col in sheet.columns) == tuple(f"Column {i}" for i in range(1, 1 + len(sheet.columns)))
        assert projected.evidence[0].embedding_input_ids == (f"dataset:{sheet.id}:schema",)
        assert {"sheet", "column"} <= {edge.target.kind for edge in projected.edges}
    finally:
        registry.close()
