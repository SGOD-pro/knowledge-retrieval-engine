# Deterministic embedding input qualification

**Actual embedding generation: BLOCKED.** The offline builder ran with zero model calls. Only four PDFs had canonical schema 2.0 fixtures. The Titan tokenizer and provider admission limits have no live verification in this slice.

Starting branch was `rebuild`. Local and remote HEAD were `480153c1f9ed0a1c0cce56edabfa080708d79d06`. The working tree already had 31 status entries covering PDF repair and chunking edits, tracked output deletions, and three untracked output directories. The commit excludes that existing work.

## Reproduce

From `backend`:

```sh
PYTHONPATH=src uv run python scripts/qualify_embedding_inputs.py --output /tmp/embedding-inputs-metrics.json
PYTHONPATH=src uv run python -m phase2.embedding_inputs /path/to/chunked.json --max-input-tokens 4096
uv run pytest -q -rs
```

The qualification runner checks every PDF path under `data`, uses the three versioned artifact sets at the starting commit and the frozen structural holdout, and exercises all five CSV fixtures and the XLSX workbook through the local adapters. Additional canonical artifacts can be provided with `--artifact-root`. Nine PDF paths lack usable canonical fixtures. No extraction calls were paid for. The holdout has no upstream digest marker, so its input hash records the chunk artifact only.

[Per-document and per-type metrics](2026-12-08-embedding-inputs-metrics.json) include input counts, byte budgets, exclusions, duplicate narrative bytes, manifest hashes, processing time, and peak Python allocations measured with tracemalloc. Time and allocations cover the builder invocation, including input reading for PDFs. The dataset metrics start with the canonical artifact already in memory. Manifests omit timestamps and the runner compares exact bytes across two builds. Existing Phase 2 overlap is the only source of repeated narrative spans. Repeated title, heading, and table schema context is outside the narrative duplication metric.

## Budget and boundaries

Titan Text Embeddings V2 publishes an 8,192 token limit and a 50,000 character limit. The default local budget is 4,096 UTF-8 bytes across the entire enriched input. Bytes bound token counts for byte-covering tokenizers. Titan's tokenizer behavior was not verified, so actual provider tokens and tokenizer estimates remain unset. The output uses AWS's model ID as a configuration label. [AWS model limits](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html)

Narrative parts preserve canonical character offsets. Oversized typed inputs split at row, column, or code line boundaries. Formulas and individual oversized units are atomic and carry an explicit exclusion if they cannot fit. Original grids and formulas remain in the canonical artifact. Active relationships refer to validated local blocks or chunks. Historical source lineage IDs may refer to retired source fragments. Local numeric labels resolve only when a single eligible target is named. Adjacent narrative chunk links carry proximity strength.

The next qualification requires canonical artifacts for the missing PDFs and explicit authorization to verify Titan token counts against a representative batch.

## Regression results

The clean commit candidate passed 165 backend tests. One live AWS test was skipped. The working tree with the pre-existing PDF repair changes passed 177 tests with the same skip. Frontend lint returned warnings only. Vitest found no frontend test files, and the frontend build failed on the existing store type errors in `useChatStore.ts:286` and `useWorkspaceStore.ts:62`.
