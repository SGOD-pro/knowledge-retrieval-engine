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

## Evaluation tooling

Benchmark-specific qualification scripts live outside `src/phase2` under
`backend/scripts/qualify_titan_embeddings.py` and
`backend/scripts/titan_qualification_specs.py`. Hybrid RRF and the Workspace Knowledge Map belong to later features.

## Structured dataset handoff

Phase 1 owns extraction and the OKF descriptor. A Phase 2 consumer can use
`phase1.datasets.load_dataset` with the authorized workspace, document and source
version to verify the artifact hashes, then read the schema or stream typed
records from the artifact. The consumer uses the descriptor for schema discovery.
The record stream carries the complete typed source for future execution.
Existing chunking, embedding, dense and BM25 code paths are independent of this
handoff. See the [DatasetProvider contract](../../REFACTOR.md#future-datasetprovider-capabilities)
for future registration and connector requirements.
