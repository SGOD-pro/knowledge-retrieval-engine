# Final Evidence Based Closure Audit: Phase 1 and Phase 2

- **Repository**: `souvik-dev07/knowledge-retrieval-engine` (`rebuild`)
- **Commit HEAD**: `66074e4c0a74b5e8fe137f44a1702f65bf9199ab`
- **Working tree**: `M backend/src/phase1/README.md` preserved untouched; zero production code changes
- **Mode**: Read only audit (`LAYA OFF`, `0` additional paid calls)
- **Prior qualification report**: [2026-12-11-phase1-phase2-final-qualification.md](2026-12-11-phase1-phase2-final-qualification.md)
- **Sanitized raw evidence**: [2026-12-11-live-unseen-qualification-evidence.json](2026-12-11-live-unseen-qualification-evidence.json)

---

## Verdicts

- **Phase 1 Verdict**: **PARTIAL** (all deterministic, tabular, ODL extraction, repair safety, and provenance gates pass; `3/3` unseen PDFs remain `PARTIAL` at the document level due to `86` genuinely unverified math, grid, heading, and unaligned figure elements that are safely withheld rather than hallucinated).
- **Phase 2 Verdict**: **PASS** (all Section 1 atomic, Copy on Write Workspace Snapshot, admission, Titan V2 embedding, Dense Qdrant, BM25, Knowledge Map, and retrieval gates pass; dataset dense publication remains intentionally decoupled and truthfully reported as `DEGRADED` with `dense_publication_unavailable`).

---

## 1. Classification of All 86 Unresolved PDF Elements

All `86` genuine unresolved elements across the `3` unseen PDFs (`98` pages) were audited from `embedding_readiness.json`, `embedding_inputs.json`, and `blocks.json`:

| Document | Count | Type & Reason | Source Pages / Anchors | Root Cause Classification | Retrieval Impact |
|---|---|---|---|---|---|
| `arxiv_2305_18290_dpo` | `16` | `formula` (`formula_structure_unverified`) | Formula blocks incl. pages `6, 17, 18` (`formula_operator_or_operand_mismatch`) | Extraction limitation (PDF math glyph stream lacks verified TeX) | Excluded from Dense/BM25; prose around equations remains searchable (`Recall@1 = 1.00` on `u01`–`u03`) |
| `arxiv_2305_18290_dpo` | `5` | `table` (`unresolved_canonical_evidence`) | Appendix prompt/example tables pages `22–26` (`insufficient_source_table_grid`) | Extraction limitation (borderless prompt tables) | Excluded from Dense/BM25; main paper results remain searchable |
| `arxiv_2305_18290_dpo` | `4` | `paragraph` (`undecodable_source_glyphs`) | Math-heavy prose paragraphs | Extraction limitation (undecodable font glyphs) | Excluded safely to prevent garbage tokens |
| `arxiv_2305_18290_dpo` | `5` | `figure` (`3`) + `image` (`2`) (`unresolved_canonical_evidence`) | Pages `2, 8, 27` (`figure_not_aligned_to_markdown`, `axis_tick_glyphs_need_visual_verification`) | Extraction/alignment limitation | Chart/figure internals withheld; captions preserved in narrative context |
| `fed_fsr_2024_11` | `43` | `heading` (`unresolved_canonical_evidence`) | Unbound headings across `69` pages (`patch_rejected` x1, `missing_page` `[4, 8, 12, 68]` `model_reported_unreadable`) | Extraction/repair limitation (4 chart-dense pages unreadable; rejected heading patch preserved safely) | Standalone headings withheld; `146` narrative + `4` table chunks remain searchable (`Recall@1 = 1.00` on `u04`–`u06`) |
| `fed_fsr_2024_11` | `10` | `image` (`unresolved_canonical_evidence`) | Cover/TOC images on pages `1` (`1`) and `2` (`9`) (`figure_not_aligned_to_markdown`) | Extraction limitation (decorative/unaligned graphics) | Zero retrieval loss (non-substantive cover/TOC graphics) |
| `usgs_fs2023_3015` | `3` | `image` (`unresolved_canonical_evidence`) | Pages `1` (`2`) and `2` (`1`) (`figure_not_aligned_to_markdown`) | Extraction limitation (unaligned panel graphics) | Zero narrative loss (`100%` text recovered; `Recall@1 = 1.00` on `u07`–`u08`) |

---

## 2. Verification of All 305 Structural Exclusions

All `305` structural exclusions (`117` in `arxiv_2305_18290_dpo`, `182` in `fed_fsr_2024_11`, `6` in `usgs_fs2023_3015`) are **legitimate**:
- `canonical_container` (`162`: `90` `list` + `72` `text block`): wrapper containers whose child items are already represented in admitted chunks.
- `standalone_caption` (`63` `caption`): captions already attached to parent figure/table context.
- `source_display_component` (`63` `paragraph`) & `source_figure_component` (`12`: `10` `paragraph`, `1` `table`, `1` `caption`): sub-fragments already represented by parent display/figure units.
- `unsupported_evidence_type` (`1` `sidenote`): margin annotation excluded by policy.

