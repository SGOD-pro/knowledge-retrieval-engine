# Deterministic PDF repair verification

The qualification for `39a52bafd134230c38eeb4193d9d6d63d4052938` includes a fresh live benchmark, individual source scores, and a PDF inspection of the unresolved figures. [Qualification report](2026-12-05-repair-qualification-39a52ba.md)

The baseline was `e42be7c83e287df4ed42f632ac42891e04accd6c` on `rebuild`. Arm A used the pinned hybrid implementation, arm B used the candidate with rendering and providers disabled, and arm C used the candidate hybrid implementation. The three arms read the same local PDFs and the same ODL response for each PDF. The runner reused the existing upload records and invoked ODL once per document. All arms had zero upload or ODL time during measurement. Each repair ran in a fresh Python process. The live arms used the same Bedrock region, model IDs, limits, and uncached provider calls. Provider responses can vary between runs.

## Rule audit

| Rule | Published behavior and verification |
| --- | --- |
| R01 | Converts a consecutive numbering run of at least three heading-shaped list items to list items. When native blocks exist, requires source list membership. |
| R02 | Demotes figure and table captions from headings and updates the canonical block type. |
| R03 | Joins adjacent same-page paragraphs when both anchors and the positioned source text agree and the column and line spacing support continuation. The publication test asserts the merged Markdown, source IDs, retired successor, and provider bypass. |
| R04 | Joins eligible continuations across physical pages and preserves per-page bounding boxes and character offsets. The live corpus join is on pages 5–6 of 2212.14776v3. Phase 2 uses the offsets for page references. |
| R05 | Removes a caption’s false list marker. A later visual description can be added without overriding the caption edit. |
| R06 | Preserves footnotes and other boundary elements by vetoing paragraph joins. Guard decisions earn no repair credit. |
| R07 | Reconstructs captioned figures from source-positioned panels and sparse diagram grids. Keeps source component IDs, native rows, and asset references. Page 18 publishes one reconstructed Figure 2 and bypasses the four failed tile requests. Unbound empty grids remain unresolved. |
| R08 | Attaches positioned axis labels to the source figure. Pages 8 and 9 gain X1 and X2. The extracted numeric glyphs remain traceable pending visual verification. |
| R09 | Removes repeated running headers or footers only after matching source text in the same margin on at least three pages. Body repetitions remain in the output. |
| R10 | Reconstructs tables above or below captions. Requires the complete extracted span to match source glyph order, then publishes the positioned cells, blanks and spans. Pages 11, 22, 23 and 24 of 2212.14776v3 pass the full-grid check. |
| R11 | Decodes safe prose entities while protecting Markdown links, code, formulas, and HTML syntax. |
| R12 | Normalizes known ligatures and reconstructs the two positional encoding equations when the extracted glyph sequence and PDF layout agree. Any other formula patch must match the complete source operator and operand sequence. |
| R13 | Fences the verified pseudocode and restores source line breaks and indentation. For Algorithm 1, the overlapping glyphs in the positioned source and the slash in the independent extraction both support `≠`. |
| R14 | Removes an adjacent identical generated image description. Other figures' descriptions remain distinct. |

## Before continuing chunking

