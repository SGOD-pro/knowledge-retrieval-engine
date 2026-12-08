# Phase package refactor verification

Starting HEAD was `52b280f0b754fdd828d9a29ec2a5526f82b525f2` on `rebuild`. The original checkout contained PDF repair, chunking and test edits, tracked artifact deletions, and three sets of untracked Markdown and telemetry. The refactor used a clean isolated worktree based on that HEAD. The original working tree was preserved.

## Before and after mapping

Paths below are relative to `backend/src`. Old module paths remain compatibility imports.

| Before | After |
|---|---|
| `phase1/upload.py` | `phase1/ingestion/upload.py` |
| `phase1/validation.py` | `phase1/ingestion/validation.py` |
| `phase1/extractor.py` | `phase1/extraction/service.py` |
| `phase1/pdf_extractor.py` | `phase1/extraction/odl.py` |
| `phase1/deterministic_repair.py` | `phase1/repair/deterministic/service.py` |
| `phase1/deterministic_rules.py` | `phase1/repair/deterministic/rules.py` |
| `phase1/pdf_renderer.py` | `phase1/repair/vision/rendering.py` |
| `phase1/image_eligibility.py` | `phase1/repair/vision/eligibility.py` |
| `phase1/figure_fragments.py` | `phase1/repair/structure/fragments.py` |
| `phase1/source_figures.py` | `phase1/repair/structure/figures.py` |
| `phase1/source_layout.py` | `phase1/repair/structure/layout.py` |
| `phase1/source_repairs.py` | `phase1/repair/structure/prose.py` |
| `phase1/positioned_tables.py` | `phase1/repair/structure/positioned_tables.py` |
| `phase1/positional_formula.py` | `phase1/repair/structure/formulas.py` |
| `phase1/table_alignment.py` | `phase1/repair/structure/table_alignment.py` |
| `phase1/repair_models.py` | `phase1/repair/contracts.py` |
| `phase1/repair_parser.py` | `phase1/repair/provider_responses.py` |
| `phase1/repair_verifier.py` | `phase1/repair/verification.py` |
| `phase1/pdf_repair.py` | `phase1/repair/service.py` |
| `phase1/page_audit.py` | `phase1/audit/pages.py` |
| `phase1/telemetry.py` | `phase1/audit/telemetry.py` |
| `phase1/pricing.py` | `phase1/audit/pricing.py` |
| `phase1/coverage.py` | `phase1/publication/coverage.py` |
| `phase1/replay.py` | `phase1/publication/replay.py` |
| `phase1/publication_tables.py` | `phase1/publication/tables.py` |
| `phase2/doc_chunking.py` | `phase2/chunking/service.py` |
| `phase2/narrative.py` | `phase2/chunking/narrative.py` |
| `phase2/embedding_inputs.py` | `phase2/embedding/preparation/builder.py` |
| `phase2/embedding_validation.py` | `phase2/embedding/preparation/validation.py` |
| `phase2/embedding_serializers.py` | `phase2/embedding/preparation/serializers/evidence.py` |
| `phase1/publication.py` | `phase1/publication/{alignment,identity,projection}.py` |
| Repair provider and image methods in `pdf_repair.py` | `repair/dispatch.py` and `repair/vision/{crops,description,structure_requests}.py` |
| Repair document edits and block projection in `pdf_repair.py` | `publication/{edits,repaired}.py` |
| Format parsers in `extractor.py` | `extraction/{office,tabular}.py` |
| Budget partitioning in `embedding_inputs.py` | `embedding/preparation/budget.py` |

## Remaining work

- The PDF repair service still owns the interleaved planning, reconciliation, and job state transitions. It exceeds 300 lines. The existing figure, prose, layout, and upload modules also exceed the target.
- Pydantic validates loaded canonical artifacts and the emitted CLI manifest. Internal legacy repair records and some builder fields remain dictionary shaped. Evidence and relationship enums are defined, but migration to those types throughout the legacy workflow is incomplete.
- The earlier semantic qualification remains blocked. Incorrect titles, figure bindings, and other source issues are outside this refactor. Nine PDFs still lack canonical artifacts.
- Model generation, indexing, storage, and Knowledge Map work remain outside this change.
## Artifact parity

