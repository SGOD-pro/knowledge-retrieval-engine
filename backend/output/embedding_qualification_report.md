# Chunk and embedding input qualification

**Verdict: BLOCKED for actual embedding generation.** Automated integrity checks passed for the available artifacts. Source spot checks found defects that can change retrieval results.

Revision: `bae15a2295899c350ad920f4eacdf4dad3f141f4`. No source or test implementation was changed. No paid extraction, embedding, or generative LLM calls were made.

## Backend regression

```text
........................................................................ [ 40%]
........................................................................ [ 80%]
...........................s......                                       [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/phase_one/test_upload_and_extractor.py:91: requires live AWS S3 and ODL Lambda
177 passed, 1 skipped in 87.31s (0:01:27)
```

## Reviewed documents

| Document | Canonical status | Prose | Table | Figure | Formula | Code | Schema | Excluded | Narrative coverage | Overlap | Max bytes | Build ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [1706.03762v7.pdf](1706.03762v7/chunk_review.md) | COMPLETE | 35 | 4 | 6 | 1 | 0 | 0 | 26 | 100.0% | 3.76% | 2,098 | 12.22 |
| [2304.10557v6.pdf](2304.10557v6/chunk_review.md) | PARTIAL | 28 | 0 | 7 | 0 | 0 | 0 | 16 | 100.0% | 4.53% | 2,203 | 9.55 |
| [2212.14776v3.pdf](2212.14776v3/chunk_review.md) | PARTIAL | 58 | 16 | 5 | 0 | 1 | 0 | 65 | 100.0% | 4.05% | 3,963 | 21.61 |
| [2412.20875v1.pdf](2412.20875v1/chunk_review.md) | PARTIAL | 33 | 9 | 4 | 0 | 0 | 0 | 185 | 100.0% | 6.74% | 3,282 | 14.69 |
| [MO_Post_2024_25.csv](MO_Post_2024_25/chunk_review.md) | COMPLETE | 0 | 0 | 0 | 0 | 0 | 1 | 0 | N/A | N/A | 146 | 0.24 |
| [Tirthdarshandata_0.csv](Tirthdarshandata_0/chunk_review.md) | COMPLETE | 0 | 0 | 0 | 0 | 0 | 1 | 0 | N/A | N/A | 277 | 0.11 |
| [machine-readable-business-employment-data-mar-2026-quarter.csv](machine-readable-business-employment-data-mar-2026-quarter/chunk_review.md) | COMPLETE | 0 | 0 | 0 | 0 | 0 | 1 | 0 | N/A | N/A | 426 | 27.17 |
| [rs_status_bill_passed_assent-1952-2016.csv](rs_status_bill_passed_assent-1952-2016/chunk_review.md) | COMPLETE | 0 | 0 | 0 | 0 | 0 | 1 | 0 | N/A | N/A | 398 | 0.83 |
| [sample.xlsx](sample/chunk_review.md) | COMPLETE | 0 | 0 | 0 | 0 | 0 | 10 | 0 | N/A | N/A | 76 | 0.29 |
| [survay.csv](survay/chunk_review.md) | COMPLETE | 0 | 0 | 0 | 0 | 0 | 1 | 0 | N/A | N/A | 320 | 54.87 |

222 eligible inputs and 292 excluded records. Exclusions include canonical containers and standalone captions as well as unresolved evidence.

## Automated validation

- Ten manifests were regenerated from canonical inputs and matched byte for byte on repeat. Three PDFs were recovered from tracked artifacts with upstream digest verification. The frozen holdout matched its archived checksum. Six schema manifests used the existing local CSV and Excel adapters.
- Eligible narrative spans cover all canonical eligible text in the four PDFs. Reassembled payloads match the canonical slices and heading paths. The review independently checked overlap against each Phase 2 chunk allowance.
- All eligible payloads fit their 4,096 UTF-8 byte budget and matched their recorded hashes. Actual Titan token counts remain unmeasured. Timing covers the builder and, for PDFs, artifact loading.
- No dangling output relationship IDs or eligibility leaks from blocks already marked unresolved or decorative were detected. Source spot checks did find figure material classified as verified narrative or table upstream.
- Serialized table row order, cell text, and merged cell attributes matched canonical rows. Header context was present when recorded. PDF source fidelity was spot checked, with results in the individual reports.

### Heuristic flags

| Flag | Inputs |
|---|---:|
| source_paragraph_ends_without_sentence_punctuation | 41 |
| starts_inside_sentence_boundary_candidate | 39 |
| less_than_100_new_narrative_bytes | 19 |
| tiny_body_under_120_bytes | 19 |
| figure_has_no_canonical_caption | 14 |
| figure_has_no_asset_locator | 4 |
| duplicate_normalized_narrative_body | 3 |
| formula_has_no_explicit_surrounding_prose | 1 |

### Exclusion reasons

| Reason | Records |
|---|---:|
| source_figure_component | 122 |
| canonical_container | 88 |
| standalone_caption | 59 |
| unresolved_canonical_evidence | 19 |
| source_list_consumed_by_repair | 2 |
| grouped_source_fragment | 1 |
| unsupported_evidence_type | 1 |

## Confirmed semantic defects

- Three PDFs use an arXiv identifier as the document title.
- The interpretability paper publishes three identical heatmap axis sequences as eligible prose. It also publishes a heatmap fragment as table evidence and links three main text or appendix references to the wrong figure.
- Two papers retain figure descriptions that contradict the source diagrams. Caption bindings are missing on several eligible figure records.
- The frozen holdout flattens appendix headings into prose. Some eligible inputs in all four PDFs start mid-sentence or depend on their neighbors. The 19 small narrative bodies are review candidates, including confirmed heatmap fragments.
- The one typed formula keeps the source expressions but has only heading context. Numbered formulas confirmed on sampled pages do not all have typed inputs. Excel spot checks found numeric first-row values assigned as column names.

## Unavailable canonical PDF artifacts

| PDF | Available evidence |
|---|---|
| [2103.16775v1.pdf](2103.16775v1/chunk_review.md) | PDF only |
| [2203.14263v1.pdf](2203.14263v1/chunk_review.md) | PDF only |
| [2501.05730v1.pdf](2501.05730v1/chunk_review.md) | PDF only |
| [2501.09166v1.pdf](2501.09166v1/chunk_review.md) | Markdown and telemetry only |
| [SEC-Form-10Q.pdf](SEC-Form-10Q/chunk_review.md) | Markdown and telemetry only |
| [CR640_20026D3C6848957549C28BC67D580FE05683.pdf](CR640_20026D3C6848957549C28BC67D580FE05683/chunk_review.md) | PDF only |
| [2022050694-NFRA-Annual-Report.pdf](2022050694-NFRA-Annual-Report/chunk_review.md) | PDF only |
| [National-Strategy-for-Artificial-Intelligence.pdf](National-Strategy-for-Artificial-Intelligence/chunk_review.md) | PDF only |
| [Newsletter-NITI-SandhanOct-25.pdf](Newsletter-NITI-SandhanOct-25/chunk_review.md) | Markdown and telemetry only |

For these nine PDFs, the review records the missing artifact and has no embedding input manifest. Approval is required before actual embedding generation.
