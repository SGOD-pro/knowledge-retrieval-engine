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
