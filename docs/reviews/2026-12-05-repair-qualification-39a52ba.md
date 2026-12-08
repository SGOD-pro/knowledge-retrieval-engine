# PDF repair qualification for 39a52ba

**Overall verdict: BLOCKED.** The fresh live run passed 17 of 19 source checks. Two figure descriptions omit visible details, and eight figures retain readable numeric labels as unresolved. The structural integrity checks passed, and the fixed contamination scorer found zero contaminated narrative chunks.

| Gate | Verdict | Evidence |
| --- | --- | --- |
| Source fidelity | **BLOCKED** | Live and replay each scored 17/19 (89.5%). Both missed the visual details on pages 14 and 15 of `1706.03762v7`. |
| Repair integrity | **PASS** | All 18 structural checks passed in each scored arm. Live had zero publication conflicts, missing pages, invalid structural references, or unrepresented native source IDs. Unverified ticks stayed explicitly unresolved. |
| Live performance | **PASS** | The provider run completed for all three papers with 17 successful Bedrock calls, complete token usage, $0.00178248 in metered model cost, and 35.543 s of summed Phase 1 wall time. This verdict covers completion and measurement. The qualification supplied no latency or cost threshold. |
| Chunking readiness | **BLOCKED** | The live and replay arms both scored 0/111 contaminated narrative chunks. The Phase 2 output still carries 16 unresolved records for eight plots with recoverable labels, and the upstream visual descriptions still fail two checks. The narrative contamination gate passed for the fixed corpus. |

Repository `SGOD-pro/knowledge-retrieval-engine`, branch `rebuild`, pinned commit `39a52bafd134230c38eeb4193d9d6d63d4052938`. This report qualifies that commit. The prior review's A/B/C measurements and the archived `254918a` control apply to earlier runs. The new run used the pinned scorer and byte identical ODL snapshots. The scorer verifies each snapshot and original PDF SHA-256 and checks that each arm's raw Markdown matches the snapshot. [Environment and hashes](../../backend/reports/repair-qualification-39a52ba/logs/environment.txt) · [Pinned scorer](../../backend/scripts/repair_integrity_benchmark.py)

## All 19 source checks

Each row below is the result of the pinned scorer against that arm's published Markdown and canonical JSON. The three visual description rows were also checked against rendered PDF pages. [Deterministic and replay scores](../../backend/reports/repair-qualification-39a52ba/replay-metrics.json) · [Live scores](../../backend/reports/repair-qualification-39a52ba/live-network-retry-metrics.json)

| # | Paper | Check | Deterministic | Replay | Live |
| ---: | --- | --- | --- | --- | --- |
| 1 | 1706.03762v7 | Page 6 exact positional encoding equation pair | Pass | Pass | Pass |
| 2 | 1706.03762v7 | `table-170` entire grid | Pass | Pass | Pass |
| 3 | 1706.03762v7 | `table-234` entire grid | Pass | Pass | Pass |
| 4 | 1706.03762v7 | Separate heading and prose for “5 Training” | Pass | Pass | Pass |
| 5 | 1706.03762v7 | Separate heading and prose for “5.4 Regularization” | Pass | Pass | Pass |
| 6 | 1706.03762v7 | Page 13 links “making” with “more difficult” | Fail | Pass | Pass |
| 7 | 1706.03762v7 | Page 14 describes both panels and the attention from “its” to “Law” or “application” | Fail | Fail | Fail |
| 8 | 1706.03762v7 | Page 15 identifies the green and red attention panels | Fail | Fail | Fail |
| 9 | 2212.14776v3 | Page 11 entire table grid | Pass | Pass | Pass |
| 10 | 2212.14776v3 | Page 22 entire table grid | Pass | Pass | Pass |
| 11 | 2212.14776v3 | Page 23 entire table grid | Pass | Pass | Pass |
| 12 | 2212.14776v3 | Page 24 entire table grid | Pass | Pass | Pass |
| 13 | 2212.14776v3 | Page 5 Algorithm 1 layout and inequality | Pass | Pass | Pass |
| 14 | 2212.14776v3 | Pages 5 and 6 preserve the same source paragraph | Pass | Pass | Pass |
| 15 | 2212.14776v3 | Page 8 attaches the named axes | Pass | Pass | Pass |
| 16 | 2212.14776v3 | Page 9 attaches the named axes | Pass | Pass | Pass |
| 17 | 2212.14776v3 | Page 18 reconstructs the source diagram | Pass | Pass | Pass |
| 18 | 2304.10557v6 | Page 2 Figure 1 caption stays outside heading and list markup | Pass | Pass | Pass |
| 19 | 2304.10557v6 | Page 2 Figure 2 caption stays outside heading and list markup | Pass | Pass | Pass |
| | | **Total** | **16/19 (84.2%)** | **17/19 (89.5%)** | **17/19 (89.5%)** |

