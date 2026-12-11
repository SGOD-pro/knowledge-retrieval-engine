# Phase 2 Workspace Knowledge Map qualification

The baseline was `737ac08341851e80422d7775d42c6629c3ee99a0` on `rebuild`.
This run used local SQLite, BM25, and Qdrant. LAYA stayed disabled. Dense
publication reused archived Titan vectors. No model or paid provider calls ran.

## Reproduction

Run from the repository root. The supplied artifact directory should be new.

```bash
bundle=$(mktemp -d /tmp/kre-workspace-map.XXXXXXXX)
env AWS_EC2_METADATA_DISABLED=true LAYA_ENABLED=false PHASE1_LIVE_TEST=0 \
  PYTHONPATH=backend/src backend/.venv/bin/python \
  backend/scripts/qualify_knowledge_map.py "$bundle/artifacts"
```

The harness writes generated source files, SQLite databases and
`measurements.json` to the supplied directory. It reads the 13 archived PDF
publications and their existing embedding artifacts, and registers fresh
extractions of the seven repository datasets. Archived corpus files stay intact.
The fresh workspace contains two generated DOCX files, a two-sheet XLSX and
an independent CSV. One DOCX has nested headings and an explicit source reference
to the XLSX. The second has body text and no headings.

## Results

| Measurement | Existing corpus | Fresh workspace |
| --- | ---: | ---: |
| Sources | 20 | 4 |
| Sections | 446 | 3 |
| Evidence references | 1,182 | 7 |
| Sheets | 18 | 3 |
| Explicit local relationships | 9,250 | 19 |
| Proximity local relationships | 2,127 | 4 |
| Dense indexed / partial / unavailable sources | 1 / 12 / 7 | 0 / 0 / 4 |
| BM25 indexed / partial / unavailable sources | 1 / 19 / 0 | 4 / 0 / 0 |
| Compact projection JSON bytes | 2,581,654 | 12,726 |
| Input metadata bytes | 9,793,335 | 14,080 |
| Section lookup p50 / p95, 150 calls | 0.049 / 0.052 ms | 0.004 / 0.008 ms |

Local build of all 24 projections took **608.017 ms**. Initial SQLite publication
took **499.335 ms**. A single fresh DOCX replacement took **0.455 ms** to construct
its projection and **0.739 ms** to publish. The timings exclude upstream creation
of the source artifacts, dataset registrations and index generations. Peak
process RSS was **314.586 MiB**, including archived vector loading, local indexes,
registry operations and map construction. This is a whole-process measurement.

The closed Knowledge Map SQLite file occupied **12,132,352 bytes**, including
its node and relationship tables and indexes. Compact corpus projection JSON
used **26.4%** of the input metadata bytes. The input baseline is the selected
PDF `chunked.json` files and dataset `dataset.json` files. The SQLite footprint
and serialized projection size are separate measurements. The archived PDFs
published **1,104** cached dense records. BM25 published **1,122** records across
the archived PDFs and active structured schemas. The 1,182 corpus evidence
references include 1,076 narrative, 79 table, 18 dataset schema, six figure,
two formula and one code reference. The SQLite relationship table and its
indexes accounted for approximately 73% of the map file.

## Coverage and scope checks

Two known corpus headings, “Position-wise Feed-Forward Networks” and
“Comprehensive Income,” each identified one candidate source in a 20-source
workspace. “Salinity transect” identified one of four fresh sources.
These are reductions of 95% and 75% in the displayed candidate metadata scope.
The deliberately absent term returned an empty candidate page. The full source
list remains available, and candidate hints leave broader retrieval available.
These checks did not measure ranking, answer quality, recall or token savings.

The XLSX required an explicit sheet selection. Its unauthorized column label was
absent from projections and column lookup. The independent CSV column was
discoverable. A fixture verification record binds the explicit DOCX reference to
the XLSX sheet. The link became unavailable after the source publication changed.
The old endpoint also stopped resolving. Restart recovered the published sources,
the replacement heading and the workbook sheet. Corpus validation exposed a real
partial sheet in `MO_Post_2024_25.csv`, which the map now retains as partial.

All 20 focused tests passed in 5.96 seconds. They exercise stage failure and
rollback, concurrent replacement and deletion, version-bound endpoints,
permission changes, cross-workspace access and stale index generations. The
four foundation checks cover physical dense
publication proof, required registry fencing on BM25 activation, discovery-safe
dataset metadata and the provider page-size cap. See
[map store tests](../../backend/tests/phase_two/test_knowledge_map_store.py),
[projection tests](../../backend/tests/phase_two/test_knowledge_map_builder.py)
and [dataset regressions](../../backend/tests/phase_two/test_structured_datasets.py).

Source summaries record a publication snapshot. Live capability checks consult the registry
and active index generations. Dataset schema, evidence and relationship discovery withdraws
stale references before returning them. A separate archived PDF check resolved an
embedding input and withdrew BM25 availability after the index generation changed.

Staging tokens live in memory. SQLite restart recovery covers published map state.
Combined baseline activation across
the registry and index stores remains future work. Phase 3 candidate-scoped
BM25, selective context resolution and retrieval benchmarking remain planned.

## Offline regression suite

```bash
cd backend
env AWS_EC2_METADATA_DISABLED=true LAYA_ENABLED=false PHASE1_LIVE_TEST=0 \
  .venv/bin/python -m pytest -q --tb=short
```

The final suite passed 330 tests in 204.48 seconds with one live AWS case
skipped. All 20 focused map and structured-dataset regressions passed.
