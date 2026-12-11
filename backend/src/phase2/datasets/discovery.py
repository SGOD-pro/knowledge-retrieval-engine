"""Adapt authorized Phase 1 dataset metadata for Phase 2 embedding and BM25 discovery."""

from __future__ import annotations

import time
import uuid
from hashlib import sha256
from pathlib import Path

from phase1.datasets.contracts import DatasetManifest, SheetProfile
from phase2.contracts import (
    EmbeddingDocument,
    EmbeddingInput,
    EmbeddingManifest,
    EvidenceType,
)
from phase2.datasets.contracts import DatasetRegistration
from phase2.datasets.registry import DatasetRegistry
from phase2.embedding.preparation.builder import DEFAULT_BUDGET, EmbeddingPreparationConfig
from phase2.indexing.lexical_contracts import (
    DocumentLexicalResult,
    LexicalIndexConfig,
    LexicalIndexRecord,
)
from phase2.indexing.lexical_store import BM25LexicalIndexStore
from token_count import proven_token_upper_bound as byte_count


def _sheet_summary_lines(manifest: DatasetManifest, sheet: SheetProfile) -> tuple[list[str], list[str]]:
    header = [
        f"Dataset: {manifest.filename}",
        f"Sheet: {sheet.name} ({sheet.sheet_id})",
        f"Format: {manifest.format}",
        f"Coverage: {sheet.coverage}",
        f"Header detection: {sheet.header_detection}",
        f"Data rows: {sheet.row_count}",
        f"Physical records: {sheet.record_count}",
        f"Columns ({len(sheet.columns)}):",
    ]
    limitations = tuple(dict.fromkeys([*manifest.limitations, *sheet.limitations]))
    footer = [f"Limitations: {', '.join(limitations)}"] if limitations else []
    return header, footer


def _column_discovery_line(manifest: DatasetManifest, sheet: SheetProfile, col_idx: int) -> str:
    col = sheet.columns[col_idx]
    display_name = manifest.display_column_name(col, sheet)
    types = ", ".join(col.types) if col.types else "unknown"
    units = f", units: {', '.join(col.units)}" if col.units else ""
    return (
        f"- Column {col.source_column}: {display_name} (types: {types}{units}, "
        f"nulls: {col.null_count}, empty: {col.empty_string_count})"
    )


def _format_sheet_discovery_parts(
    manifest: DatasetManifest,
    sheet: SheetProfile,
    *,
    max_input_tokens: int,
) -> list[str]:
    """Render authorized schema metadata partitioned to fit max_input_tokens without dropping columns."""
    header, footer = _sheet_summary_lines(manifest, sheet)
    col_lines = [_column_discovery_line(manifest, sheet, idx) for idx in range(len(sheet.columns))]
    single = "\n".join([*header, *col_lines, *footer])
    if byte_count(single) <= max_input_tokens:
        return [single]
    if not col_lines:
        raise ValueError(f"Sheet summary exceeds max_input_tokens={max_input_tokens} for {sheet.sheet_id}")

    parts_cols: list[list[str]] = []
    current: list[str] = []
    # Reserve space for a multi-part marker line so adding Part i/N never overflows the budget.
    part_marker_reserve = ["Part 9999/9999"]
    for line in col_lines:
        candidate = "\n".join([*header, *part_marker_reserve, *current, line, *footer])
        if byte_count(candidate) <= max_input_tokens:
            current.append(line)
            continue
        if not current:
            raise ValueError(
                f"Single column metadata exceeds max_input_tokens={max_input_tokens} for {sheet.sheet_id}"
            )
        parts_cols.append(current)
        current = [line]
        single_col_check = "\n".join([*header, *part_marker_reserve, *current, *footer])
        if byte_count(single_col_check) > max_input_tokens:
            raise ValueError(
                f"Single column metadata exceeds max_input_tokens={max_input_tokens} for {sheet.sheet_id}"
            )
    if current:
        parts_cols.append(current)

    total = len(parts_cols)
    rendered = [
        "\n".join([*header, f"Part {idx}/{total}", *cols, *footer])
        for idx, cols in enumerate(parts_cols, 1)
    ]
    for text in rendered:
        if byte_count(text) > max_input_tokens:
            raise ValueError(f"Partitioned schema chunk exceeds max_input_tokens={max_input_tokens}")
    return rendered


