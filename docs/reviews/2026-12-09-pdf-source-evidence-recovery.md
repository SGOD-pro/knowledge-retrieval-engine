# PDF source evidence recovery — 2026-12-09

Baseline `975d4b7`. Corpus status **FAIL**. This run recovered four independently identified cases and prepared a localized sample for manual OCR and vision approval. It used the original PDFs and existing native or offline extraction artifacts. No paid extraction, LAYA activity, embeddings or indexing ran.

## Verified recoveries

- 1706 p4 `display-4-1-47402` preserves QK transpose over the square root of d sub k. Both strokes were verified in the original PDF operators, and glyph baselines preserve the script placement.
- 1706 p10 `237` uses 12 source aligned Table 4 rows in place of six flattened rows. The new grid and original native extraction contained the same multiset of text and numeric tokens.
- 2212 p19 `source-table-1531` restores eight columns and ten rows. The first row retains accuracy 98.89, FT 77.80, NNZ 2.407, distance 0.242, and entropy 0.677. The three flattened spans stay in the source inventory as components.
- 2501.05730 p1 reads the left Abstract and Introduction before the right-column continuation. The independently positioned Introduction heading now owns the eligible continuation. Abstract eligibility still needs source verification.

The nine partial publications have only Poppler text-layer artifacts in the inspected Git history and local replay caches. No reusable ODL structured payload for those nine sources was found. The existing ODL and verified figure artifacts were reused for the four native fixture PDFs. Local text recovery was rerun for the nine partial publications to apply geometric reading order.

## Per-PDF results

Pages count physical pages referenced by at least one eligible input. Typed input counts are narrative/table/formula/figure/code. Recovery latency includes extraction or native replay, repair and publication. Chunk latency is a separately timed repeat on the same publication. The combined recovery time is available, while separate extraction and repair timings were not instrumented. Per-PDF approval estimates list requests / estimated input tokens / maximum output tokens. Actual requests, cache hits, paid repairs and actual token counts were zero for all PDFs. A geometric change or withholding does not by itself count as recovered evidence.

| PDF | Eligible pages | Eligible inputs | Eligible inputs by type | Confirmed recovery | Recovery / chunk ms | Planned requests / input / output | Remaining semantic status |
|---|---:|---:|---|---|---:|---:|---|
| 1706.03762v7 | 12 → 12 / 15 | 44 → 45 | 38/4/1/1/0 → 38/4/2/1/0 | p4 ruled fraction and radical; p10 Table 4 | 384.5 / 6.3 | 1 / 3,515 / 512 | FAIL / UNVERIFIED |
| 2304.10557v6 | 10 → 10 / 10 | 28 → 28 | 28/0/0/0/0 → 28/0/0/0/0 | None verified | 289.9 / 5.5 | 1 / 3,529 / 192 | FAIL / UNVERIFIED |
| 2103.16775v1 | 52 → 52 / 66 | 148 → 148 | 148/0/0/0/0 → 148/0/0/0/0 | None verified | 426.6 / 44.2 | 0 / 0 / 0 | FAIL / UNVERIFIED |
| 2203.14263v1 | 15 → 15 / 20 | 36 → 35 | 36/0/0/0/0 → 35/0/0/0/0 | None verified | 180.6 / 12.2 | 0 / 0 / 0 | FAIL / UNVERIFIED |
| 2212.14776v3 | 24 → 24 / 24 | 73 → 74 | 61/10/0/1/1 → 61/11/0/1/1 | p19 Appendix D Table 1 | 2918.4 / 10.1 | 1 / 3,525 / 256 | FAIL / UNVERIFIED |
| 2412.20875v1 | 22 → 22 / 22 | 60 → 60 | 47/9/0/4/0 → 47/9/0/4/0 | None verified | 15513.7 / 9.7 | 2 / 7,055 / 448 | FAIL / UNVERIFIED |
| 2501.05730v1 | 10 → 10 / 10 | 23 → 26 | 23/0/0/0/0 → 26/0/0/0/0 | p1 column ordering and Introduction membership; inline math open | 218.4 / 3.5 | 0 / 0 / 0 | FAIL / UNVERIFIED |
| 2501.09166v1 | 10 → 10 / 13 | 26 → 26 | 26/0/0/0/0 → 26/0/0/0/0 | None verified | 51.9 / 2.7 | 0 / 0 / 0 | FAIL / UNVERIFIED |
| SEC-Form-10Q | 24 → 24 / 32 | 81 → 81 | 81/0/0/0/0 → 81/0/0/0/0 | None verified | 162.0 / 30.5 | 0 / 0 / 0 | FAIL / UNVERIFIED |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 36 → 36 / 70 | 56 → 56 | 56/0/0/0/0 → 56/0/0/0/0 | None verified | 201.8 / 24.3 | 1 / 3,522 / 384 | FAIL / UNVERIFIED |
| 2022050694-NFRA-Annual-Report | 13 → 13 / 51 | 29 → 29 | 29/0/0/0/0 → 29/0/0/0/0 | None verified | 143.8 / 27.5 | 0 / 0 / 0 | FAIL / UNVERIFIED |
| National-Strategy-for-Artificial-Intelligence | 100 → 100 / 114 | 223 → 223 | 223/0/0/0/0 → 223/0/0/0/0 | None verified | 351.8 / 41.7 | 1 / 3,522 / 384 | FAIL / UNVERIFIED |
| Newsletter-NITI-SandhanOct-25 | 8 → 8 / 8 | 18 → 18 | 18/0/0/0/0 → 18/0/0/0/0 | None verified | 87.0 / 3.2 | 0 / 0 / 0 | FAIL / UNVERIFIED |

