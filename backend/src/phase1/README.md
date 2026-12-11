# Phase 1 packages

Use `phase1.extraction.service.DocumentExtractor` for dispatch across formats and
`phase1.repair.service.PDFRepair` for PDF repair orchestration.

| Package | Owns |
|---|---|
| `ingestion` | Upload and file validation |
| `extraction` | ODL transport and format decoders |
| `repair.source`, `repair.plan`, `repair.reconcile` | Source inspection, repair targets, and deterministic reconciliation |
| `repair.deterministic` | Pure repair proposals and conflict resolution |
| `repair.structure` | Positioned source evidence, layout, figures, formulas, and tables |
| `repair.vision` | Crop budgets, rendering, bounded requests, patch verification, and figure descriptions |
| `repair.dispatch` | Provider attempt accounting and repair deadlines |
| `repair.report` | Verified publication and repair outcomes |
| `publication` | Canonical blocks, alignment, edit application, publication identity, and replay |
| `audit` | Page inventory, telemetry, and pricing |

For code and tests, import from the package that owns the behavior. From
`backend`, start the repair command with `PYTHONPATH=src uv run python -m phase1.repair.cli --help`.
The documented `python -m phase1.pdf_repair` command remains as a delegate for
older runbooks and saved invocations.

## Deterministic structured datasets

Use `phase1.datasets.extract_dataset` for local CSV, XLSX, XLSM and XLS sources.
The Phase 1 CLI writes the artifact under `<output-dir>/datasets`. S3 upload
completion publishes the artifact privately under the workspace and document
and returns `dataset_manifest_key` in the version metadata. For S3 extraction,
`DocumentExtractor` accepts `dataset_output_root` to retain a local artifact.

The artifact contains `index.md`, `dataset.md`, `dataset.json` and one
`sheet-N.jsonl` file per sheet. Use `load_dataset` with the authorized
workspace, document and source version to check integrity and stream records.
Column and sheet IDs retain physical positions, and each row ID preserves its
source coordinate. Inferred headers remain in the typed stream. CSV empty
strings stay distinct from absent fields. Spreadsheet expressions and unverified
cached values carry separate provenance when the format exposes them.

The upload path uses no samples. A trusted local caller can authorize up to five
sample rows and display inferred source labels with `include_samples=True`.
Otherwise the Markdown uses positional names and the typed manifest retains
the source labels. Malformed inputs and resource limit
violations fail before manifest publication. Empty sheets remain in the inventory.
See the [dataset contract](../../REFACTOR.md#42-csv-and-excel-dataset-artifacts)
for limitations and the boundary to later phases.
