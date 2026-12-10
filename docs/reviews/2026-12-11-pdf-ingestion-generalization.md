# PDF ingestion generalization and live qualification preflight

Baseline `d4b7dc0694ba19e6ef57a9823ea625af6d18d8fa`. All work in this report is offline. LAYA is off. The 20-document corpus, historical artifacts, stored Titan vectors and 30-question holdout are unchanged.

## Configuration and source fidelity

The nine archived ODL payloads used hybrid mode with image export disabled. At the baseline, the Phase 1 transport instead fell back to hybrid disabled and export enabled, and ignored environment values for both because the fields were missing from settings. The web upload adapter also used a separate request shape and called the removed `get_client` function. Its local fallback could report complete visual coverage when every page yielded text.

`PDFExtractor` now owns the ODL envelope and option resolution. Explicit API/CLI arguments take precedence over the process environment, then dotenv values, then typed defaults. The defaults are hybrid on and image export off. Confidential mode always disables export. Both CLIs expose `--hybrid`, `--no-hybrid`, `--save-images`, `--no-save-images` and `--confidential`. The generic document and text helpers inherit configured options. The FastAPI parsing path uses the same transport in production, preserves the existing temporary S3 upload lifecycle, and carries native incomplete-coverage reasons or the local text fallback limitation into its document result. The Phase 1 CLI combines this transport with selective repair. The FastAPI path still uses its existing chunk representation and has no selective repair stage.

The source hash, version, page, element, caption and coordinates that selected a special Figure 4 crop are gone from production. Existing position- and source-backed grouping remains available. When a caption appears to describe a larger figure than an isolated quarter-inch tile can cover, that tile stays unresolved, including when the CLI has only a remote exported asset. A legacy replay keeps the tile unresolved without recreating an architecture crop from a hardcoded box.

The three transcriptions remain in the historical fixture and still require the matching PDF and crop provenance. The 15 positive pins remain opt-in qualification data. They can satisfy explicit manual review after normal admission checks. A pin cannot promote a record rejected by the generic policy. The current default production counts on the frozen corpus are unaffected.

The positioned Poppler fallback now requires supporting aligned prose for font-promoted headings. A leading title can be separated from its supporting text by author and affiliation lines. This retains recognized prose structure while withholding labels, axes and tags whose document role is unverified. A document can remain partial with zero searchable chunks. BM25 reports unavailable in that case. The unverified source layout also blocks fully indexed or ready status when some text is eligible. These document-level blockers do not inflate excluded input counts.

## Offline comparison

The original replay recorded 236, 688 and 106 unresolved Poppler fragments. Counts can rise when an incorrect heading is withheld. They continue to count fragment IDs and cannot measure unique diagram relations.

| Source | Physical pages | Prior → current headings | Prior → current unresolved fragments | Current admitted | Typed evidence |
|---|---:|---:|---:|---:|---:|
| arXiv 2402.17764 | 8 | 25 → 6 | 236 → 255 | 17 | 0 |
| NIST SP 800-207 | 59 | 0 → 0 | 688 → 688 | 150 | 0 |
| UK Energy Flow 2025 | 1 | 8 → 0 | 106 → 114 | 0 | 0 |

All three are partial. The UK result carries no searchable diagram evidence. The original benchmark SHA256 is `f70498b4863cd5425251a44bf5eba425fc23dfb540ab1bc88c46e1750a80576c`. Native and paid repair output for the same three documents are pending authorization.

The nine archived native responses replayed through the actual deterministic repair, publisher, chunker and preparation paths with all historical eligible counts identical (954 total). Together the archive records 384 pages and 6,846 ordered ODL elements. Archived ODL timing sums to 78,630 ms and this local deterministic replay was about 16 seconds. The timings describe different stages and machines. Frozen-corpus dense indexing used the existing 1,120 unique verified Titan vectors for 1,122 records. BM25 used 1,122 records and passed the frozen-query assertions.

The full backend suite finished with 261 passed and one live AWS test skipped. Frontend Vitest found zero matching unit tests. The frontend build still reports TypeScript errors in the unchanged `useChatStore.ts:286` and `useWorkspaceStore.ts:62`.

