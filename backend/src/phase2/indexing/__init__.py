"""Public Phase 2 dense vector indexing service interfaces."""

from phase2.indexing.contracts import (
    DenseIndexConfig,
    DenseIndexRecord,
    DenseIndexSearchHit,
    DenseIndexStatus,
    DocumentIndexResult,
    WorkspaceIndexReport,
)
from phase2.indexing.service import (
    index_document,
    index_workspace,
    remove_document_from_index,
    search_dense_index,
)
from phase2.indexing.store import QdrantDenseIndexStore, deterministic_point_id

__all__ = [
    "DenseIndexConfig",
    "DenseIndexRecord",
    "DenseIndexSearchHit",
    "DenseIndexStatus",
    "DocumentIndexResult",
    "QdrantDenseIndexStore",
    "WorkspaceIndexReport",
    "deterministic_point_id",
    "index_document",
    "index_workspace",
    "remove_document_from_index",
    "search_dense_index",
]
