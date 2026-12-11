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
    A positive approval can satisfy manual review after the same admission policy
    required for automatic inputs. Document-wide offline visual coverage blockers
    stay visible in readiness and lexical status independently of excluded input counts.
  - `persistence.py`: atomic cache, `embedding_payloads.json`, and
    `embedding_readiness.json` writers.
  - `readiness.py`: truthful `READY` / `PARTIAL` / `NOT_READY` / `DRY_RUN`
    status and report builders.
  - `batch.py`: `embed_document` and `embed_workspace` service orchestration.
  - `titan.py` and `cache.py`: bounded Bedrock Titan V2 client and atomic
    content-hash cache.
- `phase2.indexing`:
  - Dense indexing: Qdrant-backed dense vector indexing (`QdrantDenseIndexStore`,
    `index_document`, `index_workspace`, `remove_document_from_index`,
    `search_dense_index`) under `contracts.py`, `store.py`, and `service.py`, with
    workspace isolation, generation-scoped `uuid5(workspace_id:document:input_id:generation)`
    point IDs, atomic `active_generations.json` publication switching, stale
    generation cleanup, and `dense_index_manifest.json` publication.
  - Lexical indexing: BM25Plus lexical indexing (`BM25LexicalIndexStore`,
    `index_document_lexical`, `index_workspace_lexical`,
    `remove_document_from_lexical_index`, `search_lexical_index`,
    `tokenize_lexical`) under `lexical_contracts.py`, `lexical_tokenizer.py`,
    `lexical_store.py`, and `lexical_service.py`, with independent admission
    screening, generation-scoped atomic `active_lexical_generations.json`
    switching, and process-local thread safety (`threading.RLock`).
- `phase2.datasets`: SQLite-backed `DatasetRegistry` (with `lock_active_dataset`
  race protection and `dense_index_sha256` verification guard), storage-neutral
  `DatasetProvider` / `JsonlDatasetProvider` (explicit multi-sheet disambiguation,
  redacted schema responses via `redact_sheet_profile`, column projection,
  single-pass integrity verification, typed streaming, and unkeyed integrity
  cursor pagination), and schema-only discovery adapters
  (`build_dataset_embedding_inputs` with wide-schema token-budget partitioning,
  `build_dataset_lexical_records`, `index_registered_dataset_lexical`) under
  `contracts.py`, `registry.py`, `provider.py`, and `discovery.py`.

## Evaluation tooling

Benchmark-specific qualification scripts live outside `src/phase2` under
`backend/scripts/qualify_titan_embeddings.py` and
`backend/scripts/titan_qualification_specs.py`. Hybrid RRF and the Workspace Knowledge Map belong to later features.

## Structured dataset handoff

Phase 1 owns extraction (`schema_version=2` manifests) and the OKF descriptor.
Phase 2 registers validated artifacts in `DatasetRegistry`, serves typed rows
through `JsonlDatasetProvider`, and adapts authorized schema metadata to
`EmbeddingManifest` (`dataset_schema`) and `BM25LexicalIndexStore` without
reparsing source files or embedding raw data rows. Legacy `schema_version=1`
artifacts are rejected by `load_dataset` with regeneration guidance. Existing
PDF chunking, embedding, dense and BM25 paths are independent of this handoff.
See [Future DatasetProvider capabilities](../../REFACTOR.md#future-datasetprovider-capabilities)
for future connector and query execution requirements.
