"""Accumulate source-backed sheet statistics as typed records stream to disk."""

import json
from collections import Counter
from hashlib import sha256
from itertools import chain, islice
from pathlib import Path
from typing import Iterator

from .contracts import Cell, ColumnProfile, HeaderDetection, HeaderPolicy, RowRecord, SheetProfile, WorkbookFormat

MAX_PROFILE_COLUMNS = 32_768
MAX_RECORD_ARTIFACT_BYTES = 256 * 1024 * 1024
MAX_DESCRIPTOR_SAMPLE_ROWS = 5
_MAX_EXPANDED_ROW_CHARS = 4 * 1024 * 1024
_SAMPLE_ROW_BYTES = 2_048


def schema_digest(columns: tuple[ColumnProfile, ...] | list[ColumnProfile]) -> str:
    fields = [(c.column_id, c.source_column, c.name, c.types, c.units) for c in columns]
    return sha256(json.dumps(fields, ensure_ascii=True, separators=(",", ":")).encode()).hexdigest()


type SourceRows = Iterator[tuple[int, list[Cell]]]


def _detect_header(rows: SourceRows) -> tuple[bool, SourceRows]:
    probe = list(islice(rows, 3))
    if len(probe) >= 2:
        _, labels = probe[0]
        # A label row needs both a text-only shape and an independent type contrast.
        if (any(c.type == "string" and str(c.value).strip() for c in labels)
                and all(c.formula is None and c.cache_status is None and c.type in {"string", "null"} for c in labels)
                and any(len(labels) == len(following) and any(
                    c.type not in {"string", "null", "error"} and not c.cache_status for c in following
                ) for _, following in probe[1:])):
            return True, chain(probe, rows)
    return False, chain(probe, rows)


def _select_header(
    rows: SourceRows,
    header_policy: HeaderPolicy,
) -> tuple[int | None, list[Cell], bool, SourceRows]:
    if header_policy == "first_row":
        first = next(rows, None)
        if first is None:
            return None, [], False, iter(())
        number, labels = first
        return number, labels, False, chain([first], rows)
    if header_policy == "none":
        return None, [], False, rows
    inferred, replayed = _detect_header(rows)
    return None, [], inferred, replayed


def profile_sheet(
    directory: Path,
    dataset_id: str,
    source_sheet: int,
    name: str,
    visibility: str,
    rows: SourceRows,
    unavailable: str | None,
    source_format: WorkbookFormat,
    sample_budget: int,
    column_budget: int,
    record_byte_budget: int,
    header_policy: HeaderPolicy = "auto",
) -> tuple[SheetProfile, list[RowRecord], int]:
    sheet_id = f"{dataset_id}:s{source_sheet}"
    records_path = f"sheet-{source_sheet}.jsonl"
    header, labels, inferred_candidate, rows = _select_header(rows, header_policy)
    types: dict[int, set] = {}
    units: dict[int, set[str]] = {}
    populated: Counter[int] = Counter()
    empty: Counter[int] = Counter()
    formula_counts: Counter[str] = Counter()
    samples: list[RowRecord] = []
    record_count = row_count = width = last_row = byte_count = 0
    digest = sha256()

    with (directory / records_path).open("wb") as stream:
        for number, cells in rows:
            if number <= last_row:
                raise ValueError("Dataset source rows must be unique and ordered")
            last_row = number
            width = max(width, len(cells))
            if width > column_budget:
                raise ValueError("Dataset schema exceeds the total column limit")
            expanded_chars = sum(
                sum(len(text) for text in (cell.value, cell.raw, cell.formula, cell.unit, cell.formula_kind,
                                          cell.formula_ref, cell.formula_anchor) if isinstance(text, str))
                + sum(len(key) + len(value) for key, value in cell.formula_attributes)
                for cell in cells
            )
            if expanded_chars > _MAX_EXPANDED_ROW_CHARS:
                raise ValueError("Expanded dataset row exceeds the character limit")
            record = RowRecord(row_id=f"{sheet_id}:r{number}", source_row=number,
                               kind="header" if number == header else "record", cells=tuple(cells))
            encoded = record.model_dump_json(exclude_defaults=True).encode("utf-8") + b"\n"
            byte_count += len(encoded)
            if byte_count > record_byte_budget:
                raise ValueError("Dataset exceeds the typed record storage limit")
            stream.write(encoded)
            digest.update(encoded)
            record_count += 1
            for column, cell in enumerate(cells, 1):
                if cell.formula is not None or cell.cache_status is not None:
                    formula_counts["total"] += 1
                    formula_counts[cell.cache_status or "unavailable"] += 1
                if record.kind == "header" or cell.value is None:
                    continue
                populated[column] += 1
                types.setdefault(column, set()).add(cell.type)
                if cell.unit:
                    units.setdefault(column, set()).add(cell.unit)
                if cell.value == "":
                    empty[column] += 1
            if record.kind == "record":
                row_count += 1
                if (len(samples) < sample_budget and len(encoded) <= _SAMPLE_ROW_BYTES
                        and all(cell.cache_status is None for cell in cells)):
                    samples.append(record)

    columns = []
    for number in range(1, width + 1):
        candidate = labels[number - 1].value if number <= len(labels) else None
        name_in_source = candidate if isinstance(candidate, str) and candidate.strip() else f"Column {number}"
        null_count = row_count - populated[number]
        observed = set(types.get(number, ()))
        if null_count:
            observed.add("null")
        columns.append(ColumnProfile(
            column_id=f"{sheet_id}:c{number}", source_column=number, name=name_in_source,
            types=tuple(sorted(observed)), units=tuple(sorted(units.get(number, ()))),
            null_count=null_count, empty_string_count=empty[number],
        ))

    if unavailable:
        header_detection: HeaderDetection = "unavailable"
    elif record_count == 0:
        header_detection = "empty"
    elif header_policy == "first_row":
        header_detection = "confirmed"
    elif header_policy == "none":
        header_detection = "none"
    elif inferred_candidate:
        header_detection = "inferred"
    else:
        header_detection = "unresolved"

    limitations = []
    if unavailable:
        limitations.append("sheet_not_tabular")
    if header_detection in {"inferred", "unresolved"}:
        limitations.append("header_uncertain")
    if source_format == "xls":
        limitations.extend(("formula_metadata_unavailable", "xls_binary_precision"))
    if formula_counts["total"]:
        limitations.append("formula_cache_not_verified")
    if formula_counts["unavailable"]:
        limitations.append("formula_expression_unavailable")
    reports_formulas = source_format in {"xlsx", "xlsm"} and not unavailable
    coverage = "unavailable" if unavailable else ("partial" if header_detection in {"inferred", "unresolved"} else "complete")
    return SheetProfile(
        sheet_id=sheet_id, source_sheet=source_sheet, name=name, visibility=visibility,
        header_row=header, header_policy=header_policy, header_detection=header_detection,
        row_count=row_count, record_count=record_count, columns=tuple(columns),
        coverage=coverage, limitations=tuple(limitations),
        formula_availability="source_metadata" if reports_formulas else (
            "not_applicable" if source_format == "csv" else "unavailable"
        ),
        formula_cells=formula_counts["total"] if reports_formulas else None,
        formula_cache_unverified=formula_counts["unverified"] if reports_formulas else None,
        formula_cache_missing=formula_counts["missing"] if reports_formulas else None,
        formula_expression_unavailable=formula_counts["unavailable"] if reports_formulas else None,
        records_path=records_path, records_sha256=digest.hexdigest(), schema_sha256=schema_digest(columns),
    ), samples, byte_count