The deterministic run lacks the three scored descriptions. On page 14, both provider backed and replay descriptions identify the panels and “its” but omit its visible links to “Law” and “application.” On page 15, both descriptions discuss attention patterns and omit the green upper panel and red lower panel. The runtime reports `COMPLETE` for the live `1706.03762v7` document with zero unresolved records. The two observed fidelity failures are therefore additional to the runtime list. The named axis checks on pages 8 and 9 cover X1 and X2. Numeric tick fidelity is assessed below. [Page 13 render](../../backend/reports/repair-qualification-39a52ba/visual/1706-13.png) · [Page 14 render](../../backend/reports/repair-qualification-39a52ba/visual/1706-14.png) · [Page 15 render](../../backend/reports/repair-qualification-39a52ba/visual/1706-15.png) · [Live descriptions](../../backend/reports/repair-qualification-39a52ba/live-network-retry/1706.03762v7/index-input.json) · [Replay descriptions](../../backend/reports/repair-qualification-39a52ba/replay/1706.03762v7/index-input.json)

## Original PDF inspection of all 16 unresolved entries

All 16 entries occurred in `2212.14776v3` in both live and replay. Phase 1 emits eight `image` issues with `axis-*` target IDs. Phase 2 carries those issues forward and adds eight `figure` issues for the corresponding unresolved block IDs. The scorer counts both IDs. Each table row accounts for both records and gives their shared verdict. All eight figures were inspected using their physical PDF page, including the position and sign of the flagged labels. [Original PDF](../../data/academic_research/set_aside/2212.14776v3.pdf) · [Live Phase 1 issues](../../backend/reports/repair-qualification-39a52ba/live-network-retry/2212.14776v3/index-input.json) · [Live Phase 2 issues](../../backend/reports/repair-qualification-39a52ba/live-network-retry/2212.14776v3/scored-chunked.json) · [Replay Phase 2 issues](../../backend/reports/repair-qualification-39a52ba/replay/2212.14776v3/scored-chunked.json)

