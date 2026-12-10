# Phase 2 packages

Phase 2 provides directly importable Python services for web APIs and Lambda
handlers, with no CLI or `argparse` dependencies in `src/phase2`.

## Package layout

- `phase2.chunking`: `ContextAwareChunker`, `chunk_document_dir`, and
  `chunk_output_directory` build canonical schema 2.0 chunks (`service.py`,
  `narrative.py`, `boundaries.py`).
- `phase2.contracts`: typed JSON boundary and record definitions for schema 2.0
  chunks and schema 1.0 embedding inputs.
- `phase2.embedding.preparation`: `EmbeddingInputBuilder`,
  `EmbeddingPreparationConfig`, `build_embedding_inputs`, `encode_manifest`, and
  `load_embedding_inputs` assemble schema 1.0 manifests with deterministic
  serializers, token budgeting, and canonical validation.
- `phase2.embedding`: bounded Amazon Titan Text Embeddings V2
  (`amazon.titan-embed-text-v2:0`, 1024 dimensions, normalized cosine vectors)
  orchestration split into cohesive modules:
  - `contracts.py`: typed admission, rejection, outcome, and readiness contracts.
  - `sanitization.py`: leading corrupted inherited heading cleanup.
  - `admission.py`: evidence-type-specific admission and version-bound
    `evidence_rejections.json` / `ApprovedInputGate` screening.
  - `persistence.py`: atomic cache, `embedding_payloads.json`, and
    `embedding_readiness.json` writers.
  - `readiness.py`: truthful `READY` / `PARTIAL` / `NOT_READY` / `DRY_RUN`
    status and report builders.
  - `batch.py`: `embed_document` and `embed_workspace` service orchestration.
  - `titan.py` and `cache.py`: bounded Bedrock Titan V2 client and atomic
    content-hash cache.

## Evaluation tooling

Benchmark-specific qualification scripts live outside `src/phase2` under
`backend/scripts/qualify_titan_embeddings.py` and
`backend/scripts/titan_qualification_specs.py`. Indexing and the Workspace
Knowledge Map belong to later features.
