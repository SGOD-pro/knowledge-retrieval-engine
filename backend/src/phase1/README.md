# Phase 1 packages

Use `phase1.extraction.service.DocumentExtractor` for dispatch across formats and
`phase1.repair.service.PDFRepair` for PDF repair orchestration.

| Package | Owns |
|---|---|
| `ingestion` | Upload and file validation |
| `extraction` | ODL transport and format decoders |
| `repair.deterministic` | Pure repair proposals and conflict resolution |
| `repair.structure` | Positioned source evidence, layout, figures, formulas, and tables |
| `repair.vision` | Crop budgets, rendering, structural requests, and figure descriptions |
| `repair.dispatch` | Provider attempt accounting and repair deadlines |
| `publication` | Canonical blocks, alignment, edit application, publication identity, and replay |
| `audit` | Page inventory, telemetry, and pricing |

The old import paths are compatibility entry points. Where a module moved, the
old name resolves to the same module object so existing imports and mocks
continue to work. The repair CLI still runs with `python -m phase1.pdf_repair`.