def _format_sheet_discovery_text(manifest: DatasetManifest, sheet: SheetProfile) -> str:
    """Render authorized schema metadata only; never include raw data rows or unconfirmed labels."""
    header, footer = _sheet_summary_lines(manifest, sheet)
    col_lines = [_column_discovery_line(manifest, sheet, idx) for idx in range(len(sheet.columns))]
    return "\n".join([*header, *col_lines, *footer])


def build_dataset_embedding_inputs(
    registration: DatasetRegistration,
    *,
    max_input_tokens: int = DEFAULT_BUDGET,
) -> EmbeddingManifest:
    """Adapt registered OKF/sheet schema metadata into a schema 1.0 EmbeddingManifest."""
    EmbeddingPreparationConfig(max_input_tokens=max_input_tokens)
    manifest = registration.manifest
    doc_meta: EmbeddingDocument = {
        "document_id": registration.document_id,
        "source_version": manifest.source_version,
        "published_version": registration.published_generation,
        "filename": manifest.filename,
    }
    inputs: list[EmbeddingInput] = []
    eligible_count = 0
    excluded_count = 0
    total_utf8_bytes = 0

    for sheet in manifest.sheets:
        if sheet.coverage == "unavailable":
            excluded_count += 1
            inputs.append({
                "id": f"dataset:{sheet.sheet_id}:schema",
                "type": EvidenceType.DATASET_SCHEMA.value,
                "status": "excluded",
                "reason": "unavailable_sheet",
                "text": None,
                "content_sha256": None,
                "source": {
                    **doc_meta,
                    "title": manifest.filename,
                    "anchor_id": sheet.sheet_id,
                    "part": sheet.source_sheet,
                    "heading_ids": [],
                    "heading_path": [manifest.filename, sheet.name],
                    "page_refs": [sheet.source_sheet],
                    "block_ids": [sheet.sheet_id],
                    "source_lineage_ids": [sheet.sheet_id],
                    "spans": [],
                    "asset_refs": [],
                },
                "relationships": [],
                "token_budget": {
                    "utf8_bytes": 0,
                    "estimated_tokens": 0,
                    "provider_tokens": None,
                    "limit": max_input_tokens,
                },
            })
            continue

        parts = _format_sheet_discovery_parts(manifest, sheet, max_input_tokens=max_input_tokens)
        total_parts = len(parts)
        for part_idx, text in enumerate(parts, 1):
            input_id = (
                f"dataset:{sheet.sheet_id}:schema"
                if total_parts == 1
                else f"dataset:{sheet.sheet_id}:schema:p{part_idx}"
            )
            encoded = text.encode("utf-8")
            utf8_bytes = len(encoded)
            estimated_tokens = byte_count(text)
            content_sha256 = sha256(encoded).hexdigest()
            eligible_count += 1
            total_utf8_bytes += utf8_bytes
            inputs.append({
                "id": input_id,
                "type": EvidenceType.DATASET_SCHEMA.value,
                "status": "eligible",
                "reason": None,
                "text": text,
                "content_sha256": content_sha256,
                "source": {
                    **doc_meta,
                    "title": manifest.filename,
                    "anchor_id": sheet.sheet_id,
                    "part": part_idx if total_parts > 1 else sheet.source_sheet,
                    "heading_ids": [],
                    "heading_path": [manifest.filename, sheet.name],
                    "page_refs": [sheet.source_sheet],
                    "block_ids": [sheet.sheet_id],
                    "source_lineage_ids": [sheet.sheet_id],
                    "spans": [],
                    "asset_refs": [],
                },
                "relationships": [],
                "token_budget": {
                    "utf8_bytes": utf8_bytes,
                    "estimated_tokens": estimated_tokens,
                    "provider_tokens": None,
                    "limit": max_input_tokens,
                },
            })

    return {
        "schema_version": "1.0",
        "document": doc_meta,
        "document_status": registration.readiness,
        "canonical_artifact": {
            "artifact_id": registration.artifact_id,
            "descriptor_sha256": manifest.descriptor_sha256,
            "index_sha256": manifest.index_sha256,
        },
        "token_budget": {
            "max_input_tokens": max_input_tokens,
            "total_utf8_bytes": total_utf8_bytes,
        },
        "coverage": {
            "sheets": len(manifest.sheets),
            "eligible": eligible_count,
            "excluded": excluded_count,
        },
        "canonical_issues": [],
        "missing_pages": [],
        "inputs": inputs,
    }


