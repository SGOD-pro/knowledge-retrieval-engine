# Phase 1 PDF generalization qualification

Baseline `7c7ccce` · 2026-12-12 · LAYA off · No paid calls

## Source-grounded fixes

| Gap at baseline | Change and regression evidence |
|---|---|
| An empty one-cell block could be excluded solely because it was small and far enough right. | Require a closed, unfilled square from the PDF drawing operators, neighboring terminal prose, a same-column proof opener and a relative text-size and column-edge match. The check runs in extraction repair and canonical replay. Left-column marks qualify. Empty tables without matching geometry and proof context remain unresolved. [Proof classification](../../backend/src/phase1/publication/source_proofs.py), [role tests](../../backend/tests/phase_one/test_source_roles.py) |
| Exact positioned text alone could make an ODL subtitle a panel heading. | Require same-page child ownership and geometric containment in an explicit panel or independently source-matched numbered box. Generic text groups alone preserve the subtitle as a heading candidate. Matching source captions and scalar labels retain their existing classifications. [Section roles](../../backend/src/phase1/publication/source_sections.py), [role tests](../../backend/tests/phase_one/test_source_roles.py) |
| Numbered displays discovered during publication could be absent from the model preflight. A damaged native formula could also block recovery. | Discover the full display before dispatch. Remove duplicate work only when every affected source component belongs to the same independently verified display. Report unsupported spatial math as unresolved before spending on it. [Reconciliation](../../backend/src/phase1/repair/reconcile.py), [display recovery](../../backend/src/phase1/publication/source_displays.py), [pre-dispatch tests](../../backend/tests/phase_one/test_repair_predispatch.py) |
| Figure reconciliation could mark a figure handled before reporting that its signed ticks were ambiguous. | Create a localized independent-review target before dispatch and keep it visible in the repair report. A generic vision description cannot establish tick signs, so the target does not trigger that call or qualify the figure for admission. [Reconciliation](../../backend/src/phase1/repair/reconcile.py), [target reporting](../../backend/src/phase1/repair/report.py), [axis test](../../backend/tests/phase_one/test_deterministic_repair.py) |
| PDF coordinates were normalized against CropBox but rasterized against MediaBox. Page fallbacks could be confused with a source crop and older verification metadata could be reused with changed description text. | Rasterize the same CropBox, bind actual provider image bytes to figure/page/bounds/source and independently attest the description digest. A full-page fallback, external asset, changed description, wrong page or mismatched crop cannot pass source-crop verification. The historical manual transcriptions remain in the offline replay fixture. [Rendering](../../backend/src/phase1/repair/vision/rendering.py), [description application](../../backend/src/phase1/repair/vision/apply_descriptions.py), [publication gate](../../backend/src/phase1/publication/coverage.py), [provenance tests](../../backend/tests/phase_one/test_visual_provenance.py) |

The prior closure archive contains original PDF bytes, native ODL elements and repaired Markdown. A deterministic replay used those saved elements and repaired Markdown because the archive does not contain raw ODL Markdown. Source digests matched. In the DPO case all five historical proof marks still classified as decorations (page 6 ID 303, page 17 ID 871, page 18 IDs 913 and 930, page 19 ID 963). The same archive produced 18 numbered display candidates before dispatch, up from zero at the baseline stage. The candidates still required independent evidence for their mathematical structure. All three archived documents remained `PARTIAL`. This replay cannot estimate provider changes or closure of the original 86 items.

## Frozen four-document holdout

The [source manifest](2026-12-12-phase1-generalization-holdout.json) was finalized after examining the publisher pages and before running KRE. Manifest SHA-256 is `18b5bec46b249405e4c7958ee5d84a68714cd0fb3040e38679d365fe329268fb`. No source digest matched the 18 available previously processed or checked-in PDFs screened or the prior tracked qualification manifests. The regression fixes were checked on synthetic or archived cases.

The local run verifies the manifest hash and PDF hashes, runs `extract_positioned_pdf`, grounds the canonical publication against the same PDF, publishes `chunked.json` via `_publish_artifacts`, and validates it via `load_embedding_inputs`. A repeat run reproduced all 16 output files byte for byte. Raw files, rendered source pages, local outputs and replay logs are retained under `/tmp/kre-phase1-generalization-7c7ccce/`. All 75 physical pages were accounted for. Eligibility is the offline artifact state before manual approval, payload execution or indexing.

| Source | Pages | Raw blocks | Grounded blocks | Unresolved records | Chunk/eligible | Excluded inputs | Local elapsed (ms) | Status |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| arXiv diffusion paper | 25 | 389 | 409 | 277 | 38 | 291 | 1,559 | PARTIAL |
| FDIC opening statement | 21 | 497 | 497 | 487 | 11 | 486 | 610 | PARTIAL |
| Library of Congress facsimile | 2 | 6 | 6 | 7 | 0 | 6 | 61 | PARTIAL |
| IRS tax tables | 27 | 6,843 | 6,843 | 6,812 | 27 | 6,811 | 3,000 | PARTIAL |

