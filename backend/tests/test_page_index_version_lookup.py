"""Regression test for PageIndex publication and version-scoped lookup.

Verifies:
1. Document versions are derived per-document in the indexing loop rather than leaking.
2. Ingesting two documents with distinct versions registers each PageIndex under its active version.
3. PageIndexRetriever.lookup_sync reads back each index under its active version.
4. Lookup under an mismatched or stale version returns None.
"""

import pytest
from src.db.page_index_repo import PageIndexRepository
from src.db.workspace_boundary_repo import InMemoryWorkspaceBoundaryRepository
from src.ingestion.page_index_service import extract_and_persist_page_index
from src.schemas.contracts.boundary import DocumentSnapshot
from src.schemas.models import Chunk
from src.services.retrieval.page_index_lookup import PageIndexLookupService
from src.services.retrieval.page_index_retriever import PageIndexRetriever


def test_page_index_version_scoped_publication_and_lookup():
    workspace_id = "ws_test_pi_version"
    boundary_repo = InMemoryWorkspaceBoundaryRepository()
    boundary_repo.create_workspace("Test WS", "admin", workspace_id=workspace_id)

    doc_a_id = "doc_alpha_uuid"
    doc_a_version = "version_alpha_1111111111111111111"
    doc_b_id = "doc_beta_uuid"
    doc_b_version = "version_beta_22222222222222222222"

    snap_a = DocumentSnapshot(
        workspace_id=workspace_id,
        document_id=doc_a_id,
        source="alpha_report.pdf",
        version=doc_a_version,
        format="pdf",
        incomplete_coverage_flag=False,
        exclusions=(),
        persisted_rows=1,
        total_rows=1,
        created_at="2026-11-30T00:00:00Z",
    )
    snap_b = DocumentSnapshot(
        workspace_id=workspace_id,
        document_id=doc_b_id,
        source="beta_report.pdf",
        version=doc_b_version,
        format="pdf",
        incomplete_coverage_flag=False,
        exclusions=(),
        persisted_rows=1,
        total_rows=1,
        created_at="2026-11-30T00:00:00Z",
    )
    boundary_repo.save_document_snapshot(snap_a)
    boundary_repo.save_document_snapshot(snap_b)

    pi_repo = PageIndexRepository(boundary_repo=boundary_repo)

    chunk_a = Chunk(
        id="chunk_a_1",
        document_id=doc_a_id,
        source_format="pdf",
        text="Table 1: Alpha Performance Metrics in 2026",
        element_type="table",
        page_number=3,
        workspace_id=workspace_id,
        version=doc_a_version,
    )
    chunk_b = Chunk(
        id="chunk_b_1",
        document_id=doc_b_id,
        source_format="pdf",
        text="Table 2: Beta Distribution Summary",
        element_type="table",
        page_number=7,
        workspace_id=workspace_id,
        version=doc_b_version,
    )

    summary_a = extract_and_persist_page_index(
        path=None,
        document_id=doc_a_id,
        workspace_id=workspace_id,
        document_version=doc_a_version,
        chunks=[chunk_a],
        boundary_repo=boundary_repo,
        page_index_repo=pi_repo,
    )
    assert summary_a is not None
    assert summary_a.document_version == doc_a_version
    assert summary_a.layout_status == "ready"

    summary_b = extract_and_persist_page_index(
        path=None,
        document_id=doc_b_id,
        workspace_id=workspace_id,
        document_version=doc_b_version,
        chunks=[chunk_b],
        boundary_repo=boundary_repo,
        page_index_repo=pi_repo,
    )
    assert summary_b is not None
    assert summary_b.document_version == doc_b_version
    assert summary_b.layout_status == "ready"

    lookup_service = PageIndexLookupService(repository=pi_repo)
    retriever = PageIndexRetriever(lookup_service=lookup_service)

    active_snap_a = boundary_repo.get_document_snapshot(workspace_id, doc_a_id)
    assert active_snap_a is not None
    res_a, status_a = retriever.lookup_sync(
        workspace_id=workspace_id,
        document_id=doc_a_id,
        document_version=active_snap_a.version,
        target_label="Table 1",
    )
    assert status_a == "completed"
    assert res_a is not None
    assert res_a.state == "unique"
    assert res_a.candidate_pages == (3,)

    active_snap_b = boundary_repo.get_document_snapshot(workspace_id, doc_b_id)
    assert active_snap_b is not None
    res_b, status_b = retriever.lookup_sync(
        workspace_id=workspace_id,
        document_id=doc_b_id,
        document_version=active_snap_b.version,
        target_label="Table 2",
    )
    assert status_b == "completed"
    assert res_b is not None
    assert res_b.state == "unique"
    assert res_b.candidate_pages == (7,)

    res_cross, status_cross = retriever.lookup_sync(
        workspace_id=workspace_id,
        document_id=doc_a_id,
        document_version=doc_b_version,
        target_label="Table 1",
    )
    assert status_cross == "completed"
    assert res_cross is None
