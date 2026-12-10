"""Qdrant-backed dense vector storage adapter reusing qdrant-client."""

from __future__ import annotations

import uuid
from dataclasses import asdict
from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

from phase2.indexing.contracts import DenseIndexConfig, DenseIndexRecord, DenseIndexSearchHit


def deterministic_point_id(workspace_id: str, document: str, input_id: str) -> str:
    """Generate a deterministic UUID5 per (workspace_id, document, input_id) evidence record."""
    return str(uuid.uuid5(uuid.NAMESPACE_OID, f"{workspace_id}:{document}:{input_id}"))


def _build_filter(
    workspace_id: str,
    *,
    document: str | None = None,
    evidence_type: str | None = None,
) -> qmodels.Filter:
    if not workspace_id:
        raise ValueError("workspace_id is required for dense index operations")
    must: list[qmodels.Condition] = [
        qmodels.FieldCondition(key="workspace_id", match=qmodels.MatchValue(value=workspace_id)),
    ]
    if document is not None:
        must.append(qmodels.FieldCondition(key="document", match=qmodels.MatchValue(value=document)))
    if evidence_type is not None:
        must.append(qmodels.FieldCondition(key="evidence_type", match=qmodels.MatchValue(value=evidence_type)))
    return qmodels.Filter(must=must)


class QdrantDenseIndexStore:
    """Dense vector store backed by QdrantClient (in-memory, local disk, or remote)."""

    def __init__(self, client: QdrantClient | None = None, *, path: Path | str | None = None) -> None:
        if client is not None:
            self.client = client
        elif path is not None:
            Path(path).mkdir(parents=True, exist_ok=True)
            self.client = QdrantClient(path=str(path))
        else:
            self.client = QdrantClient(":memory:")

    def ensure_collection(self, config: DenseIndexConfig) -> None:
        """Create the Qdrant collection if missing, or verify vector dimensions and cosine metric."""
        if self.client.collection_exists(config.collection_name):
            info = self.client.get_collection(config.collection_name)
            params = info.config.params.vectors
            if isinstance(params, qmodels.VectorParams):
                if params.size != config.dimensions:
                    raise ValueError(f"Collection {config.collection_name} has size={params.size}, expected {config.dimensions}")
                if params.distance != qmodels.Distance.COSINE:
                    raise ValueError(f"Collection {config.collection_name} has distance={params.distance}, expected COSINE")
            return
        self.client.create_collection(
            collection_name=config.collection_name,
            vectors_config=qmodels.VectorParams(size=config.dimensions, distance=qmodels.Distance.COSINE),
        )

    def upsert_records(
        self,
        config: DenseIndexConfig,
        records: list[DenseIndexRecord],
        vectors_by_key: dict[str, list[float]],
    ) -> None:
        """Upsert dense vector points in bounded batches."""
        if not records:
            return
        self.ensure_collection(config)
        batch_size = max(1, config.batch_size)
        for i in range(0, len(records), batch_size):
            chunk = records[i : i + batch_size]
            points = []
            for rec in chunk:
                payload = asdict(rec)
                payload["heading_path"] = list(rec.heading_path)
                payload["page_refs"] = list(rec.page_refs)
                points.append(qmodels.PointStruct(
                    id=rec.point_id,
                    vector=vectors_by_key[rec.cache_key],
                    payload=payload,
                ))
            self.client.upsert(collection_name=config.collection_name, points=points, wait=True)

    def list_document_points(self, config: DenseIndexConfig, workspace_id: str, document: str) -> list[Any]:
        """Scroll all existing points belonging to (workspace_id, document)."""
        if not self.client.collection_exists(config.collection_name):
            return []
        flt = _build_filter(workspace_id, document=document)
        points: list[Any] = []
        offset = None
        while True:
            batch, next_offset = self.client.scroll(
                collection_name=config.collection_name,
                scroll_filter=flt,
                limit=256,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )
            points.extend(batch)
            if next_offset is None:
                break
            offset = next_offset
        return points

    def delete_stale_points(
        self,
        config: DenseIndexConfig,
        workspace_id: str,
        document: str,
        active_point_ids: set[str],
    ) -> int:
        """Delete points for (workspace_id, document) that are no longer in active_point_ids."""
        existing = self.list_document_points(config, workspace_id, document)
        stale_ids = [str(pt.id) for pt in existing if str(pt.id) not in active_point_ids]
        if stale_ids:
            self.client.delete(
                collection_name=config.collection_name,
                points_selector=qmodels.PointIdsList(points=stale_ids),
                wait=True,
            )
        return len(stale_ids)

    def delete_document(self, config: DenseIndexConfig, workspace_id: str, document: str) -> int:
        """Delete every point scoped to (workspace_id, document)."""
        existing = self.list_document_points(config, workspace_id, document)
        if not existing:
            return 0
        self.client.delete(
            collection_name=config.collection_name,
            points_selector=qmodels.FilterSelector(filter=_build_filter(workspace_id, document=document)),
            wait=True,
        )
        return len(existing)

    def search(
        self,
        config: DenseIndexConfig,
        workspace_id: str,
        query_vector: list[float],
        *,
        limit: int = 10,
        document: str | None = None,
        evidence_type: str | None = None,
    ) -> list[DenseIndexSearchHit]:
        """Run workspace-filtered cosine similarity search."""
        if not self.client.collection_exists(config.collection_name):
            return []
        flt = _build_filter(workspace_id, document=document, evidence_type=evidence_type)
        res = self.client.query_points(
            collection_name=config.collection_name,
            query=query_vector,
            query_filter=flt,
            limit=limit,
            with_payload=True,
        )
        hits: list[DenseIndexSearchHit] = []
        for pt in res.points:
            p = pt.payload or {}
            hits.append(DenseIndexSearchHit(
                point_id=str(pt.id),
                score=float(pt.score),
                workspace_id=str(p["workspace_id"]),
                document=str(p["document"]),
                input_id=str(p["input_id"]),
                evidence_type=str(p["evidence_type"]),
                source_version=str(p["source_version"]),
                published_version=str(p["published_version"]),
                original_content_sha256=str(p["original_content_sha256"]),
                payload_sha256=str(p["payload_sha256"]),
                heading_path=tuple(p.get("heading_path") or ()),
                page_refs=tuple(int(x) for x in (p.get("page_refs") or ())),
                text=str(p.get("text", "")),
            ))
        return hits

    def close(self) -> None:
        self.client.close()
