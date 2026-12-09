# Independent PDF evidence verification — 2026-12-09

Evidence audited at `ac9c5917455ea3840b1732683f1635e8f257d008` on `rebuild`. **Corpus verdict: FAIL. Hold bounded Titan qualification for manual approval.** Some eligible inputs corrupt mathematical notation or lack source context. Many tables and figures survive only as fragments or disappear before embedding preparation.

## Coverage and method

Opened all 13 local original PDFs, extracted the physical page inventory and layout text with Poppler, and rendered all 455 pages. Visually compared selected complex pages from every PDF to the corresponding content and provenance in `repaired.md`, `blocks.json`, `chunked.json` and `embedding_inputs.json`. The page numbers below are one-based PDF page numbers. Previous qualification verdicts were excluded from the determination.

Automated structural checks passed across 11,797 canonical blocks, 816 narrative chunks and 10,624 manifest rows. These checks covered actual PDF and artifact digests, block inventories, unique IDs, reference targets, caption page agreement, chunk spans and budget bounds, eligible content hashes, exact narrative reconstruction, measured overlap and section alignment, and complete source-character coverage of admitted canonical narrative. There were 861 eligible inputs and 9,763 excluded rows. These checks cannot validate whether admitted text faithfully represents the original or whether a valid reference points to the intended evidence.

- **Original PDF coverage:** 455 physical pages, 442 represented by canonical blocks, 337 referenced by eligible embedding inputs. The 13 absent canonical pages have no extractable layout text. This includes substantive visual material such as the National Strategy cover and decorative material such as NFRA p51.
- **Eligible canonical narrative coverage:** Every character of every admitted canonical narrative block appears in eligible spans. All observed overlap fits the recorded budgets and the checked section boundaries. Semantic sentence boundaries, paragraph order and original-source omissions were checked on selected pages only.
- A page counted as eligible can still lack most of its source evidence. Page coverage counts each physical page once, even if the eligible input represents only one fragment.

## Verdict by document and evidence type

**F** = FAIL, a confirmed source discrepancy or omission. **U** = UNVERIFIED at the evidence-type level, including where the sample did not establish applicability. **P** = PASS for the identified scope only. Structural and canonical span/overlap checks are **P** for every row. Narrative includes completeness and reading order. Figures includes captions and descriptions. Source includes content-to-page and relationship accuracy at the semantic level.

| PDF | Blocks pages / original | Eligible pages / original | Narrative | Tables | Figures | Math | Source |
|---|---:|---:|---|---|---|---|---|
| 1706.03762v7 | 15/15 | 12/15 | F | F | F | F | F |
| 2304.10557v6 | 10/10 | 10/10 | F | U | F | F | F |
| 2103.16775v1 | 66/66 | 52/66 | U | F | F | U | F |
| 2203.14263v1 | 20/20 | 15/20 | U | F | F | F | F |
| 2212.14776v3 | 24/24 | 24/24 | F | F | F | F | F |
| 2412.20875v1 | 22/22 | 22/22 | F | U | F | F | F |
| 2501.05730v1 | 10/10 | 10/10 | F | F | F | F | F |
| 2501.09166v1 | 13/13 | 10/13 | F | U | U | F | U |
| SEC-Form-10Q | 32/32 | 24/32 | U | F | U | F | F |
| CR640_20026D3C6848957549C28BC67D580FE05683 | 69/70 | 36/70 | F | F | U | U | F |
| 2022050694-NFRA-Annual-Report | 44/51 | 13/51 | F | F | F | U | F |
| National-Strategy-for-Artificial-Intelligence | 109/114 | 101/114 | F | F | F | U | F |
| Newsletter-NITI-SandhanOct-25 | 8/8 | 8/8 | F | U | F | U | F |

## Confirmed defects

High means eligible evidence is materially misleading, or substantive source evidence is unavailable with intact relationships. Medium means context or text is degraded without an independently demonstrated wrong result.

