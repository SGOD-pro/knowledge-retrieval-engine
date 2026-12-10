"""Typed contracts for Phase 2 batch embedding admission, execution, and readiness."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

ReadinessStatus = Literal["READY", "PARTIAL", "NOT_READY", "DRY_RUN"]


@dataclass(frozen=True, slots=True)
class ApprovedApprovalRecord:
    """Version-bound semantic verification pin for a single embedding input."""

    document: str
    input_id: str
    type: str
    content_sha256: str
    source_version: str
    published_version: str
    manifest_sha256: str


@dataclass(frozen=True, slots=True)
class RejectionRecord:
    """Version-bound rejection entry for an embedding input."""

    input_id: str
    content_sha256: str
    reason: str
    source_version: str = ""
    published_version: str = ""
    document: str = ""

    def matches(self, rec: dict[str, Any]) -> bool:
        if str(rec.get("id", "")) != self.input_id:
            return False
        if self.content_sha256 and str(rec.get("content_sha256", "")) != self.content_sha256:
            return False
        src = rec.get("source", {})
        if self.source_version and str(src.get("source_version", "")) != self.source_version:
            return False
        if self.published_version and str(src.get("published_version", "")) != self.published_version:
            return False
        return True


@dataclass(frozen=True, slots=True)
class EvidenceRejectionSet:
    """Collection of version-bound rejection records indexed by input_id."""

    records_by_id: dict[str, RejectionRecord]

    @classmethod
    def empty(cls) -> EvidenceRejectionSet:
        return cls(records_by_id={})

    @classmethod
    def from_records(cls, rows: list[dict[str, Any]]) -> EvidenceRejectionSet:
        records: dict[str, RejectionRecord] = {}
        for row in rows:
            iid = row.get("input_id")
            if not iid:
                raise ValueError(f"Unresolved rejected input without input_id: {row}")
            records[str(iid)] = RejectionRecord(
                input_id=str(iid),
                content_sha256=str(row.get("content_sha256", "")),
                reason=str(row.get("reason", "manually_rejected")),
                source_version=str(row.get("source_version", "")),
                published_version=str(row.get("published_version", "")),
                document=str(row.get("document", "")),
            )
        return cls(records_by_id=records)

    def match_reason(self, rec: dict[str, Any]) -> str | None:
        entry = self.records_by_id.get(str(rec.get("id", "")))
        if entry is None:
            return None
        return entry.reason if entry.matches(rec) else None


@dataclass(frozen=True, slots=True)
class ApprovedInputGate:
    """Explicit semantic verification pins and version-bound rejected inputs."""

    approved_by_id: dict[str, ApprovedApprovalRecord]
    rejections: EvidenceRejectionSet

    @property
    def approved_ids(self) -> frozenset[str]:
        return frozenset(self.approved_by_id)

    @property
    def excluded_failed_ids(self) -> frozenset[str]:
        return frozenset(self.rejections.records_by_id)

    @property
    def excluded_reasons(self) -> dict[str, str]:
        return {iid: rec.reason for iid, rec in self.rejections.records_by_id.items()}

    @classmethod
    def from_manifest(cls, manifest_path: Path) -> ApprovedInputGate:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        approved: dict[str, ApprovedApprovalRecord] = {}
        for row in raw.get("approved_inputs", []):
            rec = ApprovedApprovalRecord(
                document=str(row["document"]),
                input_id=str(row["input_id"]),
                type=str(row["type"]),
                content_sha256=str(row["content_sha256"]),
                source_version=str(row["source_version"]),
                published_version=str(row["published_version"]),
                manifest_sha256=str(row["manifest_sha256"]),
            )
            approved[rec.input_id] = rec
        rejections = EvidenceRejectionSet.from_records(raw.get("excluded_failed_inputs", []))
        return cls(approved_by_id=approved, rejections=rejections)


@dataclass(frozen=True, slots=True)
class EmbeddingRecordOutcome:
    """Execution outcome for a single admitted embedding input."""

    input_id: str
    type: str
    admission_tier: str  # "source_verified" | "auto_admitted"
    original_content_sha256: str
    payload_sha256: str
    sanitized: bool
    source_version: str
    cache_key: str
    status: str  # "embedded" | "cached" | "failed" | "planned"
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None = None
    attempts: int = 0
    retries: int = 0
    throttled_calls: int = 0
    uncertain_calls: int = 0
    confirmed_cost_usd: str = "0"
    reason: str | None = None
    request_id: str | None = None

    @property
    def content_sha256(self) -> str:
        return self.payload_sha256


@dataclass(frozen=True, slots=True)
class DocumentEmbeddingResult:
    """Document-level admission, execution, cost, and readiness summary."""

    document: str
    workspace_id: str
    model_id: str
    dimensions: int
    normalize: bool
    manifest_sha256: str
    readiness_status: ReadinessStatus
    structurally_eligible_count: int
    excluded_count: int
    structural_exclusions_count: int
    genuine_unresolved_count: int
    approved_count: int
    source_verified_count: int
    auto_admitted_count: int
    rejected_count: int
    pending_review_count: int
    embedded_count: int
    cached_count: int
    failed_count: int
    deduplicated_count: int
    required_calls: int
    calls_attempted: int
    retries: int
    uncertain_calls: int
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None
    confirmed_cost_usd: str
    max_possible_cost_usd: str
    by_type: dict[str, dict[str, int]]
    admission_reasons: dict[str, int]
    rejection_reasons: dict[str, int]
    unresolved_reasons: dict[str, int]
    records: tuple[EmbeddingRecordOutcome, ...]
    throttled_calls: int = 0
    coverage_blockers: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class WorkspaceEmbeddingReport:
    """Aggregated workspace-level batch embedding report."""

    executed: bool
    workspace_id: str
    model_id: str
    region: str
    documents: tuple[DocumentEmbeddingResult, ...]
    total_documents: int
    ready_documents: int
    partial_documents: int
    not_ready_documents: int
    structurally_eligible_inputs: int
    excluded_inputs: int
    structural_exclusions_inputs: int
    genuine_unresolved_inputs: int
    approved_inputs: int
    source_verified_inputs: int
    auto_admitted_inputs: int
    rejected_inputs: int
    pending_review_inputs: int
    deduplicated_inputs: int
    cache_hits: int
    required_calls: int
    calls_attempted: int
    retries: int
    uncertain_calls: int
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None
    confirmed_cost_usd: str
    max_possible_cost_usd: str
    by_type: dict[str, dict[str, int]]
    throttled_calls: int = 0