---

## 3. Source Fidelity vs. Original Unseen PDFs (`pdftotext` & Page Anchor Comparison)

- `arxiv_2305_18290_dpo.pdf` (`27/27` pages): `repaired.md` `14,854` words vs `pdftotext` `15,518` words (`95.7%` word coverage). Two-column reading order and section hierarchy (`1`–`6`, `5.1`, `5.2`, `6.1`–`6.3`) preserved; `4.3%` gap corresponds to unaligned figure labels and unresolved equation/grid fragments.
- `fed_fsr_2024_11.pdf` (`69/69` pages reported, `4` chart-heavy pages `[4, 8, 12, 68]` marked `missing_page`): `repaired.md` `20,257` words vs `pdftotext` `21,305` words (`95.1%` word coverage). `4` structured tables auto-admitted and indexed.
- `usgs_fs2023_3015.pdf` (`2/2` pages): `repaired.md` `1,102` words vs `pdftotext` `1,082` words (`100%` narrative + markdown formatting).

---

## 4. Dataset Schema Embeddings vs. `dense_publication_unavailable`

`CombinedBaselinePipeline.publish_dataset` ([service.py#L695-L740](file:///home/swyra/Desktop/Projects/knowledge-retrieval-engine/backend/src/phase2/pipeline/service.py#L695-L740)) intentionally stages only `DatasetRegistry`, `BM25LexicalIndexStore` (`build_dataset_lexical_records`), and `KnowledgeMapStore`, returning `(result, None, new_bm25_gen)` with `dense_publication_unavailable`. This is an **intentional Phase 2 offline boundary** keeping dataset registration independent of paid embeddings. Separately, `build_dataset_embedding_inputs(reg)` + `TitanEmbeddingClient.embed` embedded all `4` schema descriptors (`837` tokens, `$0.00001674 USD`, all norms `1.0`).

---

## 5. Reconciliation of Inputs, Embeddings, Cache, Calls, and Retries

- **PDF admitted inputs**: `84 + 150 + 9 = 243` (`0` rejected).
- **Unique PDF embeddings**: `84 + 147 + 9 = 240` (`3` deduplicated cache hits within `fed_fsr_2024_11`).
- **Provider calls & retries**: `84` (`arxiv`) + `156` (`fed_fsr`: `147` + `9` `ThrottlingException` retries) + `9` (`usgs`) + `4` (dataset schemas) + `16` (query embeddings across `2 x 8` runs) = **`269` attempted calls**, `0` failed vectors.
- **Total confirmed Titan V2 spend**: **`$0.00121084 USD`** (`60,542` total input tokens, `0.81%` of the `$0.15 USD` approved budget).

---

## 6. Per-Document Latency, Tokens, and Cost Summary

| Document ID | ODL + Repair | Pipeline Publish | Titan V2 Tokens / Cost | Status |
|---|---|---|---|---|
| `arxiv_2305_18290_dpo` | Live (`PARTIAL`; token telemetry uncaptured) | `257.78 ms` (from cache) | `26,043` tok / `$0.00052086` (`58.38s` live embed) | `PUBLISHED` |
| `fed_fsr_2024_11` | Live (`PARTIAL`; token telemetry uncaptured) | `290.49 ms` (from cache) | `31,545` tok / `$0.00063090` (`120.38s` live embed, `9` retries) | `PUBLISHED` |
| `usgs_fs2023_3015` | `21,930.16 ms` ODL + `113.69 ms` repair (`0` vision calls) | `61.99 ms` (from cache) | `1,865` tok / `$0.00003730` (`7.54s` live embed) | `PUBLISHED` |
| `readxl_datasets` | `~92 ms` deterministic | `89.55 ms` | `659` tok / `$0.00001318` (separate schema embed) | `DEGRADED` |
| `world_bank_population` | `~474 ms` deterministic | `514.93 ms` | `178` tok / `$0.00000356` (separate schema embed) | `DEGRADED` |

---

## 7. Distinction of Findings

- **Architecture defects**: None remaining in Phase 1 or Phase 2 offline/atomic paths (`18/18` Section 1 & CoW gates pass, `348 passed, 1 skipped` in full suite).
- **Extraction limitations**: `86` unresolved items (`16` math formulas, `5` borderless tables, `4` undecodable glyph paragraphs, `43` unbound headings / `4` unreadable chart pages, `18` unaligned images/figures) safely withheld as `PARTIAL`.
- **Intentionally deferred enhancements**: Multi-image vision batching, dataset automated dense indexing in `publish_dataset`, differential page-level ingestion (after Phase 4), and Phase 3 retrieval routing.
