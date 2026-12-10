"""Public Phase 2 embedding service interfaces."""

from phase2.embedding.admission import (
    AdmissionSummary,
    evaluate_evidence_admission,
    load_document_rejections,
    load_verified_document_inputs,
)
from phase2.embedding.batch import embed_document, embed_workspace
from phase2.embedding.cache import EmbeddingCache, EmbeddingCacheEntry, embedding_cache_key
from phase2.embedding.persistence import PersistentUsageLedger
from phase2.embedding.contracts import (
    ApprovedApprovalRecord,
    ApprovedInputGate,
    DocumentEmbeddingResult,
    EmbeddingRecordOutcome,
    EvidenceRejectionSet,
    ReadinessStatus,
    RejectionRecord,
    WorkspaceEmbeddingReport,
)
from phase2.embedding.titan import (
    TITAN_V2_DIMENSIONS,
    TITAN_V2_MODEL_ID,
    TitanEmbeddingCancelled,
    TitanEmbeddingClient,
    TitanEmbeddingConfig,
    TitanEmbeddingError,
    TitanEmbeddingThrottled,
    TitanEmbeddingVector,
)

__all__ = [
    "AdmissionSummary",
    "ApprovedApprovalRecord",
    "ApprovedInputGate",
    "DocumentEmbeddingResult",
    "EmbeddingCache",
    "EmbeddingCacheEntry",
    "EmbeddingRecordOutcome",
    "EvidenceRejectionSet",
    "ReadinessStatus",
    "RejectionRecord",
    "TITAN_V2_DIMENSIONS",
    "TITAN_V2_MODEL_ID",
    "TitanEmbeddingClient",
    "TitanEmbeddingConfig",
    "TitanEmbeddingError",
    "TitanEmbeddingThrottled",
    "TitanEmbeddingVector",
    "WorkspaceEmbeddingReport",
    "embed_document",
    "embed_workspace",
    "embedding_cache_key",
    "evaluate_evidence_admission",
    "load_document_rejections",
    "load_verified_document_inputs",
]
