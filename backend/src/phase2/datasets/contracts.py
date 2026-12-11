"""Typed contracts for Phase 2 dataset registration and storage-neutral reading."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol

from phase1.datasets.contracts import (
    ColumnProfile,
    DatasetManifest,
    DatasetSourceRef,
    RowRecord,
    SheetProfile,
)

DatasetReadiness = Literal["READY", "PARTIAL", "UNAVAILABLE"]
ColumnSelector = str | int
SheetSelector = str | int | None


@dataclass(frozen=True, slots=True)
class CapabilitySet:
    """Explicit operation and verification capabilities for a registered dataset."""

    schema_discovery: bool
    record_streaming: bool
    column_projection: bool
    pagination: bool
    dense_discovery: bool
    lexical_discovery: bool
    exact_calculations: bool
    limitations: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class DatasetRegistration:
    """Immutable registration record for an authorized Phase 1 dataset artifact."""

    workspace_id: str
    document_id: str
    dataset_id: str
    artifact_id: str
    artifact_dir: Path
    source_version: str
    source_sha256: str
    published_generation: str
    coverage: Literal["complete", "partial"]
    readiness: DatasetReadiness
    dense_ready: bool
    lexical_ready: bool
    capabilities: CapabilitySet
    manifest: DatasetManifest
    registered_at: str


@dataclass(frozen=True, slots=True)
class RecordPage:
    """Single version-bound page of typed dataset records."""

    dataset_id: str
    artifact_id: str
    source_version: str
    sheet_id: str
    selected_columns: tuple[ColumnProfile, ...]
    records: tuple[RowRecord, ...]
    next_cursor: str | None
    has_more: bool
    total_sheet_rows: int
    total_sheet_records: int


class DatasetProvider(Protocol):
    """Storage-neutral read contract implemented by JSONL, Parquet, or DB connectors."""

    def resolve_sheet(
        self,
        workspace_id: str,
        dataset_id: str,
        sheet_ref: SheetSelector = None,
        *,
        expected_artifact_id: str | None = None,
        expected_source_version: str | None = None,
    ) -> tuple[DatasetRegistration, SheetProfile]: ...

    def get_schema(
        self,
        workspace_id: str,
        dataset_id: str,
        sheet_ref: SheetSelector = None,
        *,
        expected_artifact_id: str | None = None,
        expected_source_version: str | None = None,
    ) -> tuple[SheetProfile, tuple[str, ...]]: ...

    def stream_records(
        self,
        workspace_id: str,
        dataset_id: str,
        sheet_ref: SheetSelector = None,
        *,
        columns: Sequence[ColumnSelector] | None = None,
        include_headers: bool = False,
        limit: int | None = None,
        expected_artifact_id: str | None = None,
        expected_source_version: str | None = None,
    ) -> Iterator[RowRecord]: ...

    def read_page(
        self,
        workspace_id: str,
        dataset_id: str,
        sheet_ref: SheetSelector = None,
        *,
        columns: Sequence[ColumnSelector] | None = None,
        include_headers: bool = False,
        page_size: int = 100,
        cursor: str | None = None,
        expected_artifact_id: str | None = None,
        expected_source_version: str | None = None,
    ) -> RecordPage: ...


__all__ = [
    "CapabilitySet",
    "ColumnProfile",
    "ColumnSelector",
    "DatasetManifest",
    "DatasetProvider",
    "DatasetReadiness",
    "DatasetRegistration",
    "DatasetSourceRef",
    "RecordPage",
    "RowRecord",
    "SheetProfile",
    "SheetSelector",
]
