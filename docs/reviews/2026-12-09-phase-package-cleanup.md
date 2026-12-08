# Phase 1 and Phase 2 package cleanup verification

The clean baseline was `777563ade8c64c7757de5f90d714cec0b4c0f41b` on `rebuild`. The comparison used frozen inputs and the existing offline runtime. It made zero live provider requests.

## Package boundaries

The PDF repair service went from 1,416 to 145 lines. Source inspection, region and line detection, deterministic reconciliation, work selection, model dispatch, patch verification, figure application, and publication reporting have separate owners. Every Phase 1 and Phase 2 Python source file is at most 300 lines. Repair jobs, proposals and source figure targets have frozen dataclasses. Publication outcomes and embedding provenance have typed records. The original provider response and canonical JSON validation policies stay at their respective boundaries.

The caller audit covered Python imports, monkeypatch targets, runnable scripts, deployment configuration, and current and historical documentation. It found no deployment consumer that relied on the removed aliases. Repository callers use the owning packages. Historical source references are pinned to the revisions they describe.

| Retained command | Reason |
|---|---|
| `python -m phase1.pdf_repair` | Documented repair command for existing runbooks. It delegates to `phase1.repair.cli`. |
| `python src/phase2/doc-chunking.py` | Documented direct batch script. It invokes `phase2.chunking.service`. |
| `python -m phase2.embedding_inputs` | Documented command in the embedding qualification report. It delegates to `phase2.embedding.preparation.cli`. |

The `phase1.pdf_repair` logging category is retained for existing log filters.

## Frozen artifact comparison

Run from `backend` at each revision with separate output locations. The fixed hash seed keeps the existing set-derived order of repair outcomes comparable across processes.

```sh
PHASE1_LIVE_TEST=0 AWS_EC2_METADATA_DISABLED=true uv run pytest -q -rs
PYTHONHASHSEED=0 PYTHONPATH=src uv run python scripts/replay_structural_holdout.py /tmp/phase-cleanup-replay
PYTHONPATH=src uv run python scripts/qualify_embedding_inputs.py --output /tmp/phase-cleanup-embedding.json
```

All seven files below match byte for byte. Wall-clock and process-memory telemetry vary between runs. All ten embedding manifest hashes match the fresh baseline. The frozen PDF passed all 15 source checks, with 22 pages accounted for and zero contaminated narrative chunks. Its existing visual limitations still yield a partial publication.

| Replay file | Matching SHA-256 |
|---|---|
| `published.md` | `23ba2973e2e29757d53ca6454f3e06242630c33c8db7056d6ff760e5c527a7ed` |
| `raw.md` | `3be4332f9f822ada02e9b642477c9e9dc16837114bd8e0049b8089ad34510e6a` |
| `blocks.json` | `dcd315a9747b573091e4f195cd87b7343069f994b599d60e152413b5d55668d9` |
| `chunked.json` | `6d5b369ea64aa3bc63a3e25399a33a5b8ce284a0f36206ec42970a5c738f8a59` |
| `requests.json` | `79ee64f04b08f0da963c33b91b0b91a89786375086b13345919d21bcca010f95` |
| `metrics.json` | `619ac930fb8bd580079b5be1607161d6c4ccaa6a9ad899de953809d85d6c807f` |
| `outcomes.json` | `7b2fe5d4df27ee7923af656a53547e083605542c0429235e54371769c451982e` |

## Regression and tooling

| Check | Result |
|---|---|
| Backend pytest | 177 passed on the baseline and cleanup. One integration test requires live AWS S3 and ODL and was skipped on both. |
| Imports and compatibility | All 76 Phase 1 and 2 modules imported. All 28 removed aliases were absent. |
| CLI smoke | All retained commands and their current owners responded to help. The pipeline replay and direct batch chunking ran locally, and both embedding commands wrote identical validated manifests. |
| Ruff | Phase 1 and 2 import and name rules passed. The full configured rules still report the 34 baseline diagnostics. |
| Pyright | Phase 1 and 2 diagnostics dropped from 58 to 24. All remaining diagnostics also occur at the baseline. |
| Frontend | Lint returned warnings only. Vitest found no test files. The production build still reports the existing errors in `useChatStore.ts` and `useWorkspaceStore.ts`. No frontend files changed. |

The source fidelity and live embedding admission gaps remain documented in the [semantic qualification report](../../backend/output/embedding_qualification_report.md).