- **2212.14776v3, pages 7 and 10.** Six narrative chunks still contain plot fragments from these pages. Page 7 has two unresolved grid blocks, `1259` and `1265`. Page 10 still has the unaligned “data percentage” heading, `1345`. The figure planner requires a wide native image anchor and a one-to-one grid match. Neither page qualifies for automatic reconstruction. [source_figures.py:36](https://github.com/souvik-dev07/knowledge-retrieval-engine/blob/254918a72e360cc44357b7dc51ab7b7c3a94e6b2/backend/src/phase1/source_figures.py#L36)
- **2212.14776v3, pages 8 and 9.** Page 8 visibly shows negative ticks that both PDF text paths lose. The reconstructed figures carry the positioned numeric glyphs separately and emit `axis_tick_glyphs_need_visual_verification`. The scorer gives credit for attaching the named axes only. [source_figures.py:126](https://github.com/souvik-dev07/knowledge-retrieval-engine/blob/254918a72e360cc44357b7dc51ab7b7c3a94e6b2/backend/src/phase1/source_figures.py#L126) [pdf_repair.py:1360](https://github.com/souvik-dev07/knowledge-retrieval-engine/blob/254918a72e360cc44357b7dc51ab7b7c3a94e6b2/backend/src/phase1/pdf_repair.py#L1360)
- **1706.03762v7, pages 14 and 15.** Two live descriptions miss the scorer’s visible details. The current fragment gate rejects unreadable responses, caption echoes, and still-fragmented replies. It cannot establish that the model captured those specific visual details, so the two failures are included in the quality checks but absent from the runtime unresolved count. [pdf_repair.py:1106](https://github.com/souvik-dev07/knowledge-retrieval-engine/blob/254918a72e360cc44357b7dc51ab7b7c3a94e6b2/backend/src/phase1/pdf_repair.py#L1106)
- **2304.10557v6, page 2.** Target `h-47` is the numbered note beginning “2 Note that much of the literature…” on raw Markdown line 47. The heading detector treats it as a numbered heading candidate. The verifier rejects the proposal and the original note stays in the publication. [pdf_repair.py:706](https://github.com/souvik-dev07/knowledge-retrieval-engine/blob/254918a72e360cc44357b7dc51ab7b7c3a94e6b2/backend/src/phase1/pdf_repair.py#L706) [pdf_repair.py:1058](https://github.com/souvik-dev07/knowledge-retrieval-engine/blob/254918a72e360cc44357b7dc51ab7b7c3a94e6b2/backend/src/phase1/pdf_repair.py#L1058)

## Regression suites

`cd backend && AWS_EC2_METADATA_DISABLED=true PHASE1_LIVE_TEST=0 .venv/bin/pytest -q` passed **134 tests with one skip**. The skipped test requires live S3 and ODL. The separate live benchmark exercised ODL and Bedrock. The Phase 2 scoring run wrote scratch artifacts only. It used the same chunker and settings for every arm.

## Benchmark results

| Arm | Source checks | Unique unresolved | Repair calls | Vision calls | Reported input / output tokens | Contaminated narrative chunks | Pages rendered |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 5/19 (26.3%) | 18 | 8 | 22 | 44,811 / 4,496 | 17/126 | 8 |
| B | 16/19 (84.2%) | 40 | 0 | 0 | 0 / 0 | 6/132 | 0 |
| C | 17/19 (89.5%) | 6 | 3 | 15 | 27,211 / 2,094 | 6/121 | 4 |

The same 19 checks ran against every arm. The score checks published content and provenance, never detector or acceptance counters. It covers 1706’s full positional encoding pair, two full source tables, two heading splits, and three figure descriptions. It covers the four full cell grids on 2212 pages 11 and 22–24, Algorithm 1, the pages 5–6 paragraph, named axes on pages 8 and 9, and the page 18 diagram. It also checks both 2304 page 2 captions in Markdown and JSON. The score measures this fixed set of defects.

Unique unresolved counts combine Phase 1 issues and Phase 2 block/reference issues. Within a document, a target ID counts once. Issues without IDs use kind, page, and line. Vision includes standalone descriptions and image-backed figure fragment batches. Repair includes heading, formula, and table calls, including retries. One baseline provider attempt returned no usage data. The table reports observed tokens.

A contaminated narrative chunk intersects source block IDs for flattened tables, algorithm text, or plot fragments in the fixed corpus, or contains one of the known flattened equation, table or diagram strings. Arm C has no contamination from the repaired tables, the algorithm or the reconstructed page 18 diagram. The six remaining hits come from pages 7 and 10 of 2212.14776v3.

| Arm | Detect and deterministic repair (ms) | Render (ms) | Model (ms) | Verify (ms) | Publish (ms) | Phase 1 elapsed (ms) | Phase 2 chunking (ms) | Maximum process RSS (MiB) | Maximum render temp disk (KiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 5,830.6 | 4,953.0 | 18,111.0 | 2.1 | 38.5 | 28,935.5 | 33.7 | 218.9 | 359.7 |
| B | 6,562.5 | 0.0 | 0.0 | 0.0 | 40.8 | 6,603.8 | 35.4 | 219.1 | 0.0 |
| C | 6,477.7 | 2,574.3 | 9,217.8 | 0.8 | 50.5 | 18,321.3 | 33.4 | 219.2 | 292.8 |

Stage times are sums across the three fresh processes. Model time is elapsed stage time, including overlapping requests. RSS and render temp disk are the largest per-document peaks. Rendering and model entries for arm B are zero.

| Arm | Document | Source checks | Unique unresolved | Repair / vision | Input / output tokens | Phase 1 (ms) | RSS (MiB) | Contaminated / total chunks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 1706.03762v7 | 5/8 | 4 | 2 / 6 | 16,412 / 1,082 | 8,327.5 | 110.9 | 0 / 40 |
| A | 2212.14776v3 | 0/9 | 13 | 5 / 9 | 19,900 / 2,535 | 16,901.3 | 218.9 | 17 / 58 |
| A | 2304.10557v6 | 0/2 | 1 | 1 / 7 | 8,499 / 879 | 3,706.7 | 88.3 | 0 / 28 |
| B | 1706.03762v7 | 5/8 | 20 | 0 / 0 | 0 / 0 | 1,772.7 | 85.9 | 0 / 46 |
| B | 2212.14776v3 | 9/9 | 9 | 0 / 0 | 0 / 0 | 4,449.1 | 219.1 | 6 / 58 |
| B | 2304.10557v6 | 2/2 | 11 | 0 / 0 | 0 / 0 | 382.1 | 70.4 | 0 / 28 |
| C | 1706.03762v7 | 6/8 | 0 | 1 / 6 | 15,219 / 892 | 7,534.3 | 113.5 | 0 / 35 |
| C | 2212.14776v3 | 9/9 | 5 | 1 / 2 | 3,493 / 306 | 6,860.2 | 219.2 | 6 / 58 |
| C | 2304.10557v6 | 2/2 | 1 | 1 / 7 | 8,499 / 896 | 3,926.7 | 88.6 | 0 / 28 |

The local run directory is `/tmp/kre-det-benchmark`. The three `inputs/*.json` snapshots are shared across arms. `final-metrics.json` has all 19 check results, reason counts and per-document stage metrics. `score.py` applies the same checks to every arm and scores Phase 2 from the canonical Phase 1 JSON. The per-arm directories contain the raw and published Markdown, canonical blocks, target outcomes, telemetry and the scored chunk artifacts.

| Shared snapshot | SHA-256 |
| --- | --- |
| 1706.03762v7 | `61c278904f7161f5dcff47b969da2be1cb163aa505822b9957a17a64e5493441` |
| 2212.14776v3 | `cee0c2c1a57769f59164849024c65146c1f37cb7159dc5cbc390103208bcd0f3` |
| 2304.10557v6 | `5bb75db6cfffbeff565fc1b405032baaf824dcb693be09a2e0a2402f0d3458cc` |
