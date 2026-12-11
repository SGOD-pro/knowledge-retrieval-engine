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


def redact_sheet_profile(manifest: DatasetManifest, sheet: SheetProfile) -> SheetProfile:
    """Return a SheetProfile with column names redacted to authorized discovery labels."""
    redacted_columns = tuple(
        ColumnProfile(
            column_id=col.column_id,
            source_column=col.source_column,
            name=manifest.display_column_name(col, sheet),
            types=col.types,
            units=col.units,
            null_count=col.null_count,
            empty_string_count=col.empty_string_count,
        )
        for col in sheet.columns
    )
    return SheetProfile(
        sheet_id=sheet.sheet_id,
        source_sheet=sheet.source_sheet,
        name=sheet.name,
        visibility=sheet.visibility,
        header_row=sheet.header_row,
        header_policy=sheet.header_policy,
        header_detection=sheet.header_detection,
        row_count=sheet.row_count,
        record_count=sheet.record_count,
        columns=redacted_columns,
        coverage=sheet.coverage,
        limitations=sheet.limitations,
        formula_availability=sheet.formula_availability,
        formula_cells=sheet.formula_cells,
        formula_cache_unverified=sheet.formula_cache_unverified,
        formula_cache_missing=sheet.formula_cache_missing,
        formula_expression_unavailable=sheet.formula_expression_unavailable,
        records_path=sheet.records_path,
        records_sha256=sheet.records_sha256,
        schema_sha256=sheet.schema_sha256,
    )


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

    def discovery_ref(self) -> DatasetDiscoveryRef:
        return DatasetDiscoveryRef(
            workspace_id=self.workspace_id,
            document_id=self.document_id,
            dataset_id=self.dataset_id,
            artifact_id=self.artifact_id,
            source_version=self.source_version,
            published_generation=self.published_generation,
            coverage=self.coverage,
            readiness=self.readiness,
            capabilities=self.capabilities,
        )


@dataclass(frozen=True, slots=True)
class DatasetDiscoveryRef:
    """Authorized identity and capabilities without paths or canonical metadata."""

    workspace_id: str
    document_id: str
    dataset_id: str
    artifact_id: str
    source_version: str
    published_generation: str
    coverage: Literal["complete", "partial"]
    readiness: DatasetReadiness
    capabilities: CapabilitySet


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
    ) -> tuple[DatasetDiscoveryRef, SheetProfile]: ...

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
    "DatasetDiscoveryRef",
    "DatasetManifest",
    "DatasetProvider",
    "DatasetReadiness",
    "DatasetRegistration",
    "DatasetSourceRef",
    "RecordPage",
    "RowRecord",
    "SheetProfile",
    "SheetSelector",
    "redact_sheet_profile",
]
