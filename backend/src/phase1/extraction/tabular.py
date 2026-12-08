"""Local CSV and Excel decoding."""
import csv
import io
from typing import Any


def _decode_text(raw: bytes, *, allow_latin1: bool = False) -> tuple[str, str]:
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig"), "utf-8-sig"
    try:
        return raw.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        if allow_latin1:
            return raw.decode("latin-1"), "latin-1"
        raise


def _extract_csv(raw: bytes) -> tuple[str, dict[str, Any], tuple[dict[str, Any], ...]]:
    text, encoding = _decode_text(raw, allow_latin1=True)
    rows = list(csv.reader(io.StringIO(text, newline="")))
    headers = rows[0] if rows else []
    data_rows = rows[1:] if len(rows) > 1 else []
    rendered = "\n".join(", ".join(row) for row in rows)
    structure = {
        "format": "csv",
        "encoding": encoding,
        "headers": headers,
        "row_count": len(data_rows),
        "rows": [{"row_number": idx + 2, "cells": row} for idx, row in enumerate(data_rows)],
    }
    blocks = (
        {
            "id": "csv-table-1",
            "type": "table",
            "headers": headers,
            "row_count": len(data_rows),
        },
    )
    return rendered, structure, blocks


def _sheet_rows(rows: list[tuple[int, list[Any]]]) -> tuple[list[str], list[dict[str, Any]], str]:
    if not rows:
        return [], [], "empty"
    first = rows[0][1]
    labels = [value.strip() for value in first if isinstance(value, str) and value.strip()]
    if len(rows) > 1 and len(labels) == len(first) and len({label.casefold() for label in labels}) == len(labels):
        headers, data, provenance = first, rows[1:], "first_text_row"
    else:
        headers = [f"Column {index + 1}" for index in range(max(len(cells) for _, cells in rows))]
        data, provenance = rows, "synthetic"
    return headers, [{"row_number": number, "cells": cells} for number, cells in data], provenance


def _extract_xlsx(raw: bytes) -> tuple[str, dict[str, Any], tuple[dict[str, Any], ...]]:
    import openpyxl

    wb = openpyxl.load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    sheets: list[dict[str, Any]] = []
    blocks: list[dict[str, Any]] = []
    lines: list[str] = []
    try:
        for idx, sheet in enumerate(wb.worksheets, start=1):
            rows: list[tuple[int, list[Any]]] = []
            for number, row in enumerate(sheet.iter_rows(values_only=True), 1):
                if any(cell is not None for cell in row):
                    cleaned = ["" if cell is None else cell for cell in row]
                    rows.append((number, cleaned))
                    lines.append(", ".join(str(c) for c in cleaned))
            headers, data_rows, header_source = _sheet_rows(rows)
            sheets.append({
                "name": sheet.title,
                "sheet_index": idx,
                "headers": headers,
                "header_source": header_source,
                "row_count": len(data_rows),
                "rows": data_rows,
            })
            blocks.append({
                "id": f"sheet-{idx}",
                "type": "table",
                "sheet_name": sheet.title,
                "headers": headers,
                "header_source": header_source,
                "row_count": len(data_rows),
            })
    finally:
        wb.close()
    return "\n".join(lines), {"format": "xlsx", "sheets": sheets}, tuple(blocks)


def _extract_xls(raw: bytes) -> tuple[str, dict[str, Any], tuple[dict[str, Any], ...]]:
    import xlrd

    wb = xlrd.open_workbook(file_contents=raw)
    sheets: list[dict[str, Any]] = []
    blocks: list[dict[str, Any]] = []
    lines: list[str] = []
    for idx, sheet in enumerate(wb.sheets(), start=1):
        rows: list[tuple[int, list[Any]]] = []
        for r in range(sheet.nrows):
            vals = [sheet.cell_value(r, c) for c in range(sheet.ncols)]
            if any(v != "" for v in vals):
                rows.append((r + 1, vals))
                lines.append(", ".join(str(v) for v in vals))
        headers, data_rows, header_source = _sheet_rows(rows)
        sheets.append({
            "name": sheet.name,
            "sheet_index": idx,
            "headers": headers,
            "header_source": header_source,
            "row_count": len(data_rows),
            "rows": data_rows,
        })
        blocks.append({
            "id": f"sheet-{idx}",
            "type": "table",
            "sheet_name": sheet.name,
            "headers": headers,
            "header_source": header_source,
            "row_count": len(data_rows),
        })
    return "\n".join(lines), {"format": "xls", "sheets": sheets}, tuple(blocks)
