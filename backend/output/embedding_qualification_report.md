# Semantic evidence qualification

**Manual chunk quality review is pending. Embedding generation remains blocked.**
The comparison starts at `7518614` on `rebuild`. This run recovered all nine missing PDFs as partial
positioned text publications and also qualified the local legacy XLS workbook. It produced input manifests,
with zero live model calls, zero provider token consumption, and no embeddings generated. LAYA was not invoked.

## Source findings

- **Heatmap contamination.** On page 3 of `2212.14776v3`, the three repeated axis tick runs
  (1168–1176, 1179–1187 and 1190–1198) and plot tables 1166, 1177 and 1188 are excluded.
  Their physical panel and asset locators are retained under Figure 1, `figure-blk-66`.
- **Figure references and captions.** The three incorrect main-text/appendix links are gone.
  The page 7 main Figure 2 and page 19 appendix Figure 3 now have physically bound captions.
  When the corresponding visual interpretation is unverified, the reference is withheld from
  the manifest. Alphabetically numbered references can identify a unique appendix target explicitly.
  All seven figures in `2304.10557v6` now bind to their positioned captions, including the
  side captions 142 and 162. Figure 3's source caption describes the dot product.
- **Visual descriptions.** The wrong Transformer panel descriptions remain available as historical
  annotations and are excluded from evidence. The two panels now share Figure 2 and its printed
  left/right labels. The unsupported Figure 3 description in `2304.10557v6` is also withheld.
  The holdout retains only the three independently transcribed descriptions with matching source
  version, PDF digest, crop digest and bounds. [Frozen source checks](2412.20875v1/source_verification.json)
- **Equations.** The Transformer page 4 attention equation and the six numbered displays in
  `2304.10557v6` are typed as positioned PDF glyphs with bounding boxes, source fragments and
  labels. These transcriptions preserve source positions. Exact symbolic notation for ambiguous
  glyphs and stacked operators still needs review. The existing sinusoidal expressions remain intact.
  Their adjacent source definition from block 182 is linked as proximity evidence.
- **Hierarchy and chunks.** The holdout restores the appendix and all 13 letter-numbered subsections,
  including separately positioned A.1 body prose. Numbered body sections and References also use
  positioned heading evidence. Narrative windows prefer complete sentences and paragraphs, repeat
  whole sentences within the overlap budget, and rebalance short tails within the same run.
  Embedding payloads reassemble from exact spans and omit cross-section proximity links.
- **Native Excel.** All ten `sample.xlsx` sheets now retain the first physical row and its typed
  numeric values. Unproven headers use synthetic column labels. CSV and Excel embedding manifests
  remain schema-only; the canonical artifacts retain the rows.
- **Titles.** The existing title selection rule is unchanged. The arXiv cover note remains an
  accepted limitation on the three earlier PDF fixtures.

## Before and after

Across the ten previously qualified fixtures, eligible inputs changed from 222 to 231 and
exclusions from 292 to 402. Each available fixture covers 100% of its eligible canonical narrative
bytes. This denominator excludes withheld source text and visual content. The same heuristic
flag for starting inside a sentence changed from 39 candidates to 0, and bodies under 120 bytes
changed from 19 to 18. Short bodies isolated by structural boundaries remain reviewable.

