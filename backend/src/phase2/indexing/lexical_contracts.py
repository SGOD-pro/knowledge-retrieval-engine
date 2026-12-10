"""Typed contracts for Phase 2 BM25 lexical indexing and search."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

LexicalIndexStatus = Literal["INDEXED", "PARTIAL", "UNAVAILABLE"]


@dataclass(frozen=True, slots=True)
class LexicalIndexConfig:
    """Immutable configuration for BM25Plus lexical indexing."""

    index_name: str = "kre_bm25_v1"
    k1: float = 1.5
    b: float = 0.75
    delta: float = 1.0


@dataclass(frozen=True, slots=True)
class LexicalIndexRecord:
    """Single canonical evidence record prepared for BM25 lexical storage."""

    doc_key: str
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
    searchable_text: str
    index_generation: str = ""


@dataclass(frozen=True, slots=True)
class LexicalSearchHit:
    """Workspace-scoped BM25 lexical search hit."""

    doc_key: str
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
    matched_terms: tuple[str, ...]
    index_generation: str = ""


@dataclass(frozen=True, slots=True)
class DocumentLexicalResult:
    """Publication summary for a single document in the BM25 lexical index."""

    document: str
    workspace_id: str
    status: LexicalIndexStatus
    indexed_count: int
    excluded_rejected_count: int
    excluded_unresolved_count: int
    excluded_structural_count: int
    deleted_stale_count: int
    source_version: str
    published_version: str
    index_sha256: str | None
    build_ms: float
    index_generation: str = ""
    reason: str | None = None
    coverage_blockers: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class WorkspaceLexicalReport:
    """Aggregated workspace-level BM25 lexical index publication report."""

    workspace_id: str
    index_name: str
    total_documents: int
    indexed_documents: int
    partial_documents: int
    unavailable_documents: int
    total_indexed_records: int
    total_excluded_rejected: int
    total_excluded_unresolved: int
    total_excluded_structural: int
    total_deleted_stale: int
    build_ms: float
    documents: tuple[DocumentLexicalResult, ...]
