# PDF semantic blocker follow-up

Baseline: `ac9c591`. The [independent review](2026-12-09-independent-pdf-semantic-verification.md) contains the source comparisons.

## Physical page census

The census uses the original page render, independent Poppler text extraction, and canonical and manifest page references. Low variation is a pixel test and can include decorative pages. Text on a page without at least one eligible input is still available in the PDF.

| PDF | Page | Classification | Baseline manifest reasons | Eligible after |
|---|---:|---|---|---:|
| 1706.03762v7 | 13 | Unresolved evidence or insufficient context | `canonical_container` × 1, `standalone_caption` × 1, `unresolved_canonical_evidence` × 1 | 0 |
| 1706.03762v7 | 14 | Unresolved evidence or insufficient context | `canonical_container` × 1, `standalone_caption` × 1, `unresolved_canonical_evidence` × 1 | 0 |
| 1706.03762v7 | 15 | Unresolved evidence or insufficient context | `canonical_container` × 1, `standalone_caption` × 1, `unresolved_canonical_evidence` × 1 | 0 |
| 2103.16775v1 | 8 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 151 | 0 |
| 2103.16775v1 | 41 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 42 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 44 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 46 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 51 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 52 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 55 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 57 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 62 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 63 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 64 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 65 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2103.16775v1 | 66 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2203.14263v1 | 8 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 27 | 0 |
| 2203.14263v1 | 14 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 44 | 0 |
| 2203.14263v1 | 18 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 45 | 0 |
| 2203.14263v1 | 19 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 42 | 0 |
| 2203.14263v1 | 20 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 6 | 0 |
| 2501.09166v1 | 4 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 8 | 0 |
| 2501.09166v1 | 12 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 2 | 0 |
| 2501.09166v1 | 13 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 1 | 0 |
| SEC-Form-10Q | 3 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 34 | 0 |
| SEC-Form-10Q | 4 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 125 | 0 |
| SEC-Form-10Q | 5 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 70 | 0 |
| SEC-Form-10Q | 6 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 93 | 0 |
| SEC-Form-10Q | 7 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 104 | 0 |
| SEC-Form-10Q | 8 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 89 | 0 |
| SEC-Form-10Q | 10 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 184 | 0 |
| SEC-Form-10Q | 15 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 283 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 1 | Extraction gap (visual content) | No manifest records | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 4 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 6 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 7 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 32 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 8 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 33 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 18 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 36 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 19 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 37 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 22 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 31 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 26 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 34 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 28 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 30 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 29 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 7 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 30 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 38 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 40 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 34 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 41 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 38 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 45 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 29 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 48 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 38 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 49 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 29 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 50 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 34 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 51 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 31 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 54 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 28 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 55 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 34 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 56 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 14 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 57 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 10 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 58 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 20 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 59 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 11 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 60 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 9 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 61 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 5 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 62 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 9 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 64 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 14 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 65 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 7 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 66 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 4 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 67 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 9 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 68 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 67 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 69 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 30 | 0 |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 70 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 76 | 0 |
| 2022050694-NFRA-Annual-Report | 1 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 10 | 0 |
| 2022050694-NFRA-Annual-Report | 2 | Blank or decorative | No manifest records | 0 |
| 2022050694-NFRA-Annual-Report | 3 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 8 | 0 |
| 2022050694-NFRA-Annual-Report | 4 | Blank or decorative | No manifest records | 0 |
| 2022050694-NFRA-Annual-Report | 5 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 42 | 0 |
| 2022050694-NFRA-Annual-Report | 6 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 49 | 0 |
| 2022050694-NFRA-Annual-Report | 7 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 44 | 0 |
| 2022050694-NFRA-Annual-Report | 8 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 63 | 0 |
| 2022050694-NFRA-Annual-Report | 9 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 34 | 0 |
| 2022050694-NFRA-Annual-Report | 10 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2022050694-NFRA-Annual-Report | 11 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 73 | 0 |
| 2022050694-NFRA-Annual-Report | 12 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 79 | 0 |
| 2022050694-NFRA-Annual-Report | 13 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 79 | 0 |
| 2022050694-NFRA-Annual-Report | 14 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 24 | 0 |
| 2022050694-NFRA-Annual-Report | 15 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 81 | 0 |
| 2022050694-NFRA-Annual-Report | 16 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 67 | 0 |
| 2022050694-NFRA-Annual-Report | 17 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 54 | 0 |
| 2022050694-NFRA-Annual-Report | 18 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 74 | 0 |
| 2022050694-NFRA-Annual-Report | 19 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 47 | 0 |
| 2022050694-NFRA-Annual-Report | 20 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 31 | 0 |
| 2022050694-NFRA-Annual-Report | 21 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 64 | 0 |
| 2022050694-NFRA-Annual-Report | 22 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 58 | 0 |
| 2022050694-NFRA-Annual-Report | 23 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 118 | 0 |
| 2022050694-NFRA-Annual-Report | 24 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 76 | 0 |
| 2022050694-NFRA-Annual-Report | 25 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 6 | 0 |
| 2022050694-NFRA-Annual-Report | 26 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 5 | 0 |
| 2022050694-NFRA-Annual-Report | 27 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 78 | 0 |
| 2022050694-NFRA-Annual-Report | 28 | Blank or decorative | No manifest records | 0 |
| 2022050694-NFRA-Annual-Report | 29 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2022050694-NFRA-Annual-Report | 30 | Blank or decorative | No manifest records | 0 |
| 2022050694-NFRA-Annual-Report | 32 | Blank or decorative | No manifest records | 0 |
| 2022050694-NFRA-Annual-Report | 37 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 2 | 0 |
| 2022050694-NFRA-Annual-Report | 46 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 17 | 0 |
| 2022050694-NFRA-Annual-Report | 47 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2022050694-NFRA-Annual-Report | 48 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| 2022050694-NFRA-Annual-Report | 49 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 69 | 0 |
| 2022050694-NFRA-Annual-Report | 50 | Blank or decorative | No manifest records | 0 |
| 2022050694-NFRA-Annual-Report | 51 | Extraction gap (visual content) | No manifest records | 0 |
| National-Strategy-for-Artificial-Intelligence | 1 | Extraction gap (visual content) | No manifest records | 0 |
| National-Strategy-for-Artificial-Intelligence | 2 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| National-Strategy-for-Artificial-Intelligence | 4 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 35 | 0 |
| National-Strategy-for-Artificial-Intelligence | 10 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| National-Strategy-for-Artificial-Intelligence | 11 | Extraction gap (visual content) | No manifest records | 0 |
| National-Strategy-for-Artificial-Intelligence | 23 | Extraction gap (visual content) | No manifest records | 0 |
| National-Strategy-for-Artificial-Intelligence | 47 | Extraction gap (visual content) | No manifest records | 0 |
| National-Strategy-for-Artificial-Intelligence | 90 | Extraction gap (visual content) | No manifest records | 0 |
| National-Strategy-for-Artificial-Intelligence | 94 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |
| National-Strategy-for-Artificial-Intelligence | 95 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 2 | 0 |
| National-Strategy-for-Artificial-Intelligence | 96 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 6 | 0 |
| National-Strategy-for-Artificial-Intelligence | 97 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 18 | 0 |
| National-Strategy-for-Artificial-Intelligence | 98 | Unresolved evidence or insufficient context | `unresolved_canonical_evidence` × 3 | 0 |