| PDF page | Phase 1 image record | Phase 2 figure record | What the PDF shows | Verdict for both records |
| ---: | --- | --- | --- | --- |
| 7 | `axis-1252` | `1252` | Readable axes and color scale. Unsigned extracted glyphs include values rendered as −6, −4, −2, −4.7 and −9.4. [Render](../../backend/reports/repair-qualification-39a52ba/visual/2212-p07-1252.png) | Remaining repair defect. |
| 8 | `axis-1285` | `1285` | The right panel renders X1 ticks −4, 0, 8 and X2 ticks −8, 0, 4. Both flagged minus signs are visible. [Render](../../backend/reports/repair-qualification-39a52ba/visual/2212-p08-1285.png) | Remaining repair defect. |
| 9 | `axis-1305` | `1305` | The right panel renders X2 ticks −2, 4, 8 and X1 ticks 1.4, 1.8, 2.2. The extracted `2` has a visible minus sign. [Render](../../backend/reports/repair-qualification-39a52ba/visual/2212-p09-1305.png) | Remaining repair defect. |
| 10 | `axis-1357` | `1357` | All three panels show legible 0, 50, 100 ticks for data percentage and epoch count. The flagged 50 and 100 labels are positive. [Render](../../backend/reports/repair-qualification-39a52ba/visual/2212-p10-1357.png) | Remaining repair defect. |
| 12 | `axis-1409` | `1409` | The percentage ticks run from 0 to 100 in steps of 20. The threshold ticks run from 0.0 to 1.0 in steps of 0.2. The flagged numbers are positive. [Render](../../backend/reports/repair-qualification-39a52ba/visual/2212-p12-1409.png) | Remaining repair defect. |
| 17 | `axis-114` | `114` | Both panels' horizontal axes show −1, 1, 3, as does the right panel's vertical axis. The flagged `1` glyphs include signed and unsigned labels that are distinct by position. [Render](../../backend/reports/repair-qualification-39a52ba/visual/2212-p17-114.png) | Remaining repair defect. |
| 19 | `axis-1535` | `1535` | Scatter axes show X1 ticks 3, 6, 8 and X2 ticks 2, 4, 7. The mosaic labels are 1, 2, 11, 12, 17, 18. The labels are legible and positive. [Render](../../backend/reports/repair-qualification-39a52ba/visual/2212-p19-1535.png) | Remaining repair defect. |
| 20 | `axis-75` | `75` | The percentage ticks run from 0 to 100 in steps of 20. The threshold ticks run from 0.0 to 1.0 in steps of 0.2. The flagged numbers are positive. [Render](../../backend/reports/repair-qualification-39a52ba/visual/2212-p20-75.png) | Remaining repair defect. |

The audit found **eight distinct remaining repair defects across 16 records and zero genuinely ambiguous visual values**. The repair identifies the span and preserves uncertainty when text alone cannot establish the sign. The original renders resolve that uncertainty. The audit records those readings separately and leaves the scored publication intact.

## Fresh live hybrid benchmark

Each paper ran in a fresh process using the stock `PDFRepair` path with neither deterministic mode nor replay injection enabled. The retry used network access after the sandboxed attempt could not connect to Bedrock. The production path reused frozen extraction data and loaded figure assets where needed. No new extraction or upload was performed. [Live scores and timings](../../backend/reports/repair-qualification-39a52ba/live-network-retry-metrics.json) · [1706 call records](../../backend/reports/repair-qualification-39a52ba/live-network-retry/1706.03762v7/telemetry.json) · [2212 call records](../../backend/reports/repair-qualification-39a52ba/live-network-retry/2212.14776v3/telemetry.json) · [2304 call records](../../backend/reports/repair-qualification-39a52ba/live-network-retry/2304.10557v6/telemetry.json)

| Paper | Repair / vision calls | Input / output tokens | Model cost (USD) | Model stage (s) | Phase 1 wall (s) | Phase 2 (ms) | Contaminated / narrative chunks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1706.03762v7 | 1 / 6 | 15,219 / 940 | $0.00106344 | 14.516 | 18.324 | 8.5 | 0 / 35 |
| 2212.14776v3 | 1 / 1 | 1,564 / 175 | $0.00009962 | 7.549 | 12.735 | 15.5 | 0 / 48 |
| 2304.10557v6 | 1 / 7 | 8,238 / 664 | $0.00061942 | 4.067 | 4.484 | 8.6 | 0 / 28 |
| **Total** | **3 / 14** | **25,021 / 1,779** | **$0.00178248** | **26.132** | **35.543** | **32.6** | **0 / 111** |

