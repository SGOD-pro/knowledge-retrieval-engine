"""Typed contracts, failure classifications, and commit pointers for the combined baseline pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from phase2.datasets.contracts import DatasetRegistration
from phase2.indexing.contracts import DocumentIndexResult
from phase2.indexing.lexical_contracts import DocumentLexicalResult
from phase2.knowledge_map.contracts import SourceSummary

PipelineMode = Literal["document", "dataset"]
PipelineStage = Literal[
    "phase1_extraction",
    "chunking",
    "embedding_preparation",
    "embedding_generation",
    "dense_indexing",
    "bm25_indexing",
    "dataset_registration",
    "knowledge_map",
    "commit",
]
FailureKind = Literal["transient", "throttled", "conflict", "corrupted", "permanent"]
PipelineStatus = Literal["PUBLISHED", "DEGRADED", "FAILED", "DELETED"]


class TransientStorageError(RuntimeError):
    """Retryable storage or I/O error."""


class ThrottledError(RuntimeError):
    """Provider rate-limit / throttling error."""


class PublicationConflictError(RuntimeError):
    """Concurrent publication or deletion superseded the staged state."""


class CorruptedArtifactError(ValueError):
    """Artifact checksum or structure corruption that may be regenerated if safe."""


class UncertainProviderOutcomeError(RuntimeError):
    """Paid provider call outcome is uncertain and must not be blindly repeated."""


class UnauthorizedPublicationError(PermissionError):
    """Workspace or schema authorization failure."""


class AttemptRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    attempt: int = Field(ge=1)
    stage: PipelineStage
    failure_kind: FailureKind
    reason: str
    backoff_ms: float = Field(ge=0.0)
    timestamp: str


class CommitPointer(BaseModel):
    """Single durable authoritative pointer controlling visibility across all stores."""

    model_config = ConfigDict(frozen=True)

    schema_version: Literal[1] = 1
    workspace_id: str
    document_id: str
    search_key: str
    source_version: str
    published_version: str
    publication_id: str
    kind: PipelineMode
    status: Literal["ACTIVE", "DEGRADED", "DELETED"]
    artifact_dir: str | None = None
    dataset_id: str | None = None
    dataset_artifact_id: str | None = None
    dense_generation: str | None = None
    dense_status: str = "UNAVAILABLE"
    dense_digest: str | None = None
    bm25_generation: str | None = None
    bm25_status: str = "UNAVAILABLE"
    bm25_digest: str | None = None
    knowledge_map_revision: int | None = None
    knowledge_map_digest: str | None = None
    fence_revision: int = Field(default=1, ge=1)
    limitations: tuple[str, ...] = ()
    committed_at: str


class ExecutionState(BaseModel):
    """Persisted pipeline execution state for bounded retry and restart recovery."""

    workspace_id: str
    document_id: str
    source_version: str
    published_version: str
    publication_id: str
    kind: PipelineMode
    completed_stages: list[PipelineStage] = Field(default_factory=list)
    stage_digests: dict[str, str] = Field(default_factory=dict)
    staged_dense_gen: str | None = None
    staged_bm25_gen: str | None = None
    artifact_dir: str | None = None
    dataset_id: str | None = None
    dataset_artifact_id: str | None = None
    dense_result_json: dict[str, Any] | None = None
    bm25_result_json: dict[str, Any] | None = None
    attempts: list[AttemptRecord] = Field(default_factory=list)
    status: Literal["IN_PROGRESS", "COMMITTED", "FAILED"] = "IN_PROGRESS"
    failed_stage: PipelineStage | None = None
    failure_kind: FailureKind | None = None
    failure_reason: str | None = None
    updated_at: str


@dataclass(frozen=True, slots=True)
class PipelineResult:
    """Structured outcome of a combined atomic baseline publication run."""

    status: PipelineStatus
    commit_pointer: CommitPointer | None
    previous_pointer: CommitPointer | None
    knowledge_map_summary: SourceSummary | None
    dense_result: DocumentIndexResult | None
    bm25_result: DocumentLexicalResult | None
    dataset_registration: DatasetRegistration | None
    stage_timings_ms: dict[str, float]
    attempts: tuple[AttemptRecord, ...]
    failed_stage: PipelineStage | None = None
    failure_kind: FailureKind | None = None
    failure_reason: str | None = None
    limitations: tuple[str, ...] = ()


__all__ = [
    "AttemptRecord",
    "CommitPointer",
    "CorruptedArtifactError",
    "ExecutionState",
    "FailureKind",
    "PipelineMode",
    "PipelineResult",
    "PipelineStage",
    "PipelineStatus",
    "PublicationConflictError",
    "ThrottledError",
    "TransientStorageError",
    "UnauthorizedPublicationError",
    "UncertainProviderOutcomeError",
]
