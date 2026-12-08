# Chunk review for sample.xlsx

Selected title: sample.xlsx

Artifact: local CSV/Excel adapter and Phase 2 chunker. Canonical status: COMPLETE.

Flags are heuristics unless a human spot check confirms the defect. The exact payload and terminal newline are available in embedding_inputs.json.

## Semantic spot checks

- **Confirmed schema risk.** Sheet1 has one row with Revenue and numeric 100. The adapter treats the whole row as headings, making 100 the second column name with zero data rows. Sheet2 and Sheet3 show the same pattern with 20 and 30. These are unreliable schema labels for retrieval.

## Automated summary

Eligible: 10. Excluded: 0. Maximum input: 76 UTF-8 bytes. Narrative overlap: 0.00%.


## Section and evidence review

### Document root

#### dataset_schema

##### sheet-1 · part 1 · eligible

- Input ID: `embed-4ed71b0feaab0d7b3777ad26daaaa16367d29ffa070aacf2ae827fd92a3be8cc`
- Source pages: none recorded
- Canonical block IDs: sheet-1
- Source lineage IDs: sheet-1
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 75 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet1
Data rows: 0

Column 1: "Revenue"
Column 2: "100"
```


##### sheet-2 · part 1 · eligible

- Input ID: `embed-799453ad057b45af8ee99080fc940a7bb9d7befc39850e9c7832e9b69fad0621`
- Source pages: none recorded
- Canonical block IDs: sheet-2
- Source lineage IDs: sheet-2
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 73 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet2
Data rows: 0

Column 1: "Data 2"
Column 2: "20"
```


##### sheet-3 · part 1 · eligible

- Input ID: `embed-4fa5a77dd702ccc6b912cef4e0b8fa4ce480d2abba3caeb4a703820c87789430`
- Source pages: none recorded
- Canonical block IDs: sheet-3
- Source lineage IDs: sheet-3
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 73 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet3
Data rows: 0

Column 1: "Data 3"
Column 2: "30"
```


##### sheet-4 · part 1 · eligible

- Input ID: `embed-9970385f8855494ad1203861fba5d84865184189f2f3b96336aff7a4841c5d66`
- Source pages: none recorded
- Canonical block IDs: sheet-4
- Source lineage IDs: sheet-4
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 73 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet4
Data rows: 0

Column 1: "Data 4"
Column 2: "40"
```


##### sheet-5 · part 1 · eligible

- Input ID: `embed-8d286682f607b53a673a034802b47ff981638f872204a01bbe2d13bffb2820ae`
- Source pages: none recorded
- Canonical block IDs: sheet-5
- Source lineage IDs: sheet-5
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 73 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet5
Data rows: 0

Column 1: "Data 5"
Column 2: "50"
```


##### sheet-6 · part 1 · eligible

- Input ID: `embed-2a7b9e752bf4da9e65edf4de5eec784b912b89eb595f9f57ff3de980fa58a93d`
- Source pages: none recorded
- Canonical block IDs: sheet-6
- Source lineage IDs: sheet-6
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 73 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet6
Data rows: 0

Column 1: "Data 6"
Column 2: "60"
```


##### sheet-7 · part 1 · eligible

- Input ID: `embed-d4f86b415b62f193c5e17f5fc1fdf312de1c11bdcd49cc5358c1cd15e37eda12`
- Source pages: none recorded
- Canonical block IDs: sheet-7
- Source lineage IDs: sheet-7
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 73 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet7
Data rows: 0

Column 1: "Data 7"
Column 2: "70"
```


##### sheet-8 · part 1 · eligible

- Input ID: `embed-0d28c094a1f50b8ca39e4733266e0fd2bb051ddb8917c983e85f0e6d6a51f8ae`
- Source pages: none recorded
- Canonical block IDs: sheet-8
- Source lineage IDs: sheet-8
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 73 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet8
Data rows: 0

Column 1: "Data 8"
Column 2: "80"
```


##### sheet-9 · part 1 · eligible

- Input ID: `embed-c688f706ea40c051188fcc50326be8f8935de4bfb26e7c172cb01e08015f4643`
- Source pages: none recorded
- Canonical block IDs: sheet-9
- Source lineage IDs: sheet-9
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 73 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet9
Data rows: 0

Column 1: "Data 9"
Column 2: "90"
```


##### sheet-10 · part 1 · eligible

- Input ID: `embed-9cc7e79a8016ec8567b46b32c2b4e9f7391329948e32dabf0f9f747ac13329e7`
- Source pages: none recorded
- Canonical block IDs: sheet-10
- Source lineage IDs: sheet-10
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 76 / 4096
- Exclusion reason: none
- Review flags: none

```text
sample.xlsx
Sheet: Sheet10
Data rows: 0

Column 1: "Data 10"
Column 2: "100"
```


