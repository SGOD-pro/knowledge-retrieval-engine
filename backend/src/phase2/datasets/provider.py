"""Storage-neutral DatasetProvider implementation backed by Phase 1 JSONL artifacts."""

from __future__ import annotations

import base64
import json
from collections.abc import Iterator, Sequence
from hashlib import sha256
from typing import cast

from phase1.datasets.artifact import DatasetArtifact, load_dataset
from phase1.datasets.contracts import Cell, ColumnProfile, DatasetManifest, RowRecord, SheetProfile
from phase2.datasets.contracts import (
    ColumnSelector,
    DatasetDiscoveryRef,
    DatasetProvider,
    DatasetRegistration,
    RecordPage,
    SheetSelector,
    redact_sheet_profile,
)
from phase2.datasets.registry import DatasetRegistry

MAX_DATASET_PAGE_SIZE = 1000

def _cursor_integrity_checksum(payload: dict[str, object]) -> str:
    """Compute an unkeyed SHA-256 integrity checksum for cursor fields (not authentication)."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return sha256(canonical.encode("utf-8")).hexdigest()


def _encode_cursor(
    *,
    workspace_id: str,
    dataset_id: str,
    artifact_id: str,
    source_version: str,
    sheet_id: str,
    include_headers: bool,
    projection_key: str,
    last_source_row: int,
) -> str:
    body: dict[str, object] = {
        "w": workspace_id,
        "d": dataset_id,
        "a": artifact_id,
        "v": source_version,
        "s": sheet_id,
        "h": include_headers,
        "p": projection_key,
        "r": last_source_row,
    }
    body["chk"] = _cursor_integrity_checksum(body)
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii")


def _decode_cursor(
    cursor: str,
    *,
    workspace_id: str,
    dataset_id: str,
    artifact_id: str,
    source_version: str,
    sheet_id: str,
    include_headers: bool,
    projection_key: str,
) -> int:
    try:
        raw = base64.urlsafe_b64decode(cursor.encode("ascii"))
        body = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise ValueError("Invalid dataset pagination cursor") from exc
    if not isinstance(body, dict) or "chk" not in body:
        raise ValueError("Malformed dataset pagination cursor")
    chk = body.pop("chk", None)
    if chk != _cursor_integrity_checksum(body):
        raise ValueError("Corrupted dataset pagination cursor")
    expected = {
        "w": workspace_id,
        "d": dataset_id,
        "a": artifact_id,
        "v": source_version,
        "s": sheet_id,
        "h": include_headers,
        "p": projection_key,
    }
    for key, value in expected.items():
        if body.get(key) != value:
            raise ValueError("Stale or mismatched dataset pagination cursor")
    last_row = body.get("r")
    if type(last_row) is not int or last_row < 0:
        raise ValueError("Invalid row coordinate in dataset pagination cursor")
    return last_row


def _resolve_projection(
    manifest: DatasetManifest,
    sheet: SheetProfile,
    columns: Sequence[ColumnSelector] | None,
) -> tuple[tuple[ColumnProfile, ...], tuple[int, ...] | None, str]:
    if columns is None:
        return sheet.columns, None, "*"
    if not columns:
        raise ValueError("Column projection must select at least one column")
    by_id = {col.column_id: (idx, col) for idx, col in enumerate(sheet.columns)}
    by_pos = {col.source_column: (idx, col) for idx, col in enumerate(sheet.columns)}
    confirmed_names: dict[str, list[tuple[int, ColumnProfile]]] = {}
    if sheet.header_detection == "confirmed" and manifest.schema_authorized:
        for idx, col in enumerate(sheet.columns):
            confirmed_names.setdefault(col.name, []).append((idx, col))

    selected_profiles: list[ColumnProfile] = []
    selected_indices: list[int] = []
    for selector in columns:
        if type(selector) is int:
            match = by_pos.get(selector)
            if match is None:
                raise ValueError(f"Unknown column index {selector!r} for sheet {sheet.sheet_id}")
            idx, col = match
        elif isinstance(selector, str):
            match = by_id.get(selector)
            if match is not None:
                idx, col = match
            elif selector in confirmed_names:
                matches = confirmed_names[selector]
                if len(matches) > 1:
                    raise ValueError(
                        f"Ambiguous duplicate column name {selector!r}; select by column_id or 1-based position"
                    )
                idx, col = matches[0]
            else:
                raise ValueError(f"Unknown or unauthorized column selector {selector!r} for sheet {sheet.sheet_id}")
        else:
            raise ValueError(f"Unsupported column selector type: {type(selector).__name__}")
        selected_indices.append(idx)
        selected_profiles.append(col)

    projection_key = ",".join(col.column_id for col in selected_profiles)
    return tuple(selected_profiles), tuple(selected_indices), projection_key


def _project_record(record: RowRecord, indices: tuple[int, ...] | None) -> RowRecord:
    if indices is None:
        return record
    projected = tuple(
        record.cells[idx] if idx < len(record.cells) else Cell(type="null", value=None)
        for idx in indices
    )
    return RowRecord(
        row_id=record.row_id,
        source_row=record.source_row,
        kind=record.kind,
        cells=projected,
    )


class JsonlDatasetProvider(DatasetProvider):
    """Reads version-bound schemas, typed streams, and cursor pages from JSONL artifacts."""

    def __init__(self, registry: DatasetRegistry, *, verify_integrity: bool = True) -> None:
        self._registry = registry
        self._verify_integrity = verify_integrity

    def _open_artifact(
        self,
        workspace_id: str,
        dataset_id: str,
        *,
        expected_artifact_id: str | None = None,
        expected_source_version: str | None = None,
    ) -> tuple[DatasetRegistration, DatasetArtifact]:
        registration = None
        if expected_artifact_id is not None and expected_source_version is not None:
            registration = self._registry.get_dataset_generation(
                workspace_id,
                dataset_id,
                artifact_id=expected_artifact_id,
                source_version=expected_source_version,
            )
        if registration is None:
            registration = self._registry.get_dataset(workspace_id, dataset_id)
        if registration is None:
            raise KeyError(f"Dataset not registered for workspace={workspace_id!r}: {dataset_id}")
        if expected_artifact_id is not None and registration.artifact_id != expected_artifact_id:
            raise ValueError("Stale artifact_id reference")
        if expected_source_version is not None and registration.source_version != expected_source_version:
            raise ValueError("Stale source_version reference")
        if self._verify_integrity:
            artifact = load_dataset(
                registration.artifact_dir,
                workspace_id=registration.workspace_id,
                document_id=registration.document_id,
                source_version=registration.source_version,
            )
            if artifact.manifest.artifact_id != registration.artifact_id:
                raise ValueError("Registered artifact_id does not match artifact on disk")
        else:
            artifact = DatasetArtifact(registration.artifact_dir, registration.manifest)
        return registration, artifact

    def _resolve_open_sheet(
        self,
        workspace_id: str,
        dataset_id: str,
        sheet_ref: SheetSelector = None,
        *,
        expected_artifact_id: str | None = None,
        expected_source_version: str | None = None,
    ) -> tuple[DatasetRegistration, DatasetArtifact, SheetProfile]:
        registration, artifact = self._open_artifact(
            workspace_id,
            dataset_id,
            expected_artifact_id=expected_artifact_id,
            expected_source_version=expected_source_version,
        )
        sheets = artifact.manifest.sheets
        if sheet_ref is None:
            if len(sheets) > 1:
                raise ValueError(
                    f"Ambiguous unnamed sheet selection for multi-sheet dataset {dataset_id} "
                    f"({len(sheets)} sheets); specify sheet_id, sheet name, or 1-based index"
                )
            return registration, artifact, sheets[0]
        if type(sheet_ref) is int:
            for sheet in sheets:
                if sheet.source_sheet == sheet_ref:
                    return registration, artifact, sheet
            raise ValueError(f"Unknown sheet index {sheet_ref!r} in dataset {dataset_id}")
        if isinstance(sheet_ref, str):
            for sheet in sheets:
                if sheet.sheet_id == sheet_ref or sheet.name == sheet_ref:
                    return registration, artifact, sheet
            raise ValueError(f"Unknown sheet {sheet_ref!r} in dataset {dataset_id}")
        raise ValueError(f"Unsupported sheet selector: {sheet_ref!r}")

    def resolve_sheet(
        self,
        workspace_id: str,
        dataset_id: str,
        sheet_ref: SheetSelector = None,
        *,
        expected_artifact_id: str | None = None,
        expected_source_version: str | None = None,
    ) -> tuple[DatasetDiscoveryRef, SheetProfile]:
        registration, artifact, sheet = self._resolve_open_sheet(
            workspace_id,
            dataset_id,
            sheet_ref,
            expected_artifact_id=expected_artifact_id,
            expected_source_version=expected_source_version,
        )
        return registration.discovery_ref(), redact_sheet_profile(artifact.manifest, sheet)

    def get_schema(
        self,
        workspace_id: str,
        dataset_id: str,
        sheet_ref: SheetSelector = None,
        *,
        expected_artifact_id: str | None = None,
        expected_source_version: str | None = None,
    ) -> tuple[SheetProfile, tuple[str, ...]]:
        _, sheet = self.resolve_sheet(
            workspace_id,
            dataset_id,
            sheet_ref,
            expected_artifact_id=expected_artifact_id,
            expected_source_version=expected_source_version,
        )
        names = tuple(col.name for col in sheet.columns)
        return sheet, names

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
    ) -> Iterator[RowRecord]:
        if limit is not None and limit < 0:
            raise ValueError("limit must be non-negative")
        registration, artifact, sheet = self._resolve_open_sheet(
            workspace_id,
            dataset_id,
            sheet_ref,
            expected_artifact_id=expected_artifact_id,
            expected_source_version=expected_source_version,
        )
        if sheet.coverage == "unavailable":
            raise ValueError(f"Sheet {sheet.sheet_id} is unavailable for record streaming")
        _, indices, _ = _resolve_projection(registration.manifest, sheet, columns)

        def _iter() -> Iterator[RowRecord]:
            emitted = 0
            for record in artifact.iter_records(sheet.sheet_id):
                if not include_headers and record.kind == "header":
                    continue
                if limit is not None and emitted >= limit:
                    break
                emitted += 1
                yield _project_record(record, indices)

        return _iter()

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
    ) -> RecordPage:
        if type(page_size) is not int or not 1 <= page_size <= MAX_DATASET_PAGE_SIZE:
            raise ValueError(f"page_size must be between 1 and {MAX_DATASET_PAGE_SIZE}")
        registration, artifact, sheet = self._resolve_open_sheet(
            workspace_id,
            dataset_id,
            sheet_ref,
            expected_artifact_id=expected_artifact_id,
            expected_source_version=expected_source_version,
        )
        if sheet.coverage == "unavailable":
            raise ValueError(f"Sheet {sheet.sheet_id} is unavailable for pagination")
        selected_columns, indices, projection_key = _resolve_projection(registration.manifest, sheet, columns)
        redacted_sheet = redact_sheet_profile(registration.manifest, sheet)
        redacted_by_id = {col.column_id: col for col in redacted_sheet.columns}
        authorized_selected = tuple(redacted_by_id[col.column_id] for col in selected_columns)
        after_row = 0
        if cursor is not None:
            after_row = _decode_cursor(
                cursor,
                workspace_id=workspace_id,
                dataset_id=dataset_id,
                artifact_id=registration.artifact_id,
                source_version=registration.source_version,
                sheet_id=sheet.sheet_id,
                include_headers=include_headers,
                projection_key=projection_key,
            )

        collected: list[RowRecord] = []
        has_more = False
        for record in artifact.iter_records(sheet.sheet_id):
            if not include_headers and record.kind == "header":
                continue
            if record.source_row <= after_row:
                continue
            if len(collected) == page_size:
                has_more = True
                break
            collected.append(_project_record(record, indices))

        next_cursor = None
        if has_more and collected:
            next_cursor = _encode_cursor(
                workspace_id=workspace_id,
                dataset_id=dataset_id,
                artifact_id=registration.artifact_id,
                source_version=registration.source_version,
                sheet_id=sheet.sheet_id,
                include_headers=include_headers,
                projection_key=projection_key,
                last_source_row=collected[-1].source_row,
            )
        return RecordPage(
            dataset_id=dataset_id,
            artifact_id=registration.artifact_id,
            source_version=registration.source_version,
            sheet_id=sheet.sheet_id,
            selected_columns=authorized_selected,
            records=tuple(collected),
            next_cursor=next_cursor,
            has_more=has_more,
            total_sheet_rows=sheet.row_count,
            total_sheet_records=sheet.record_count,
        )


__all__ = ["JsonlDatasetProvider"]