Totals by classification are Unresolved evidence or insufficient context: 105, Extraction gap (visual content): 7, Blank or decorative: 6.

Eligible input count changed from 861 to 845. Eligible physical page coverage changed from 337/455 to 336/455.
Measured offline recovery spanned 18060 ms in total for the 13 PDFs. Traced preparation timings summed to 2148 ms. Timing baseline on equivalent hardware and settings was not collected.
Paid requests and tokens were zero. The frozen holdout made 19 local stub requests.

## Verification outcome

The independent recheck rendered all 455 original pages again and repeated the digest, ID, span, overlap, and relationship checks on 11,797 blocks, 814 narrative chunks, and 10,637 manifest records. It detected zero structural issues. The reviewed 1706 p4, 2304 p3 and 2412 p5 displayed expressions now have excluded inputs with null text. The run recorded 14 formula-structure exclusions and 38 undecodable-glyph exclusions across the corpus. 2212 Appendix D and E have the same canonical parent ID, `1158`, consistent with the source. Exclusion improves precision for the inspected failures while reducing eligible coverage. Full source-level accuracy remains unmeasured and the corpus verdict remains **FAIL**.

## Findings by pipeline layer

The independent report records the original source content, output and block identifiers. This follow-up distinguishes a corrected relationship, an exclusion, and evidence that still needs repair.