None of the eight frozen targets was admitted as the requested structured evidence. The arXiv output withheld formula (7) as unverified and did not bind formula (5) as a complete display. FDIC Chart 7 had no eligible chart description; none of its tick labels became document headings. The facsimile produced digital footer fragments and no handwritten transcription. The IRS text layer preserved fragments but neither the main table continuation nor the sample row qualified as a verified grid. Its example prose retains the documented joint-filer number separately. Unresolved record counts include fragments and are not counts of unique source elements. These results establish the fallback baseline before native ODL and do not qualify any frozen target live.

## Offline regression

The full backend suite passed 382 tests with one live AWS test skipped in 211.53 seconds.

The existing 22-page structural replay passed 15 of 15 source checks, including nine table grids, with zero narrative contamination and zero live requests. The historical fixture used 19 stubbed requests and kept other unresolved evidence explicit.

Run from `backend/`.

```bash
AWS_EC2_METADATA_DISABLED=true LAYA_ENABLED=false PHASE1_LIVE_TEST=0 \
  .venv/bin/python -m pytest -q --tb=short
```

## Live preflight

**Proposed total ceiling is $0.179. Execution requires explicit approval.** The amounts below are stage limits and cannot be transferred. Current figures are planning estimates against the historical Mumbai configuration and repo rate card. Recheck live deployment dimensions, billable duration, storage and rate card before submitting work. Stop if any applicable rate or provider bound is unknown or above the modeled rate. [Lambda pricing](https://aws.amazon.com/lambda/pricing/) · [Bedrock pricing](https://aws.amazon.com/bedrock/pricing/) · [Titan V2 cost example](https://docs.aws.amazon.com/solutions/latest/generative-ai-application-builder-on-aws/cost.html)

| Stage | Bound | Estimated maximum from modeled usage | Stage ceiling |
|---|---|---:|---:|
| Native ODL extraction | Four synchronous one-document Lambda attempts, x86, 3,008 MiB, 600 s per invocation. $0.000020 per GB-s planning rate. Track S3 and CloudWatch as deployment overhead, with at most $0.009 reserved for both and no repeated Lambda invocation. | $0.141 Lambda + $0.009 overhead | $0.150 |
| Selective repair | 16 provider attempts, at most 12 image requests, 64,000 reserved input tokens including images, and 8,000 reserved output tokens. Use the Nova Lite upper rate for Lite and Micro. | $0.00576 at $0.06/$0.24 per million input/output tokens | $0.010 |
| Independent verification | Optional, 8 provider attempts and at most 8 image requests. Separate ledger with 32,000 input and 4,000 output tokens. Use a verification capability only where it can establish the existing criteria independently. Human inspection uses no provider budget. | $0.00288 at the same Nova ceiling rates | $0.005 |
| Embeddings | At most 400 approved Titan V2 attempts and at most 600,000 input tokens total. Set the Titan retry limit to one attempt per candidate. No paid query embeddings are included. | $0.012 at $0.02 per million input tokens | $0.014 |

1. Recheck all four SHA-256 digests and freeze the exact KRE commit and runtime. In `ap-south-1`, pin the resolved native ODL Lambda function version/configuration, document S3 prefix, `hybrid=true`, `save_images=false`, LAYA off, and a client read timeout of at least 600 seconds plus network margin. Inspect the actual serialized `extract_pdf` request with the presigned URL redacted. Reserve the full per-invocation timeout first. Keep each raw response and measure latency, physical page coverage and selected target evidence.
2. Run deterministic repair from retained ODL and exact local PDF bytes. Review the pre-dispatch plan for display, ambiguous axis and crop provenance targets. If model repair is justified, pin `apac.amazon.nova-lite-v1:0` and `apac.amazon.nova-micro-v1:0`, use one process-wide `UsageLedger` across the four jobs and reserve before every Bedrock attempt, including application retries. Retain crop and description digests, provider payload metadata, confirmed/reserved/uncertain usage, output and target outcomes. Do not automatically rerun a timed-out job.
3. Compare the offline, native and repaired stages to the frozen pages. Record per-target state, counts by kind, source coverage, exclusions, elapsed time and charges. Require source-based corroboration for axis signs and description content. Leave ambiguous math, pixels, OCR and joins unresolved. Stop on source identity mismatch, missing usage, meter overrun, or budget interruption. Uncertain attempts consume their full reservation.
4. Freeze the manually approved manifest and payload digests before any embeddings. Use `amazon.titan-embed-text-v2:0` in Mumbai with 1,024 normalized dimensions and a shared cap. If limits prevent full coverage, log deferred targets and keep qualification partial. Report typed readiness separately from vector generation. Retrieval and LAYA stay outside this live qualification.

The proposed ceiling is a preflight estimate. Live provider configuration, billed cost, OCR quality, native table reconstruction and chart sign fidelity remain pending. Glyph-only proof marks and unlabelled panels can remain unresolved when the source does not provide the evidence this change requires. Legacy visual attestations without the required identity fields must be reverified against their source crops.