Two PDFs with source hashes absent from the original corpus and holdouts were acquired for a blind offline check after the heading change. The [USGS water-cycle illustration](https://water.usgs.gov/edu/graphics/pdf/watercycle-english-page.pdf) has readable diagram labels and arrows. The fallback kept 34 fragments unresolved and emitted zero headings, chunks or typed relations. A separate USGS download had invalid PDF cross-reference data and was recorded as unavailable. The [W3C tagged reading-order example](https://www.w3.org/WAI/WCAG22/working-examples/pdf-reading-order/reading-order.pdf) yielded one prose chunk and 16 withheld fragments. Heading and form-role recovery remains limited in plain-text fallback. The blind results were not used to change extraction rules.

The verification artifacts, raw and published stage comparisons, exact redacted request captures, blind sources, renders and test logs are in `/tmp/kre-develop-qualification/`. The investigation bundle under `/tmp/kre-unresolved-d4b7dc0/` was retained.

## Paid-stage preflight

The production Lambda adapter was exercised against a capture transport for each of the three frozen filenames. Every request carried `action=extract_pdf`, a single document with a presigned source URL, `hybrid=true` and `save_images=false`. The recipe passes `confidential=True` and checks these fields at the real SDK invocation boundary after approval. The offline capture used a synthetic numeric version solely to test the envelope.

| Stage | Stop conditions and planning basis | USD allowance |
|---|---|---:|
| ODL extraction | Three total Lambda invocations in Mumbai, no invocation retries, one PUT per PDF. Verify the immutable published Lambda version and code hash, 3,008 MB, 600 seconds and at most 1 GB temporary storage. Set the client read timeout above 600 seconds. At $0.000020 per GB-second, compute reserves $0.10575 and the remaining $0.01425 covers small staging, request and log charges. | $0.120 |
| Selective repair | First replay the saved ODL output deterministically for zero model calls. Scan the published evidence, then allow at most 8 paid attempts per PDF and 24 overall, 135,000 reserved input tokens, 12,288 output tokens and 24 image units. Use the existing Nova Micro headings and Nova Lite crop repair with independent verification. | $0.020 |
| Optional verification | Independent source readings and deterministic checks are local. Six pinned test crops render locally and reserve 21,820 input tokens and 1,984 output tokens. If approved, a separate ledger caps the scout at 12 attempts, 45,000 input and 4,096 output tokens. Treat scout output as proposals until independent source checks pass. | $0.006 |
| Embeddings | Freeze the reviewed post-verification dry-run digest. Titan V2 Mumbai, 1,024 dimensions, normalized, 30 RPM, one worker, one attempt per input. At most 400 document calls and 600,000 reserved input tokens. An optional frozen query pass has 30 calls and 1,462 bytes of query input. | $0.014 |
| **Total planning maximum** | **Confirm provider rates and infrastructure charge assumptions before approving any paid stage.** | **$0.160** |

The published version, exact AWS rates and private staging bucket remain pre-execution checks. Call caps and reservations are enforced locally and conservatively. Provider-reported costs are measured only after a call. A timeout does not authorize a retry. Retain the stage marker and reconcile potentially billed attempts first. The staging and embedding ledgers are isolated from the original corpus.

Offline preflight from the repository root

```bash
export PYTHONPATH="$PWD/backend/src"
export LAYA_ENABLED=false AWS_EC2_METADATA_DISABLED=true
bundle=/tmp/kre-develop-qualification
backend/.venv/bin/python "$bundle/live_recipe.py" preflight
backend/.venv/bin/python "$bundle/payload_preflight.py"
backend/.venv/bin/python "$bundle/live_recipe.py" scout
```

With separate approval for each priced stage, run the saved recipe with `extract --approved --bucket <private-bucket> --lambda-version <published-version> --lambda-code-sha256 <reviewed-code-hash>` and `ODL_LAMBDA_TIMEOUT_S=620`. Run `deterministic` on the archived responses before any paid repair. After comparing raw and deterministic evidence to page renders, use `selective --approved` if authorized. The optional `scout --approved` has its own stage ledger and does not publish evidence. After independent source verification, run `embed --embedding-source selective` to prepare the exact dry plan and freeze its digest. The priced form adds `--approved` and checks that digest before dispatch. The optional `queries --approved` requires its own authorization and a completed document embedding artifact.

Record result counts and status by PDF, evidence type and stage. Join offline, native and repaired evidence by source digest, physical page, positioned span and role. Keep published, excluded, unresolved and never-extracted evidence separate. Compare latency and reserved, confirmed and uncertain spend by provider. Keep the independent holdout expectations unchanged when publishing this comparison.