| Source findings | Responsible layer | Follow-up |
|---|---|---|
| 1706 p4 attention fraction, 2304 p3 summation and 2412 p5 double summation | Phase 1 numbered display recovery retains positioned glyphs without expression structure. Phase 2 previously serialized them as eligible formulas. | Raw displays remain inspectable with page, bounding box and glyph fragments, but are explicitly withheld as `formula_structure_unverified`. This does not recover the missing operators. Existing structured math remains eligible. |
| 2212 p6 private-use equation glyphs | The extractor supplied characters with no portable Unicode meanings, and canonical narrative passed them through. | Blocks containing private-use or replacement characters now carry `undecodable_source_glyphs` and remain available for inspection. The guard also handles older canonical artifacts. |
| 2212 Appendices D and E nested under Appendix C | Published heading levels were inherited from native extraction, and source-backed restoration bypassed blocks already tagged as headings. | Existing appendix headings whose full text agrees with positioned source text now use the same top-level appendix rule as recovered headings. |
| 1706 Attention Visualizations, 2304 §§1.1–1.2, 2412 Flash Attention Algorithm 1, 2501.05730 Abstract/Introduction, National Strategy Box 21, Newsletter NDAP | Phase 1 reading order and heading classification are incomplete. Phase 2 inherits the canonical order and section assignments. | Still open. These failures need source-region boundaries, heading style or independent reading-order evidence. |
| 1706 Tables 3 and 4, 2212 Appendix D and plot fragments, 2103/2203/2501.05730, SEC, CR640, NFRA and National Strategy tables | Native extraction trusts some malformed compound cells. Local text-layer extraction does not recover cell affiliation, units or grouped headers. | Still open. Source-grid reconstruction and validation against physical cells are needed before broader eligibility. |
| Figures and diagrams in 1706, 2304, 2103, 2203, 2212, 2412, 2501.05730, NFRA, National Strategy and Newsletter | Figure evidence is absent, unresolved or weakly associated. Some legacy generated descriptions also survive in repaired Markdown. | Still open. An excluded caption or generated description does not demonstrate recovery. Review deterministically available labels and region boundaries first. |
| 2304 LayerNorm, 2203 Eq. 22, 2501.05730 Eqs. 2–4, 2501.09166 retention, and 2412 Algorithm 1 | Native and local text extraction flatten layout, and some damaged symbols still look like valid Unicode. | Still open unless explicitly excluded by a glyph or display guard. Recover the original expression from the source or withhold the region after establishing its bounds. |
| 2304, 2212 and 2412 reference continuations and URLs, 2412 title spelling, and NFRA Hindi title | Phase 1 extraction fragments text spans or loses character information. | Still open. The document-title selection policy is unchanged. |
| CR640 and National Strategy covers and other visual-only pages | Local text-layer extraction produces no text for some visible page content. | The page inventory distinguishes visible gaps from low-variation pages. OCR can be qualified separately on the visible gaps after checking any available document metadata. |

No live OCR or vision work was performed. A separate approval is needed for any paid OCR or vision. Candidate scopes are the image-only substantive pages, unsupported diagram descriptions and formulas whose symbol encodings have no reliable local mapping. No embeddings or indexing were generated, and LAYA stayed off.

## Regression checks

The complete backend suite passed with 198 tests and one skip. The focused publication and semantic suite passed with 42 tests. Ruff reported the same nine existing diagnostics before and after across the changed Python files. The new regression tests cover appendix hierarchy, positioned-display exclusion, and invalid glyph exclusion. The open defects listed above still lack complete regression coverage.
