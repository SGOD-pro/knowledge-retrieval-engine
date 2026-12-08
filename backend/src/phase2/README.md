# Phase 2 packages

`chunking.service.ContextAwareChunker` builds canonical schema 2.0.
`embedding.preparation.builder.EmbeddingInputBuilder` assembles schema 1.0
manifests with an immutable `EmbeddingPreparationConfig`. Content serializers,
budget partitioning, and canonical validation sit beside the builder.
`contracts.py` defines the JSON boundary and typed record fields.

Run from the backend directory.

```sh
PYTHONPATH=src uv run python src/phase2/doc-chunking.py --help
PYTHONPATH=src uv run python -m phase2.embedding.preparation.cli --help
```

The direct `src/phase2/doc-chunking.py` script remains the documented batch
command. `python -m phase2.embedding_inputs` delegates to the current CLI
for older qualification notes and saved invocations. Code and mocks use the
owning package paths.

Actual model calls, indexing, and the Knowledge Map belong to later features.
The builder has no dependency on a model provider, database, or index.