| Document, PDF page | Block or anchor | Expected from original | Actual downstream evidence | Severity |
|---|---|---|---|---|
| 1706 p4 | `display-4-1-47402` | Scaled dot-product attention uses QKᵀ divided by √dₖ inside softmax | Eligible visual layout text drops the fraction bar and fails to preserve the division | High |
| 2304 p3 | `display-3-1-17896` | Indexed summation with Σ and sub/superscript bindings | Eligible display has X in place of Σ and displaced indices | High |
| 2103 p13 | `local-13-17-1`, `local-13-14-1`, `local-13-15-1` | Figures 7–9 retain examples with their graphics and captions | Graphics absent, Fig. 9 caption excluded, and example words detached and duplicated | High |
| 2103 p23 | Table 1 | Task-to-reference rows | Task and reference columns detached with no typed table input | High |
| 2203 p4 | `local-4-23-1`, `local-4-24-2` onward | Fig. 3 taxonomy edges and Table 1 symbol-definition pairs | Excluded caption, absent taxonomy relationships and detached definitions | High |
| 2203 p9 | `local-9-25-1`, `local-9-30-1`, `local-9-11-1` | Table 2 score and parameter rows, plus Eq. 22 with Σ | Three score expressions grouped independently of row labels, and equation rendered with X | High |
| 2501.05730 pp3, 6–7 | `local-3-4-2`, `local-3-5-1`, `local-3-16-1`, `local-6-24-1`–`local-6-27-1`, `local-7-34-1` | Fig. 1 and Eqs. 2–4, Table 3 EA-6 row 0.973/0.904/0.533/0.847, Table 4 grouped header and Fig. 4 plots | Figures absent, equations read as fragments such as P L and X, values separated by column, header flattened and Fig. 4 caption excluded | High |
| 2501.09166 p8 | `local-8-2-1`, `local-8-13-1` | Matrix M with superscript l+1 and its explanatory sentence | Matrix notation corrupt in blocks and eligible narrative input with ID prefix `a581f5fea3`. Source equation absent from eligible evidence | High |
| SEC pp5, 10 | `local-5-3-1`, `local-5-6-1`, `local-10-17-2`, `local-10-25-1` | Financial rows preserve period and headings. EPS denominator 14,714,676 retains its label | Income heading merged with row label, 29,789 isolated, EPS denominator detached. Both pages have zero eligible inputs | High |
| CR640 pp56, 68 | `local-56-3-2`–`local-56-8-1`, `local-68-17-1`, `local-68-53-1` | Office-to-comment mapping and Annexure III row linking Marine Products to Quarterly, Kochi and scope of “May be discontinued” | Detached cells and “Maybe” in the extracted comment. No eligible inputs on either page | High |
| NFRA p1 | `local-1-1-1` | Hindi title वार्षिक रिपोर्ट | Rendered in repaired text as व ा षक रपोट. No eligible input on p1 | Medium |
| NFRA pp37, 46, 49 | `local-37-1-1`, `local-46-15-1`, `local-49-2-1`, `local-49-7-1`–`local-49-9-1` | Meeting and training images with captions, plus Budget/Revised/Expenditure columns with totals 338000/237300/228246 in Rs. thousands | Screenshots missing, captions excluded, budget header merged and totals detached. No typed budget evidence | High |
| National Strategy p1 | No block | Visual title, tagline and date | No canonical or eligible record for the cover | Medium |
| National Strategy pp13, 42 | `local-13-2-1`, `local-13-5-1`, `local-42-2-1` | Diagrams and Fig. 16 series, including 2030 total 14,658 | Caption fragments survive, diagrams and chart data omitted, Fig. 16 caption excluded | High |
| National Strategy pp110–112 | `local-110-2-1`, `local-111-21-1`, `local-112-2-1`, `local-112-12-1` | Box 21 heading tied to content and continuation, and dataset rows preserve their relationships | Eligible box chunk `chunk-73d1a22d66d616cfe5c4d114` loses heading and continuation. Dataset cells are detached and excluded | High |
| Newsletter pp3, 5, 8 | `local-3-4-1`; no source blocks for several visuals | Trade chart 6.98% total, 6.63% export, 7.29% import, other charts, two maps and closing infographic | Trade caption excluded, chart evidence and visual content omitted | High |

