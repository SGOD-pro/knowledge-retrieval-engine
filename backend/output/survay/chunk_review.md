# Chunk review for survay.csv

Selected title: survay.csv

Artifact: local CSV/Excel adapter and Phase 2 chunker. Canonical status: COMPLETE.

Flags are heuristics unless a human spot check confirms the defect. The exact payload and terminal newline are available in embedding_inputs.json.

## Semantic spot checks

- Schema preserves Units, Variable_code, Variable_name, and Value. Unit values in data rows remain outside embedding input.

## Automated summary

Eligible: 1. Excluded: 0. Maximum input: 320 UTF-8 bytes. Narrative overlap: 0.00%.


## Section and evidence review

### Document root

#### dataset_schema

##### csv-table-1 · part 1 · eligible

- Input ID: `embed-732e468303f807c9fb4b9499b60d1e3a1e4f0fa0e7162177baa0dbb798f2dbb3`
- Source pages: none recorded
- Canonical block IDs: csv-table-1
- Source lineage IDs: csv-table-1
- Previous / next: `None` / `None`
- Related evidence: none
- Asset references: none
- UTF-8 bytes: 320 / 4096
- Exclusion reason: none
- Review flags: none

```text
survay.csv
Dataset schema
Data rows: 60255

Column 1: "Year"
Column 2: "Industry_aggregation_NZSIOC"
Column 3: "Industry_code_NZSIOC"
Column 4: "Industry_name_NZSIOC"
Column 5: "Units"
Column 6: "Variable_code"
Column 7: "Variable_name"
Column 8: "Variable_category"
Column 9: "Value"
Column 10: "Industry_code_ANZSIC06"
```


