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
PYTHONPATH=src uv run python -m phase2.embedding.qualification --help
```

The direct `src/phase2/doc-chunking.py` script remains the documented batch
command. `python -m phase2.embedding_inputs` delegates to the current CLI
for older qualification notes and saved invocations. Code and mocks use the
owning package paths.

`embedding.titan.TitanEmbeddingClient`, `embedding.cache.EmbeddingCache`, and
`embedding.qualification.qualify_titan_embeddings` implement bounded Amazon
Titan Text Embeddings V2 (`amazon.titan-embed-text-v2:0`, 1024 dimensions,
normalized cosine vectors) for pinned approved inputs. Indexing and the
Workspace Knowledge Map belong to later features.