| 1706 p4 | images `119`, `118` | Fig. 2 left is MatMul → Scale → optional Mask → SoftMax → MatMul. Right is projected V/K/Q → parallel attention → Concat → Linear | Repaired figure descriptions present incorrect operation order | High |
| 1706 pp9–10 | `228`, `237` | Table 3 rows and Table 4 comparison columns retain labels | Rows and columns collapse in eligible table inputs | High |
| 2304 pp2, 4 | `blk-8`, `blk-15`; Eq. 5 | Subsections 1.1/1.2 govern their prose. Eq. 5 preserves fractions | Headings become list items and disappear from heading paths. Formula input loses fraction structure | High |
| 2212 pp6, 19 | `chunk-5ce1040ecc339b67d2cb4dbb`, `1525`, `1527`, `1529`, `1531` | FCAM equation with summation and Appendix D Table 1 with typed rows | Equation becomes private-use glyph fragments in eligible narrative. Table values survive as flattened eligible prose | High |
| 2412 pp5, 19 | `display-5-4-26699`, `blk-376` | Eq. 4 has two summations. Algorithm 1 preserves its summation and appendix context | Eligible formula uses X twice. Algorithm loses Σ and enters eligible narrative with the A.10 Model Throughput heading path | High |
| 2501.05730 p1 | `local-1-4-1`, `chunk-03591452c125df6c5657f106` | “capture long-range dependencies…” continues the Introduction across columns | Moved directly under Abstract before the abstract text and becomes the first eligible chunk without a heading path | High |
| CR640 p1 | No block | Legible image-only title and June 2002 date | Publication flags missing text layer and canonical artifact flags missing p1. Repaired text starts at p2 | High |
| National Strategy p111 | `local-111-2-1`, `local-111-3-1`, `local-111-4-1`, `local-111-4-2` | ImageNet sidebar remains separate from data-access bullets and “Corporate data sharing” follows its label | Eligible chunk `chunk-0bb4dcfdcab6c4631984cea5` joins sidebar to unrelated heading. Another starts “good. For example…” after excluding the label | High |
| Newsletter p5 | `local-5-2-1`, `chunk-3b9c34c378aac2aef3ff776a` | NDAP heading accompanies its prose | Prose eligible, heading excluded and heading path empty | Medium |

| 1706 pp13–15 | No heading block; attention figure records | Attention Visualizations is its own source section | Heading absent and figures assigned to References in metadata | High |
| 2304 p3 | image `90` | Fig. 3 shows Y[d,n] as the dot product of a row of X and a column of A | Repaired description instead says Y is multiplied by d and added to X to produce A. Figure input is excluded | High |
| 2304 pp5, 9–10 | `155`–`156`, `211`, `216`, `218` | LayerNorm root and fraction, intact reference URLs and entry continuity | Formula structure lost in eligible narrative. Dosovitskiy and Vaswani URLs acquire spaces, and the latter reference is split | High |
| 2212 pp3, 7, 13 | `1259`, `1265`, `1448`, `blk-253`; Fig. 1 | Fig. 1 dog panels, Fig. 2 plot evidence, intact reference continuation and URL | Fig. 1 unresolved and excluded, Fig. 2 fragments represented as tables, and reference venue continuation becomes a bullet with a broken arXiv URL | High |
| 2412 pp1, 8, 11 | `93`, `figure-blk-168`, `299`, `70`, `blk-211`, `blk-213`, `305` | Title retains Mixture-of-Depths, Fig. 5 depicts bird masking, and references retain venue and URL | All input titles inherit missing hyphen, figure unresolved and excluded, Carion venue tails become bullets and OpenReview URL breaks | Medium |

## Inspected scope

Detailed visual source checks included at least the pages cited in the findings. Additional controls included SEC p17 tariff narrative, which survived in two eligible chunks, NFRA p51, National Strategy pp94 and 114, and Newsletter p1. All 71 pages of 1706, 2304, 2212 and 2412 received a visual source pass, with detailed artifact comparisons on selected pages. Full contact sheets were examined for 2501.09166 and CR640. Remaining pages were rendered and included in automated coverage checks. Positive sampled checks included 1706 p6 sinusoidal formula and Table 1, p8 BLEU table, 2212 pp4, 11 and 22 table rows, and 2412 pp6 and 22 table rows, p2 routing diagram labels and p21 figure panel descriptions. Any unsampled evidence, including exhaustive figure-description accuracy, reading order and every table cell, remains unverified.

No implementation changes, embeddings, paid model calls or LAYA activity occurred during verification. CSV and Excel were outside scope. Full cell-by-cell, sentence-by-sentence and image-by-image semantic verification remains open.
