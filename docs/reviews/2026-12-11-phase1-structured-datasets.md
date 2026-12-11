# Phase 1 structured dataset qualification

Baseline `b4ff094dda71bede845aa2e012306c7fb86782ef` on `rebuild`.
Qualification ran offline with LAYA disabled. The parsed source files and
historical benchmark artifacts were preserved.

## Extraction and publication

The earlier byte-oriented tabular helpers built entire row and Markdown lists.
The workbook helpers substituted empty strings for nulls or read cached values
without formula metadata. The new Phase 1 path reuses the existing S3 client,
file limits, authorization binding, settings, Pydantic contracts and installed
CSV, openpyxl and xlrd dependencies. The byte-oriented helpers remain available
for the historical qualification scripts. The old OKF fact and TableStore
paths remain separate from Phase 1 dataset extraction.

The local CLI writes a dataset artifact without AWS. The S3 extractor streams
the source into temporary storage and verifies the upload digest or supplied
version binding. Upload completion writes the private artifact streams,
descriptor and index, then the manifest and its DynamoDB metadata reference.
A failed stage cannot expose a new reference to an incomplete artifact.
An interrupted S3 write can leave objects under an unreferenced prefix until a
retry or existing storage cleanup. AWS IAM and deployment were outside the
offline run.

The descriptor and index were checked against
[OKF v0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md)
sections 3, 4, 6, 8 and 11. The emitted concept has a nonempty type and YAML
frontmatter, and its links resolve within the bundle. The index declares
`okf_version: "0.3"`. Tests parse both frontmatter mappings and check deterministic
bundle bytes and authorized sample containment. The descriptor contains schema
and coverage. Formula expressions and cache values stay in typed records.
Inferred labels stay in the typed manifest unless a trusted caller authorizes
displaying source values.

The streaming contract and limits are independent of provider-specific
registration. The versioned manifest binds relative record paths and
checksums to workspace, document, version and content digest. A reader can
check this manifest and read typed rows without reparsing the source. Provider
registration and execution stay outside Phase 1.

## Source fidelity and resource measurements

The seven existing CSV, XLS and XLSX files yielded 87,798 dataset rows and
87,804 physical records, including retained headers. A separate comparison
checked each extracted CSV lexeme and record locator against Python's CSV
reader. Workbook checks used independent openpyxl and xlrd reads to compare
sheet coverage and representative typed values. The NFHS XLS retained one
707-row data sheet and two empty sheets. The sample XLSX retained all ten
one-row sheets.

Fresh generated files exercised ragged CSV, duplicate headers, blank cells,
formula expressions and caches, hidden sheets and empty sheets. The fresh
BIFF8 file was exported with the installed LibreOffice converter. The paired
XLSX preserved two expressions and their missing caches. The XLS reader
preserved the stored values and explicitly marked formula provenance unavailable.

| Source | Data rows | Sheets | Source bytes | Typed JSONL bytes | Extraction ms | Peak RSS MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh CSV, small | 25,000 | 1 | 1,227,894 | 9,095,497 | 337 | 45.6 |
| Fresh CSV, large | 250,000 | 1 | 13,028,552 | 92,452,083 | 3,406 | 45.3 |
| Fresh XLSX, large | 50,000 | 2 | 1,056,098 | 17,256,534 | 1,126 | 70.3 |
| Fresh BIFF8 XLS | 3 | 3 | 6,656 | 1,215 | 68 | 69.3 |
| Corpus survey CSV | 60,255 | 1 | 9,465,738 | 35,652,524 | 1,424 | 45.7 |
| Corpus NFHS XLS | 707 | 3 | 757,248 | 3,738,441 | 496 | 73.4 |

Each timing is one local process extracting a new artifact, including the
post-write integrity check. RSS includes Python and its imported dependencies.
The output grows with the records, and the two CSV runs kept essentially the
same process RSS. These data describe local library costs. Deployed Lambda
and network timings remain unverified.

The existing installed openpyxl, et_xmlfile and xlrd package directories total
1,242,357 uncompressed bytes and 337,251 bytes as a DEFLATE ZIP without
bytecode. No library was added for the new dataset package. The original
inputs also ran with pandas, NumPy, Polars and DuckDB imports blocked. The local source
package ZIP is 21,294 bytes. The existing Lambda handler is a stub.
Actual deployment footprint, cold starts, S3 permissions and temporary storage
usage under a deployed Lambda remain unmeasured.

## Explicit limitations

- CSV assumes comma delimiters and uses UTF-8 or deterministic Latin-1 fallback.
  Empty tokens remain empty strings and missing positions are null. Text such
  as `NULL` remains text. The Python CSV reader rejects fields beyond its
  runtime field limit, which defaults to 131,072 characters. Header inference
  uses nearby typed evidence. Inferred headers stay in the physical record stream.
- OOXML streams physical rows and caps inflated archive size and XML structures.
  Openpyxl still loads bounded shared-string and style metadata. The BIFF reader
  holds one xlrd sheet at a time and caps input size at 32 MiB. Its shortest
  round-trip decimal representation reflects the source binary number.
- Formula values are never recalculated. OOXML caches are separated from formulas
  and marked unverified, missing or unavailable. Array and data table range
  provenance stays with observed cells. Workbook serial date conversions
  retain their raw tokens and source calendar days. XLS expression and cache provenance is unavailable.
  Non-worksheet entries remain in the inventory with unavailable cell grids.
- The default source cap is 50 MiB. Typed record streams are capped at 256 MiB
  total, with per-record, schema and workbook archive limits. Expanded row
  text is checked before record serialization. Over-limit and
  malformed files fail before manifest publication. Full rows stay in the typed
  artifact when a descriptor contains authorized samples.
- The historical HTTP ingestion surface is inactive at this baseline and uses
  a separate TableStore contract. This change migrates the runnable Phase 1 CLI
  and S3 services. Dataset registration, Knowledge Map and query execution are
  outside the qualified path.

## Regression suite

```bash
cd backend
env AWS_EC2_METADATA_DISABLED=true LAYA_ENABLED=false PHASE1_LIVE_TEST=0 \
  .venv/bin/python -m pytest -q --tb=short
```

The suite passed 303 tests in 199.19 seconds. The live AWS integration case
was skipped. The existing PDF, chunking, embedding, dense and BM25 tests ran.
The frozen corpus, historical output and dependency lock are byte unchanged.
The local CLI reported zero LLM calls. S3 and DynamoDB entry point tests used
an offline storage double and verified upload order, retries and source binding.

The offline source comparison, raw per-file measurements and fresh fixture
sources are retained under `/tmp/kre-phase1-datasets-qualification/`.
