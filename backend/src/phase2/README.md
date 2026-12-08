# Phase 2 packages

`chunking.service.ContextAwareChunker` builds canonical schema 2.0.
`embedding.preparation.builder.EmbeddingInputBuilder` assembles schema 1.0
manifests with an immutable `EmbeddingPreparationConfig`. Content serializers,
budget partitioning, and canonical validation sit beside the builder.
`contracts.py` defines the JSON boundary and typed record fields.

The original CLI paths remain supported. Run from the backend directory.

```sh
PYTHONPATH=src uv run python src/phase2/doc-chunking.py --help
PYTHONPATH=src uv run python -m phase2.embedding_inputs --help
```

Actual model calls, indexing, and the Knowledge Map belong to later features.
The builder has no dependency on a model provider, database, or index.
