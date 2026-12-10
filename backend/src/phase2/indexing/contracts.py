"""Typed contracts for Phase 2 dense vector indexing and search."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from phase2.embedding.titan import TITAN_V2_DIMENSIONS, TITAN_V2_MODEL_ID

DenseIndexStatus = Literal["INDEXED", "PARTIAL", "UNAVAILABLE"]


@dataclass(frozen=True, slots=True)
class DenseIndexConfig:
    """Immutable configuration for Qdrant dense vector indexing."""

    collection_name: str = "kre_dense_v2"
    model_id: str = TITAN_V2_MODEL_ID
    dimensions: int = TITAN_V2_DIMENSIONS
    normalize: bool = True
    metric: Literal["cosine"] = "cosine"
    batch_size: int = 128


@dataclass(frozen=True, slots=True)
class DenseIndexRecord:
    """Single evidence record prepared for dense vector storage."""

    point_id: str
    workspace_id: str
    document: str
    input_id: str
    evidence_type: str
    admission_tier: str
    original_content_sha256: str
    payload_sha256: str
    sanitized: bool
    source_version: str
    published_version: str
    heading_path: tuple[str, ...]
    page_refs: tuple[int, ...]
    text: str
    cache_key: str
    model_id: str
    dimensions: int
    normalize: bool
    index_generation: str = ""


@dataclass(frozen=True, slots=True)
class DenseIndexSearchHit:
    """Workspace-scoped cosine search hit from the dense index."""

    point_id: str
    score: float
    workspace_id: str
    document: str
    input_id: str
    evidence_type: str
    source_version: str
    published_version: str
    original_content_sha256: str
    payload_sha256: str
    heading_path: tuple[str, ...]
    page_refs: tuple[int, ...]
    text: str
    index_generation: str = ""


@dataclass(frozen=True, slots=True)
class DocumentIndexResult:
    """Publication summary for a single document in the dense index."""

    document: str
    workspace_id: str
    status: DenseIndexStatus
    indexed_count: int
    unique_vectors_count: int
    deduplicated_count: int
    excluded_rejected_count: int
    excluded_unresolved_count: int
    excluded_failed_count: int
    deleted_stale_count: int
    source_version: str
    published_version: str
    index_sha256: str | None
    build_ms: float
    index_generation: str = ""
    reason: str | None = None


@dataclass(frozen=True, slots=True)
class WorkspaceIndexReport:
    """Aggregated workspace-level dense index publication report."""

    workspace_id: str
    collection_name: str
    model_id: str
    dimensions: int
    total_documents: int
    indexed_documents: int
    partial_documents: int
    unavailable_documents: int
    total_indexed_records: int
    total_unique_vectors: int
    total_deduplicated_records: int
    total_excluded_rejected: int
    total_excluded_unresolved: int
    total_excluded_failed: int
    total_deleted_stale: int
    build_ms: float
    documents: tuple[DocumentIndexResult, ...]