Physical page coverage changed from 336 to 336 of 455. Eligible inputs changed from 845 to 849. Unchecked order and newly eligible prose remain unverified.

## Manual approval gate

The [batch manifest](2026-12-09-pdf-qualification-batch.json) contains 7 requests with source and crop hashes, region identities, dimensions and limits. The planning estimate is 24,668 input tokens and a 2,176 output token cap, for approximately USD 0.0024 at the stated conservative planning rates of USD 0.071 and 0.284 per million input and output tokens. Rates depend on model and region and should be verified for the account before dispatch. [Amazon Bedrock pricing](https://aws.amazon.com/bedrock/pricing/)

The sample covers two difficult equations, two figures, one compound table and two text-bearing covers. It deliberately leaves the rest of the defect backlog open. Grouping, hashed deduplication, successful-key filtering, and document ceilings apply to the offline plan. There is no live dispatcher for this plan yet. The existing repair ledger and verification gate still apply to any future execution. No retries or reissued requests were attempted.

## Remaining defects

The independent source review findings outside the four confirmed recoveries remain open. These include summations with faulty glyph mappings, multi-region math, Table 3 and the other collapsed grids, missing figure regions or unsupported descriptions, section membership, and split references. The accepted title-selection policy is unchanged. The corpus is unsuitable for Titan qualification.

## The 119 baseline page gaps

Physical source inventories, original render inspections from the prior census, and the before/after manifests were reconciled. “No text layer” includes both substantive visual-only pages and blank or decorative pages. See the [prior visual classification](2026-12-09-pdf-semantic-blocker-followup.md#physical-page-census) for that distinction. NFRA and National Strategy cover classifications remain as documented there. The new gap since the 118-page census is listed alongside the other 118.

| PDF | Physical page | Source text status | Baseline exclusions | Eligible after |
|---|---:|---|---|---|
| 1706.03762v7 | 13 | visible text layer | canonical_container × 1, standalone_caption × 1, unresolved_canonical_evidence × 1 | no |
| 1706.03762v7 | 14 | visible text layer | canonical_container × 1, standalone_caption × 1, unresolved_canonical_evidence × 1 | no |
| 1706.03762v7 | 15 | visible text layer | canonical_container × 1, standalone_caption × 1, unresolved_canonical_evidence × 1 | no |
| 2103.16775v1 | 8 | visible text layer | unresolved_canonical_evidence × 151 | no |
| 2103.16775v1 | 41 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 42 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 44 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 46 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 51 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 52 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 55 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 57 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 62 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 63 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 64 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 65 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2103.16775v1 | 66 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2203.14263v1 | 8 | visible text layer | unresolved_canonical_evidence × 27 | no |
| 2203.14263v1 | 14 | visible text layer | unresolved_canonical_evidence × 44 | no |
| 2203.14263v1 | 18 | visible text layer | unresolved_canonical_evidence × 45 | no |
| 2203.14263v1 | 19 | visible text layer | unresolved_canonical_evidence × 42 | no |
| 2203.14263v1 | 20 | visible text layer | unresolved_canonical_evidence × 6 | no |
| 2501.09166v1 | 4 | visible text layer | unresolved_canonical_evidence × 8 | no |
| 2501.09166v1 | 12 | visible text layer | unresolved_canonical_evidence × 2 | no |
| 2501.09166v1 | 13 | visible text layer | unresolved_canonical_evidence × 1 | no |
| SEC-Form-10Q | 3 | visible text layer | unresolved_canonical_evidence × 34 | no |
| SEC-Form-10Q | 4 | visible text layer | unresolved_canonical_evidence × 125 | no |
| SEC-Form-10Q | 5 | visible text layer | unresolved_canonical_evidence × 70 | no |
| SEC-Form-10Q | 6 | visible text layer | unresolved_canonical_evidence × 93 | no |
| SEC-Form-10Q | 7 | visible text layer | unresolved_canonical_evidence × 104 | no |
| SEC-Form-10Q | 8 | visible text layer | unresolved_canonical_evidence × 89 | no |
| SEC-Form-10Q | 10 | visible text layer | unresolved_canonical_evidence × 184 | no |
| SEC-Form-10Q | 15 | visible text layer | unresolved_canonical_evidence × 283 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 1 | no text layer | no input records | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 4 | visible text layer | unresolved_canonical_evidence × 6 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 7 | visible text layer | unresolved_canonical_evidence × 32 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 8 | visible text layer | unresolved_canonical_evidence × 33 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 18 | visible text layer | unresolved_canonical_evidence × 36 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 19 | visible text layer | unresolved_canonical_evidence × 37 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 22 | visible text layer | unresolved_canonical_evidence × 31 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 26 | visible text layer | unresolved_canonical_evidence × 34 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 28 | visible text layer | unresolved_canonical_evidence × 30 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 29 | visible text layer | unresolved_canonical_evidence × 7 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 30 | visible text layer | unresolved_canonical_evidence × 38 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 40 | visible text layer | unresolved_canonical_evidence × 34 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 41 | visible text layer | unresolved_canonical_evidence × 38 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 45 | visible text layer | unresolved_canonical_evidence × 29 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 48 | visible text layer | unresolved_canonical_evidence × 38 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 49 | visible text layer | unresolved_canonical_evidence × 29 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 50 | visible text layer | unresolved_canonical_evidence × 34 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 51 | visible text layer | unresolved_canonical_evidence × 31 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 54 | visible text layer | unresolved_canonical_evidence × 28 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 55 | visible text layer | unresolved_canonical_evidence × 34 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 56 | visible text layer | unresolved_canonical_evidence × 14 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 57 | visible text layer | unresolved_canonical_evidence × 10 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 58 | visible text layer | unresolved_canonical_evidence × 20 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 59 | visible text layer | unresolved_canonical_evidence × 11 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 60 | visible text layer | unresolved_canonical_evidence × 9 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 61 | visible text layer | unresolved_canonical_evidence × 5 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 62 | visible text layer | unresolved_canonical_evidence × 9 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 64 | visible text layer | unresolved_canonical_evidence × 14 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 65 | visible text layer | unresolved_canonical_evidence × 7 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 66 | visible text layer | unresolved_canonical_evidence × 4 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 67 | visible text layer | unresolved_canonical_evidence × 9 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 68 | visible text layer | unresolved_canonical_evidence × 67 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 69 | visible text layer | unresolved_canonical_evidence × 30 | no |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 70 | visible text layer | unresolved_canonical_evidence × 76 | no |
| 2022050694-NFRA-Annual-Report | 1 | visible text layer | unresolved_canonical_evidence × 10 | no |
| 2022050694-NFRA-Annual-Report | 2 | no text layer | no input records | no |
| 2022050694-NFRA-Annual-Report | 3 | visible text layer | unresolved_canonical_evidence × 8 | no |
| 2022050694-NFRA-Annual-Report | 4 | no text layer | no input records | no |
| 2022050694-NFRA-Annual-Report | 5 | visible text layer | unresolved_canonical_evidence × 42 | no |
| 2022050694-NFRA-Annual-Report | 6 | visible text layer | unresolved_canonical_evidence × 49 | no |
| 2022050694-NFRA-Annual-Report | 7 | visible text layer | unresolved_canonical_evidence × 44 | no |
| 2022050694-NFRA-Annual-Report | 8 | visible text layer | unresolved_canonical_evidence × 63 | no |
| 2022050694-NFRA-Annual-Report | 9 | visible text layer | unresolved_canonical_evidence × 34 | no |
| 2022050694-NFRA-Annual-Report | 10 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2022050694-NFRA-Annual-Report | 11 | visible text layer | unresolved_canonical_evidence × 73 | no |
| 2022050694-NFRA-Annual-Report | 12 | visible text layer | unresolved_canonical_evidence × 79 | no |
| 2022050694-NFRA-Annual-Report | 13 | visible text layer | unresolved_canonical_evidence × 79 | no |
| 2022050694-NFRA-Annual-Report | 14 | visible text layer | unresolved_canonical_evidence × 24 | no |
| 2022050694-NFRA-Annual-Report | 15 | visible text layer | unresolved_canonical_evidence × 81 | no |
| 2022050694-NFRA-Annual-Report | 16 | visible text layer | unresolved_canonical_evidence × 67 | no |
| 2022050694-NFRA-Annual-Report | 17 | visible text layer | unresolved_canonical_evidence × 54 | no |
| 2022050694-NFRA-Annual-Report | 18 | visible text layer | unresolved_canonical_evidence × 74 | no |
| 2022050694-NFRA-Annual-Report | 19 | visible text layer | unresolved_canonical_evidence × 47 | no |
| 2022050694-NFRA-Annual-Report | 20 | visible text layer | unresolved_canonical_evidence × 31 | no |
| 2022050694-NFRA-Annual-Report | 21 | visible text layer | unresolved_canonical_evidence × 64 | no |
| 2022050694-NFRA-Annual-Report | 22 | visible text layer | unresolved_canonical_evidence × 58 | no |
| 2022050694-NFRA-Annual-Report | 23 | visible text layer | unresolved_canonical_evidence × 118 | no |
| 2022050694-NFRA-Annual-Report | 24 | visible text layer | unresolved_canonical_evidence × 76 | no |
| 2022050694-NFRA-Annual-Report | 25 | visible text layer | unresolved_canonical_evidence × 6 | no |
| 2022050694-NFRA-Annual-Report | 26 | visible text layer | unresolved_canonical_evidence × 5 | no |
| 2022050694-NFRA-Annual-Report | 27 | visible text layer | unresolved_canonical_evidence × 78 | no |
| 2022050694-NFRA-Annual-Report | 28 | no text layer | no input records | no |
| 2022050694-NFRA-Annual-Report | 29 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2022050694-NFRA-Annual-Report | 30 | no text layer | no input records | no |
| 2022050694-NFRA-Annual-Report | 32 | no text layer | no input records | no |
| 2022050694-NFRA-Annual-Report | 37 | visible text layer | unresolved_canonical_evidence × 2 | no |
| 2022050694-NFRA-Annual-Report | 46 | visible text layer | unresolved_canonical_evidence × 17 | no |
| 2022050694-NFRA-Annual-Report | 47 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2022050694-NFRA-Annual-Report | 48 | visible text layer | unresolved_canonical_evidence × 3 | no |
| 2022050694-NFRA-Annual-Report | 49 | visible text layer | unresolved_canonical_evidence × 69 | no |
| 2022050694-NFRA-Annual-Report | 50 | no text layer | no input records | no |
| 2022050694-NFRA-Annual-Report | 51 | no text layer | no input records | no |
| National-Strategy-for-Artificial-Intelligence | 1 | no text layer | no input records | no |
| National-Strategy-for-Artificial-Intelligence | 2 | visible text layer | unresolved_canonical_evidence × 3 | no |
| National-Strategy-for-Artificial-Intelligence | 4 | visible text layer | unresolved_canonical_evidence × 35 | no |
| National-Strategy-for-Artificial-Intelligence | 10 | visible text layer | unresolved_canonical_evidence × 3 | no |
| National-Strategy-for-Artificial-Intelligence | 11 | no text layer | no input records | no |
| National-Strategy-for-Artificial-Intelligence | 23 | no text layer | no input records | no |
| National-Strategy-for-Artificial-Intelligence | 47 | no text layer | no input records | no |
| National-Strategy-for-Artificial-Intelligence | 90 | no text layer | no input records | no |
| National-Strategy-for-Artificial-Intelligence | 94 | visible text layer | unresolved_canonical_evidence × 3 | no |
| National-Strategy-for-Artificial-Intelligence | 95 | visible text layer | unresolved_canonical_evidence × 2 | no |
| National-Strategy-for-Artificial-Intelligence | 96 | visible text layer | unresolved_canonical_evidence × 6 | no |
| National-Strategy-for-Artificial-Intelligence | 97 | visible text layer | unresolved_canonical_evidence × 18 | no |
| National-Strategy-for-Artificial-Intelligence | 98 | visible text layer | unresolved_canonical_evidence × 3 | no |
| National-Strategy-for-Artificial-Intelligence | 109 | visible text layer | undecodable_source_glyphs × 11, unresolved_canonical_evidence × 7 | no |

## Structural recheck

Independently rendered 455 source pages and checked source and upstream artifact digests, IDs, relationships, exact narrative spans, overlap and budget bounds across 11,798 canonical blocks, 816 chunks and 10,640 manifest records. No structural issues were detected. This is separate from the source inspection of the recovered cases above.

A before-and-after span comparison found no loss of previously eligible narrative characters outside the three Appendix D table fragments and their caption, which moved to the typed table record. New table and formula recovery was verified in canonical records and prepared inputs. The legacy Markdown for the native PDFs still carries its original table and formula formatting.

The frozen 2412 replay passed all 15 source checks, retained its published digest, and made 19 offline stub calls with zero live requests. The fresh-repair source reader and frozen replay both recover the verified attention expression from the same vector strokes.

The complete backend regression run passed with 206 tests and one skip. The focused PDF publication, extraction and qualification tests passed with 39 tests. Full regressions for the remaining semantic blockers are still open.