Five frozen replay files matched byte for byte, including published Markdown, canonical blocks and chunks, the request trace, and deterministic metrics. Hashes below matched before and after. Wall time and process memory telemetry vary by run.

| Fixture | SHA-256 |
|---|---|
| published.md | `23ba2973e2e29757d53ca6454f3e06242630c33c8db7056d6ff760e5c527a7ed` |
| blocks.json | `16fa3b5af7d401ef7469a32f356337c48a94c8de6c81787c139cab7cd06ac648` |
| chunked.json | `6d5b369ea64aa3bc63a3e25399a33a5b8ce284a0f36206ec42970a5c738f8a59` |
| requests.json | `79ee64f04b08f0da963c33b91b0b91a89786375086b13345919d21bcca010f95` |
| metrics.json | `619ac930fb8bd580079b5be1607161d6c4ccaa6a9ad899de953809d85d6c807f` |

All ten embedding output manifests matched by SHA-256.

| Artifact | SHA-256 |
|---|---|
| 1706.03762v7.pdf | `d13875a76cb85327e21f98e5e2e0ac61677d0c42c729a0c9d9b7e5f9fad2e590` |
| 2304.10557v6.pdf | `9af6641f897f9dd958c4dadfaf6d3370cc0a39390fa15838f0c9e004acba8ad9` |
| 2212.14776v3.pdf | `6e4f1f76f67a401126e265b79fb12f447f602f5f9b533a34834eab1952fd05d4` |
| 2412.20875v1.pdf | `83a32b82908b442b8ed2a56411da232be796597965e015d073539becaefbacb2` |
| MO_Post_2024_25.csv | `67589d49b6d4d0736d6c631c67262bfdac07322a9ff67c760b2be519d106b5b8` |
| Tirthdarshandata_0.csv | `95f49fab245536214357bcf475f7881d70a900c8a8465f6ce15456473c56d9e9` |
| machine-readable-business-employment-data-mar-2026-quarter.csv | `726986bf83459e42a0f70dfb5059a50130a04403556b8878ed9856cade1e72f1` |
| rs_status_bill_passed_assent-1952-2016.csv | `c333a05d9d13a6b78db3ac32c85f97e0f760a0aef2e6db4f5e1d9ecafdda2c87` |
| sample.xlsx | `8d486140562d6c944d245372c30b29bb564a7bef2ced669bbca3e9f2da6cf2d9` |
| survay.csv | `1a93e0a1da96bea1d2419347a5a5d41eaa7f0b66217e7cd398a67237c372bcdf` |

Reproduce from the backend directory on the baseline and the refactored revision.

```sh
PYTHONPATH=src uv run python scripts/replay_structural_holdout.py /tmp/phase-replay
PYTHONPATH=src uv run python scripts/qualify_embedding_inputs.py --output /tmp/phase-embedding-metrics.json
uv run pytest -q -rs
```

Compare the five replay files above and the per-document `manifest_sha256` values.
The replay uses a local provider stub. No paid extraction or model calls were made.

## Regression and tooling

| Check | Result |
|---|---|
| Clean baseline full backend suite | 165 passed, one live AWS test skipped |
| Refactored full backend suite | 165 passed, one live AWS test skipped |
| Original dirty checkout baseline | 177 passed, one live AWS test skipped |
| Ruff import and undefined-name checks on changed Phase 1/2 packages and entry points | Passed |
| Ruff default rules on Phase 1/2 | 57 baseline diagnostics, 34 after the refactor. Existing style rules and the legacy hyphenated CLI remain. |
| Targeted Pyright | Zero diagnostics for Phase 2 contracts and builder, canonical edit application, and crop orchestration |
| Old imports and CLI entry points | Smoke checks passed |
