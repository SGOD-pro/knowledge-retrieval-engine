"""Phase 2 structured dataset registry, storage-neutral provider, and discovery adapters."""

from phase2.datasets.contracts import (
    CapabilitySet,
    ColumnSelector,
    DatasetDiscoveryRef,
    DatasetProvider,
    DatasetReadiness,
    DatasetRegistration,
    RecordPage,
    SheetSelector,
)
from phase2.datasets.discovery import (
    build_dataset_embedding_inputs,
    build_dataset_lexical_records,
    index_registered_dataset_lexical,
)
from phase2.datasets.provider import JsonlDatasetProvider
from phase2.datasets.registry import DatasetRegistry

__all__ = [
    "CapabilitySet",
    "ColumnSelector",
    "DatasetDiscoveryRef",
    "DatasetProvider",
    "DatasetReadiness",
    "DatasetRegistration",
    "DatasetRegistry",
    "JsonlDatasetProvider",
    "RecordPage",
    "SheetSelector",
    "build_dataset_embedding_inputs",
    "build_dataset_lexical_records",
    "index_registered_dataset_lexical",
]
