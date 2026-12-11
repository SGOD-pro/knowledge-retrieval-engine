"""Render a deterministic OKF v0.3 concept backed by the typed manifest."""

import json
import re

from .contracts import DatasetManifest, RowRecord

INDEX = '---\nokf_version: "0.3"\n---\n\n# Dataset\n\n- [Dataset descriptor](dataset.md)\n'
_PUNCTUATION = re.compile(r"([!-/:-@\[-`{-~])")
_YAML_CONTROLS = re.compile(r"[\u007f-\u009f\u2028\u2029\ufffe\uffff]")

_LIMITATIONS = {
    "csv_null_convention": "CSV has no universal null marker. Empty fields are text and absent fields are null.",
    "latin1_fallback": "Source is not valid UTF-8. It was decoded as ISO-8859-1.",
    "header_uncertain": "No header row was established. Position-based column names preserve every row.",
    "formula_cache_not_verified": "Formula caches are source values with unverified freshness. No formulas were evaluated.",
    "formula_metadata_unavailable": "The XLS reader exposes stored cell values without formula expressions or reliable cache provenance.",
    "xls_binary_precision": "XLS numbers reflect the stored BIFF binary numeric values.",
    "formula_expression_unavailable": "Some source formula forms could not be expanded. Their availability is recorded per cell.",
    "sheet_not_tabular": "This sheet has no supported cell grid.",
}


def _quoted(value: str) -> str:
    return _YAML_CONTROLS.sub(lambda match: f"\\u{ord(match[0]):04x}", json.dumps(value, ensure_ascii=False))


def _text(value: str) -> str:
    return _PUNCTUATION.sub(r"\\\1", " ".join(value.split()))


def render_descriptor(manifest: DatasetManifest, samples: dict[str, list[RowRecord]]) -> str:
    lines = [
        "---",
        "type: \"Dataset\"",
        f"title: {_quoted(manifest.filename)}",
        f"resource: \"urn:kre:dataset:{manifest.artifact_id}\"",
        'x-kre-manifest: "dataset.json"',
        "---",
        "",
        "# Dataset",
        "",
        f"- Dataset ID `{manifest.dataset_id}`",
        f"- Source version {_text(manifest.source_version)}",
        f"- Source SHA-256 `{manifest.source_sha256}`",
        f"- Format `{manifest.format}`",
        f"- Sheet coverage `{manifest.coverage}`",
        "- [Typed manifest](dataset.json)",
        "",
        "# Schema",
    ]
    for sheet in manifest.sheets:
        lines.extend((
            "",
            f"## {_text(sheet.name)}",
            "",
            f"- Sheet ID `{sheet.sheet_id}`",
            f"- Sheet position {sheet.source_sheet} ({_text(sheet.visibility)})",
            f"- Row count {sheet.row_count}",
            f"- Column count {len(sheet.columns)}",
            f"- Header status `{sheet.header_detection}`",
            f"- Coverage `{sheet.coverage}`",
            f"- Formula metadata `{sheet.formula_availability}`",
            f"- [Typed records]({sheet.records_path})",
        ))
        if sheet.formula_cells is not None:
            lines.append(f"- Formula cells {sheet.formula_cells}, unverified caches {sheet.formula_cache_unverified}, "
                         f"missing caches {sheet.formula_cache_missing}, "
                         f"unavailable expressions {sheet.formula_expression_unavailable}")
        if sheet.columns:
            lines.extend(("", "| Column | Name | Observed types | Units | Nulls | Empty strings |",
                          "| --- | --- | --- | --- | ---: | ---: |"))
            for col in sheet.columns:
                lines.append(f"| {col.source_column} | {_text(manifest.display_column_name(col, sheet))} | "
                             f"{', '.join(col.types)} | "
                             f"{', '.join(_text(unit) for unit in col.units)} | {col.null_count} | "
                             f"{col.empty_string_count} |")
        if sheet.header_detection == "confirmed" and not manifest.schema_authorized:
            lines.append("\nConfirmed schema labels are withheld in this descriptor.")
        for limitation in sheet.limitations:
            lines.append(f"\n- {_LIMITATIONS[limitation]}")
        if sheet.sheet_id in samples:
            lines.extend(("", "### Authorized sample rows", ""))
            for row in samples[sheet.sheet_id]:
                sample = {"source_row": row.source_row, "values": [c.value for c in row.cells]}
                lines.append("    " + json.dumps(sample, ensure_ascii=True, separators=(",", ":")))
    if manifest.limitations:
        lines.extend(("", "# Limitations", ""))
        lines.extend(f"- {_LIMITATIONS[issue]}" for issue in manifest.limitations)
    return "\n".join(lines) + "\n"