Bedrock returned usage for all 17 invocations. Telemetry recorded three Nova Micro heading calls, eleven Nova Lite image calls and three Nova Lite image backed fragment batch calls. All succeeded, with zero repair layer retries. Per invocation latency ranged from 0.856 to 7.173 s, with a median of 1.352 s. The model stage includes parallel requests and image retrieval. The timing totals sum the three per paper measurements. Cost uses actual provider token counts and the repository's dated Bedrock rate card. It is a metered model cost estimate. The run has no ODL or storage cost measurement and no AWS invoice reconciliation. [Rate card](https://github.com/souvik-dev07/knowledge-retrieval-engine/blob/39a52bafd134230c38eeb4193d9d6d63d4052938/backend/src/phase1/pricing.py)

The sandboxed attempt had six failed Bedrock invocations with endpoint connection errors and no provider usage. Its 16/19 score and 0/122 contaminated chunks describe the degraded output. The score JSON encodes missing token usage as zero sums accompanied by six calls with unknown usage. [Sandbox attempt scores](../../backend/reports/repair-qualification-39a52ba/live-scored-attempt-metrics.json) · [Connection failure log](../../backend/reports/repair-qualification-39a52ba/logs/live-1706.03762v7.log)

## Offline control and replay

| Arm | Source checks | Unresolved IDs | Live provider calls | Phase 1 summed wall (s) | Phase 2 summed wall (ms) | Contaminated / narrative chunks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Deterministic | 16/19 | 48 | 0 | 8.070 | 38.1 | 0 / 122 |
| Replay | 17/19 | 16 | 0 | 10.290 | 35.1 | 0 / 111 |

Replay telemetry contains six stubbed response records and 600 input / 180 output fixture tokens. Those records describe the test fixture. The local timing describes replay execution. [Offline scores](../../backend/reports/repair-qualification-39a52ba/replay-metrics.json)

## Retained evidence and reproduction

The evidence directory contains frozen inputs, recorded responses, the pinned scorer, raw score JSON, test and benchmark logs, rendered PDF crops, and per paper Markdown, canonical blocks, outcomes, telemetry and scored Phase 2 JSON for all four arms. The checksum manifest covers those files. The artifacts are in the repository's local ignored reports directory. [Evidence manifest](../../backend/reports/repair-qualification-39a52ba/SHA256SUMS)

The backend suite returned **139 passed, 1 skipped**. The skip was the separate live S3 and ODL extraction test. The dedicated benchmark exercised live Bedrock repair using frozen extraction. The integrity scorer exited 0 for all arms because its exit predicate covers structural integrity, contamination and source ID coverage. The 19 individual source checks are reported separately in the JSON. [Test log](../../backend/reports/repair-qualification-39a52ba/logs/pytest.log) · [Live integrity exit](../../backend/reports/repair-qualification-39a52ba/logs/live-network-retry-scorer.exit) · [Offline integrity exit](../../backend/reports/repair-qualification-39a52ba/logs/replay-scorer.exit)

From `backend`, the following reproduces the runs under new arm names with Python 3.14.7 and Poppler 26.08.0. The live portion needs the configured AWS access and figure asset network access.

```bash
export AWS_EC2_METADATA_DISABLED=true PYTHONPATH=src:.
root=reports/repair-qualification-39a52ba
for paper in 1706.03762v7 2212.14776v3 2304.10557v6; do
  .venv/bin/python scripts/repair_integrity_benchmark.py run "$root" reproduce-deterministic "$paper" --mode deterministic
  .venv/bin/python scripts/repair_integrity_benchmark.py run "$root" reproduce-replay "$paper" --mode replay
  .venv/bin/python -c 'from pathlib import Path; import sys; from scripts.repair_integrity_benchmark import run; run(Path(sys.argv[1]), "reproduce-live", sys.argv[2], "live")' "$root" "$paper"
done
.venv/bin/python scripts/repair_integrity_benchmark.py score "$root" reproduce-deterministic reproduce-replay --require-integrity
.venv/bin/python scripts/repair_integrity_benchmark.py score "$root" reproduce-live --require-integrity
PHASE1_LIVE_TEST=0 .venv/bin/pytest -q -rs
```
