# Structural repair verification for 2412.20875v1

The regenerated publication passes 15 of 15 source checks. All nine tables publish verified grids, and none of the 33 narrative chunks contains the qualified table cells or routing diagram labels. Phase 2 accounts for all 22 PDF pages. The document remains `PARTIAL` because the offline runtime supplied descriptions for three inspected figures and returned unreadable for the other 16 visual requests.

| Fresh replay build | Source checks | Verified tables | Contaminated narrative chunks | Image requests | Table requests | Heading requests | Total requests |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ca8f66d` | 3/15 | 0/9 | 13/49 | 54 | 8 | 1 | 63 |
| Pinned `544310a` | 5/15 | 2/9 | 12/49 | 54 | 0 | 1 | 55 |
| Structural integration | 15/15 | 9/9 | 0/33 | 19 | 0 | 0 | 19 |

All three reruns use the committed frozen extraction and identical crop transcription fixtures. Coverage and call counts come from each fresh publication. No live provider requests were sent. Provider tokens and costs are unmeasured. The separate retry regression drives the production Bedrock wrapper with a throttled runtime, then verifies a budget that allows the second request and one that denies it. [Earlier replay](structural-repair-2412/dispatch-metrics.json) · [Pinned replay](structural-repair-2412/pinned-metrics.json) · [Candidate replay](structural-repair-2412/metrics.json) · [Requests](structural-repair-2412/requests.json) · [Telemetry](structural-repair-2412/telemetry.json)

## Source checks

| PDF page | Check | Result | Published evidence |
| --- | --- | --- | --- |
| 1 | arXiv margin label demoted | Pass | The vertical margin text publishes as a sidenote. |
| 1 | Document title at level 1 | Pass | The positioned title becomes the first level 1 heading. |
| 2 | Figure 1 axes | Pass | The source crop shows Accuracy (%) and FLOPs (GFLOPs). |
| 2 | Figure 2 routing context | Pass | The canonical figure links 19 raster tiles and 20 positioned labels to one caption. The source positions trace previous attention maps up through average reduction to routing scores, with the router in the model panel. The member tiles and canonical group bypass vision calls. |
| 20 | Figure 18 axes | Pass | The source crop shows Accuracy (%) and Images/Second. |
| 21 | Figure 19 timing panels | Pass | The source crop shows Total CPU Time, Total CUDA Time, Attention CPU Time and MLP CPU Time. |
| 6 | Table 1 | Pass | 12 data rows, four three-row model cells and two capacity headers spanning two columns each. The DeiT-Tiny A-MoD row retains 0.71, 69.76, 0.92 and 71.8. |
| 14 | Table 2 | Pass | Four data rows. The ViT-Large row retains 304.72 and 191.21. |
| 15 | Table 3 | Pass | Eight data rows and four two-row model cells. The DeiT-Tiny A-MoD row retains 52.6 and 0.97. |
| 15 | Table 4 | Pass | 12 data rows and four three-row model cells. The DeiT-Tiny A-MoD row retains 0.709, 78.32, 82.82 and 84.68. |
| 16 | Table 5 | Pass | 12 data rows and four three-row model cells. The DeiT-Tiny A-MoD row retains 0.927, 86.9, 89.75 and 87.92. |
| 19 | Table 6 | Pass | Eight data rows and two four-row model cells. The DeiT-T A-MoD row retains 71.8 and 0.9. |
| 20 | Table 7 | Pass | Two data rows. The 70% capacity A-MoD row retains 3.8 GFLOPs and 79.63% accuracy. |
| 22 | Table 8 | Pass | Four data rows with two-row model and training-epoch cells. The DeiT-S, 300 epoch A-MoD row retains 76.63. |
| 22 | Table 9 | Pass | Three data rows. The mAP row retains 39.6%, 38.6% and 39.9%. |

The table checks compare row counts, source IDs, representative cells and spans. The full grid contents are in the metrics and publication. Table recovery also requires a complete match between the frozen extraction tokens and the independently positioned PDF grid. A deliberate Table 8 mismatch confirms that the original fragments remain inspectable and are excluded from narrative chunks. [Published Markdown](structural-repair-2412/published.md.gz) · [Canonical blocks](structural-repair-2412/blocks.json.gz) · [Phase 2 output](structural-repair-2412/chunked.json.gz) · [Target outcomes](structural-repair-2412/outcomes.json.gz)

## Coverage

Phase 2 recorded 235 evidence blocks, 40 containers, 100 excluded blocks and 16 unresolved blocks. There were no missing pages or unknown page locators. The 32 Phase 2 unresolved entries include the 16 Phase 1 vision outcomes and a classification entry for each corresponding figure block.

## Regression suite

The full backend suite passed 159 tests and skipped the test that requires live AWS S3 and ODL Lambda. Ruff passed for the new Python files and reported no added findings on changed existing Python files compared with the pinned checkout. Frontend Vitest found no test files. The frontend build reported the same two TypeScript errors on the pinned checkout and the candidate. [Verification output](structural-repair-2412/verification.txt)

## Reproduction

Run from the repository root with Python 3.14, the backend dependencies and Poppler installed.

```bash
cd backend
PYTHONPATH=src .venv/bin/python scripts/replay_structural_holdout.py /tmp/kre-structural-candidate
env -u PHASE1_LIVE_TEST .venv/bin/pytest -ra
```

The replay verifies the PDF and frozen extraction hashes before repair. The sanitized fixture keeps extracted Markdown, geometry, source IDs and asset identities. The recorded asset addresses use a fictitious bucket, and the replay supplies bytes from local PDF crops. It discards the redundant extraction response envelope. The original freeze SHA-256 was `50bc8077fa4b0d3f074b84cd0919bb2f48785c73cbe46a0c528d93ab65b44299`. [Frozen extraction](../../backend/tests/fixtures/structural_repair/2412.20875v1.json) · [Replay and source checks](../../backend/scripts/replay_structural_holdout.py) · [Input and output checksums](structural-repair-2412/SHA256SUMS)

To reproduce either comparison, unpack its source tree to a temporary directory and run the same script with that source tree on `PYTHONPATH`.

```bash
baseline=$(mktemp -d)
git archive 544310aaa8e5cade1e7d48a2c0ae5c040852b1cc backend/src | tar -x -C "$baseline"
(cd backend && PYTHONPATH="$baseline/backend/src" .venv/bin/python scripts/replay_structural_holdout.py /tmp/kre-structural-pinned)
```

Use `ca8f66d` and a different output directory for the earlier dispatch replay. Timing and memory can vary by run. Embedding and indexing were not run.