| Fixture | Eligible before → after | Excluded before → after | After narrative bytes | Overlap before → after | Builder ms before → after | Missing text pages |
|---|---:|---:|---:|---:|---:|---|
| [1706.03762v7.pdf](1706.03762v7/chunk_review.md) | 46 → 47 | 26 → 36 | 33,285 | 3.76% → 2.32% | 65.4 → 49.1 | — |
| [2022050694-NFRA-Annual-Report.pdf](2022050694-NFRA-Annual-Report/chunk_review.md) | — → 29 | — → 1636 | 8,951 | — → 0.00% | — → 185.9 | 2, 4, 28, 30, 32, 50, 51 |
| [2103.16775v1.pdf](2103.16775v1/chunk_review.md) | — → 148 | — → 1498 | 181,130 | — → 3.45% | — → 309.4 | — |
| [2203.14263v1.pdf](2203.14263v1/chunk_review.md) | — → 36 | — → 817 | 23,097 | — → 0.00% | — → 97.6 | — |
| [2212.14776v3.pdf](2212.14776v3/chunk_review.md) | 80 → 70 | 65 → 113 | 44,105 | 4.05% → 1.86% | 100.3 → 89.6 | — |
| [2304.10557v6.pdf](2304.10557v6/chunk_review.md) | 35 → 34 | 16 → 49 | 29,646 | 4.53% → 1.69% | 59.0 → 45.5 | — |
| [2412.20875v1.pdf](2412.20875v1/chunk_review.md) | 46 → 65 | 185 → 204 | 42,757 | 6.74% → 2.43% | 71.4 → 86.9 | — |
| [2501.05730v1.pdf](2501.05730v1/chunk_review.md) | — → 23 | — → 266 | 13,183 | — → 0.00% | — → 66.3 | — |
| [2501.09166v1.pdf](2501.09166v1/chunk_review.md) | — → 26 | — → 109 | 15,518 | — → 0.00% | — → 21.7 | — |
| [CR640_20026D3C6848957549C28BC67D580FE05683.pdf](CR640_20026D3C6848957549C28BC67D580FE05683/chunk_review.md) | — → 56 | — → 1975 | 4,430 | — → 0.00% | — → 233.3 | 1 |
| [MO_Post_2024_25.csv](MO_Post_2024_25/chunk_review.md) | 1 → 1 | 0 → 0 | 0 | 0.00% → 0.00% | 0.4 → 0.4 | — |
| [NFHS_5_India_Districts_Factsheet_Data.xls](NFHS_5_India_Districts_Factsheet_Data/chunk_review.md) | — → 3 | — → 2 | 0 | — → 0.00% | — → 57.3 | — |
| [National-Strategy-for-Artificial-Intelligence.pdf](National-Strategy-for-Artificial-Intelligence/chunk_review.md) | — → 228 | — → 1111 | 193,625 | — → 0.96% | — → 263.5 | 1, 11, 23, 47, 90 |
| [Newsletter-NITI-SandhanOct-25.pdf](Newsletter-NITI-SandhanOct-25/chunk_review.md) | — → 18 | — → 109 | 12,743 | — → 1.46% | — → 19.5 | — |
| [SEC-Form-10Q.pdf](SEC-Form-10Q/chunk_review.md) | — → 81 | — → 1840 | 58,077 | — → 1.11% | — → 242.6 | — |
| [Tirthdarshandata_0.csv](Tirthdarshandata_0/chunk_review.md) | 1 → 1 | 0 → 0 | 0 | 0.00% → 0.00% | 0.5 → 1.1 | — |
| [machine-readable-business-employment-data-mar-2026-quarter.csv](machine-readable-business-employment-data-mar-2026-quarter/chunk_review.md) | 1 → 1 | 0 → 0 | 0 | 0.00% → 0.00% | 224.5 → 217.6 | — |
| [rs_status_bill_passed_assent-1952-2016.csv](rs_status_bill_passed_assent-1952-2016/chunk_review.md) | 1 → 1 | 0 → 0 | 0 | 0.00% → 0.00% | 5.5 → 5.6 | — |
| [sample.xlsx](sample/chunk_review.md) | 10 → 10 | 0 → 0 | 0 | 0.00% → 0.00% | 1.8 → 1.9 | — |
| [survay.csv](survay/chunk_review.md) | 1 → 1 | 0 → 0 | 0 | 0.00% → 0.00% | 432.4 → 405.6 | — |

The builder timings are individual local runs under `tracemalloc`, with file loading for PDFs
and in-memory builds for tabular fixtures. Recovery, per-type counts, relationships, exclusions
and unresolved reasons are recorded in each `qualification.json`. Provider token limits remain
unmeasured. UTF-8 byte bounds, payload hashes, exact span reconstruction, ordered table rows,
local relationships and repeat manifest bytes were checked independently.

## Remaining source qualification

- **Unavailable full coverage.** Thirteen pages across CR640, the NFRA annual report and National
  Strategy have no recoverable text layer from the local parser. The table above records the
  physical pages. All nine recovered PDFs retain explicit unresolved layout coverage. Ambiguous
  rows and graphical fragments remain available for audit and excluded from typed evidence.
- **Live visual qualification.** Unverified plot and diagram descriptions, unreadable source
  images and raster-only expressions need independent source review or a separately approved
  vision or OCR run. The frozen PDF passed all 15 source checks and still reports unresolved
  visual work. Manual chunk review is required before any actual embedding generation.

## Reproduce

The backend suite went from 177 passing tests at the baseline to 195 passing tests. Both runs skipped
the one live AWS S3 and ODL test. The frontend test command found no test files.

From `backend`, use a fresh scratch output directory.

```sh
PHASE1_LIVE_TEST=0 AWS_EC2_METADATA_DISABLED=true uv run pytest -q -rs
PYTHONHASHSEED=0 PYTHONPATH=src uv run python scripts/qualify_semantic_evidence.py --output-dir /tmp/kre-semantic-review
```

[Previous semantic qualification and its original source judgments](https://github.com/souvik-dev07/knowledge-retrieval-engine/blob/75186144497cfde97abbf336c430cf7efc23984c/backend/output/embedding_qualification_report.md)
