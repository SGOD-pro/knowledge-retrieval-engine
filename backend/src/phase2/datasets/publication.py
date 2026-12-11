"""Verify dataset schema publications against their active index generations."""

from __future__ import annotations

import json
from hashlib import sha256

from phase2.datasets.contracts import DatasetRegistration
from phase2.embedding.sanitization import sanitize_admitted_record
from phase2.indexing.contracts import DenseIndexConfig, DocumentIndexResult
from phase2.indexing.store import QdrantDenseIndexStore, deterministic_point_id


def verify_dense_dataset_publication(
    registration: DatasetRegistration,
    publication: DocumentIndexResult,
    store: QdrantDenseIndexStore,
    config: DenseIndexConfig | None = None,
    *,
    max_input_tokens: int | None = None,
) -> None:
    """Require active Qdrant points with matching content and version provenance."""
    from phase2.datasets.discovery import build_dataset_embedding_inputs

    workspace = registration.workspace_id
    document = registration.document_id
    generation = publication.index_generation
    version = (registration.source_version, registration.published_generation)
    if (
        (publication.workspace_id, publication.document) != (workspace, document)
        or (publication.source_version, publication.published_version) != version
        or publication.status not in {"INDEXED", "PARTIAL"}
        or not generation
        or publication.indexed_count <= 0
    ):
        raise ValueError("Dense publication does not match the active dataset registration")

    options = {} if max_input_tokens is None else {"max_input_tokens": max_input_tokens}
    expected = {
        item["id"]: (item["content_sha256"], sanitize_admitted_record(item)[1])
        for item in build_dataset_embedding_inputs(registration, **options)["inputs"]
        if item["status"] == "eligible"
    }
    cfg = config or DenseIndexConfig()
    with store.document_lock(workspace, document):
        if store.get_active_generation(workspace, document) != generation:
            raise ValueError("Dense index generation is not active")
        points = store.list_document_points(cfg, workspace, document, index_generation=generation)
        if len(points) != publication.indexed_count:
            raise ValueError("Dense publication point count does not match active storage")
        material = {}
        for point in points:
            payload = point.payload or {}
            input_id = payload.get("input_id")
            point_id = str(point.id)
            hashes = (payload.get("original_content_sha256"), payload.get("payload_sha256"))
            if (
                not isinstance(input_id, str)
                or input_id in material
                or expected.get(input_id) != hashes
                or payload.get("evidence_type") != "dataset_schema"
                or (payload.get("workspace_id"), payload.get("document")) != (workspace, document)
                or (payload.get("source_version"), payload.get("published_version")) != version
                or payload.get("index_generation") != generation
                or point_id != deterministic_point_id(workspace, document, input_id, generation)
                or not isinstance(payload.get("text"), str)
                or sha256(payload["text"].encode("utf-8")).hexdigest() != hashes[1]
            ):
                raise ValueError("Dense publication contains invalid or unauthorized dataset evidence")
            material[input_id] = {
                "point_id": point_id, "input_id": input_id,
                "payload_sha256": hashes[1], "source_version": version[0],
            }
        if publication.status == "INDEXED" and len(material) != len(expected):
            raise ValueError("Dense publication does not cover all authorized dataset evidence")
        ordered = [material[key] for key in expected if key in material]
        digest = sha256(json.dumps(ordered, sort_keys=True).encode("utf-8")).hexdigest()
        if publication.index_sha256 != digest:
            raise ValueError("Dense publication index digest does not match active storage")