def build_dataset_lexical_records(
    registration: DatasetRegistration,
    *,
    index_generation: str = "",
) -> list[LexicalIndexRecord]:
    """Adapt registered sheet schemas into BM25 LexicalIndexRecord entries without row values."""
    manifest = registration.manifest
    records: list[LexicalIndexRecord] = []
    for sheet in manifest.sheets:
        if sheet.coverage == "unavailable":
            continue
        text = _format_sheet_discovery_text(manifest, sheet)
        content_sha256 = sha256(text.encode("utf-8")).hexdigest()
        input_id = f"dataset:{sheet.sheet_id}:schema"
        heading_path = (manifest.filename, sheet.name)
        searchable_text = f"{manifest.filename}\n{sheet.name}\n\n{text}"
        records.append(LexicalIndexRecord(
            doc_key=f"{registration.workspace_id}:{registration.document_id}:{input_id}:{index_generation}",
            workspace_id=registration.workspace_id,
            document=registration.document_id,
            input_id=input_id,
            evidence_type=EvidenceType.DATASET_SCHEMA.value,
            admission_tier="auto_admitted",
            original_content_sha256=content_sha256,
            payload_sha256=content_sha256,
            sanitized=False,
            source_version=manifest.source_version,
            published_version=registration.published_generation,
            heading_path=heading_path,
            page_refs=(sheet.source_sheet,),
            text=text,
            searchable_text=searchable_text,
            index_generation=index_generation,
        ))
    return records


def index_registered_dataset_lexical(
    registration: DatasetRegistration,
    *,
    store: BM25LexicalIndexStore,
    registry: DatasetRegistry | None = None,
    config: LexicalIndexConfig | None = None,
) -> DocumentLexicalResult:
    """Publish authorized dataset schema records atomically to BM25LexicalIndexStore."""
    _ = config
    t0 = time.perf_counter()
    generation_id = uuid.uuid4().hex[:16]
    records = build_dataset_lexical_records(registration, index_generation=generation_id)
    excluded_unavailable = sum(1 for sheet in registration.manifest.sheets if sheet.coverage == "unavailable")

    if registry is not None:
        with registry.lock_active_dataset(
            registration.workspace_id,
            registration.dataset_id,
            artifact_id=registration.artifact_id,
            source_version=registration.source_version,
        ):
            with store.document_lock(registration.workspace_id, registration.document_id):
                store.stage_generation(
                    registration.workspace_id, registration.document_id, generation_id, records,
                )
                store.activate_generation(registration.workspace_id, registration.document_id, generation_id)
                deleted_stale = store.delete_stale_generations(
                    registration.workspace_id, registration.document_id, generation_id,
                )
                registry.set_discovery_readiness(
                    registration.workspace_id,
                    registration.dataset_id,
                    artifact_id=registration.artifact_id,
                    lexical_ready=bool(records),
                )
    else:
        with store.document_lock(registration.workspace_id, registration.document_id):
            store.stage_generation(registration.workspace_id, registration.document_id, generation_id, records)
            store.activate_generation(registration.workspace_id, registration.document_id, generation_id)
            deleted_stale = store.delete_stale_generations(
                registration.workspace_id, registration.document_id, generation_id,
            )
    digest_material = "|".join(f"{r.input_id}:{r.payload_sha256}" for r in records)
    index_sha256 = sha256(digest_material.encode("utf-8")).hexdigest() if records else None
    build_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    status = "UNAVAILABLE" if not records else ("PARTIAL" if registration.readiness == "PARTIAL" else "INDEXED")
    return DocumentLexicalResult(
        document=registration.document_id,
        workspace_id=registration.workspace_id,
        status=status,
        indexed_count=len(records),
        excluded_rejected_count=0,
        excluded_unresolved_count=0,
        excluded_structural_count=excluded_unavailable,
        deleted_stale_count=deleted_stale,
        source_version=registration.source_version,
        published_version=registration.published_generation,
        index_sha256=index_sha256,
        build_ms=build_ms,
        index_generation=generation_id,
    )


__all__ = [
    "build_dataset_embedding_inputs",
    "build_dataset_lexical_records",
    "index_registered_dataset_lexical",
]
