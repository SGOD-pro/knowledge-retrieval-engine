# Holdout repair dispatch at ca8f66d

**Embedding is blocked for `2412.20875v1`.** The original hybrid publication and both local replay arms pass 3 of 15 source checks. All three have 13 of 49 narrative chunks containing source table cells or routing diagram labels. The dispatch change saves eight replay requests without changing the published Markdown or dropping any of the unresolved evidence.

## Historical usage audit

The reported original hybrid totals are 66 requests and 103,373 tokens. The retained hybrid output contains the repaired Markdown, canonical blocks, and chunks. It lacks the provider call records, per call token usage, retry records, timing, and peak memory. The original aggregate cannot be allocated to individual requests from these artifacts. In particular, the original 65 attempted image **targets** can share calls by asset or byte identity. Model retries can make the count move in the other direction.

| Family | Historical evidence | Why deterministic repair did not resolve it |
| --- | --- | --- |
| Image | 70 targets. 65 attempted, with 48 descriptions, 15 unreadable results and 2 other vision failures. Five targets had no Markdown alignment. | Source figure reconstruction requires an aligned caption and a qualifying grid or strong positioned plot label evidence. Figure 2 on PDF page 2 was extracted as 19 raster token tiles interleaved with ordinary text, with the vector connections outside the tiles. The five unaligned targets do have image references in raw Markdown. The flattened table detector reserves lines 594–600 for Table 5 and line 735 for Table 7, so the later figure scan skips those references. The caption markup rule can succeed independently of figure reconstruction. |
| Table | Eight unresolved targets covering Tables 1–5 and 7–9. Four invalid table responses, three malformed or truncated JSON responses and one rejected for lack of a source grid. Table 6 had no repair target. | All eight positioned grids stop at the separate header check. The first positioned row contains a digit outside the first cell, so it is mistaken for data row zero. Four start with numeric column labels (Tables 1, 3, 7 and 9). The other four start at a body row (Tables 2, 4, 5 and 8). Table 6 has a Markdown heading where the detector expects a table body, so detection stops at its header. |
| Heading | One target at the arXiv identifier. The hybrid result demoted it to prose. | This is a single vertical margin label, with no repeated source header to corroborate a running furniture rule. The visible title remains at Markdown level 2. |
| Locally accepted | 19 caption markup edits and one cross page prose join in the pinned replay. | Those rules ran without a provider and did not supply figure descriptions or table cells. |

The target audit records all 79 detected heading, image and table targets, including those deferred before a model call. The call audit records each replay request, including the eight table attempts that returned no publishable patch. [Target audit](../../backend/reports/holdout-dispatch-ca8f66d/2412-target-audit.csv) · [Local call audit](../../backend/reports/holdout-dispatch-ca8f66d/2412-replay-call-audit.csv) · [Positioned table diagnostics](../../backend/reports/holdout-dispatch-ca8f66d/table-gates.json)

## Frozen comparison

Both replay arms used the same local PDF bytes, the same frozen ODL responses, and the same PDF crops for the historical image descriptions. The harness returned the archived descriptions and reconstructed response classes for the failed table requests. Crops came from the PDF, so asset byte deduplication, provider behavior and timing can differ from the original hybrid run. The timing and process RSS are each from a single process per document and arm. They include local work and the client limiter. They exclude ODL extraction, crop fixture preparation, and cloud request latency. Peak RSS includes the replay harness. The automatic review rejected live Bedrock dispatch because it would send holdout crops and text to the provider without explicit authorization.

| `2412.20875v1` | Original hybrid | Pinned local replay | Candidate local replay |
| --- | ---: | ---: | ---: |
| Requests | 66 reported | 63 | 55 |
| Image / table / heading requests | No call trace | 54 / 8 / 1 | 54 / 0 / 1 |
| Provider tokens | 103,373 reported | Unmetered replay | Unmetered replay |
| Phase 1 wall time | Unavailable | 25.962 s | 19.272 s |
| Render time | Unavailable | 3.898 s | 0 s |
| Process peak RSS | Unavailable | 94.18 MiB | 84.52 MiB |
| Repair pages rendered / peak render temp bytes | Unavailable | 6 / 411,594 | 0 / 0 |
| Source checks | 3/15 | 3/15 | 3/15 |
| Contaminated narrative chunks | 13/49 | 13/49 | 13/49 |
| Image exclusions / false exclusions | 0 / 0 | 0 / 0 | 0 / 0 |
| Unresolved records in Phase 2 | 52 | 52 | 52 |

Exclusion precision has no denominator in these runs. A separate regression runs page sized and repeated same geometry images through repair and confirms that their source blocks survive as unresolved evidence. Baseline and candidate published Markdown have matching SHA-256 for all four documents. The other three controls retained their request totals (8, 0 and 28) and Phase 2 unresolved totals (3, 0 and 25). [All measurements and source check outcomes](../../backend/reports/holdout-dispatch-ca8f66d/metrics.json)

## Source checks and embedding gate

- PDF page 1 shows the arXiv label in the left margin and a separate title. The label is demoted in all hybrid outputs. The title still lacks level 1 markup. [Page 1 render](../../backend/reports/holdout-dispatch-ca8f66d/visual/attention-01.png)
- Figure 1 retains the accuracy and GFLOPs axes. Figure 2 fails the routing context check. Its cat crop descriptions omit the path from previous attention maps through averaging to routing scores. The layout confirms that the crops are parts of the diagram. [Page 2 render](../../backend/reports/holdout-dispatch-ca8f66d/visual/attention-02.png)
- Figure 18 retains the accuracy and throughput axes. Figure 19 still lacks a description for the four visible CPU, CUDA, attention CPU and MLP CPU timing panels. [Page 20 render](../../backend/reports/holdout-dispatch-ca8f66d/visual/attention-20.png) · [Page 21 render](../../backend/reports/holdout-dispatch-ca8f66d/visual/attention-21.png)
- None of the nine tables publishes a verified structured grid. Source text confirms, for example, the DeiT-Tiny A-MoD Table 1 row (69.76% and 71.8% at the two capacities), the 70% capacity A-MoD Table 7 row (3.8 GFLOPs and 79.63%), and the three Table 9 mAP values (39.6%, 38.6%, 39.9%). The contamination count joins independently identified source table blocks and Figure 2 labels against the narrative chunk source IDs. [Positioned PDF text](../../backend/reports/holdout-dispatch-ca8f66d/visual/attention.txt) · [Candidate chunks](../../backend/reports/holdout-dispatch-ca8f66d/after-replay/2412.20875v1/chunked.json)

## Repair policy

Page coverage and geometric repetition alone no longer classify content as decorative. The existing job allowance is shared across structural regions, headings, source figure crops and image assets. It applies before rendering and queuing. Transport and malformed tool retries each consume an attempt from the same allowance. Queued calls are admitted against the deadline, and an in flight request remains subject to the client timeout. Tables that cannot pass source grid or span verification retain their original text and a specific unresolved reason.

The original artifacts under `/tmp/holdout_det` and `/tmp/holdout_hybrid` were left in place. The new replay runs, original PDF evidence, checks and per target outcomes are under `backend/reports/holdout-dispatch-ca8f66d`. No embedding or indexing was run.
