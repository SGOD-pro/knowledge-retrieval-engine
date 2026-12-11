"""Verify references to independently published dense and BM25 generations."""

import json
from hashlib import sha256
from pathlib import Path

from phase2.datasets.contracts import DatasetRegistration
from phase2.datasets.discovery import build_dataset_lexical_records
from phase2.indexing.contracts import DenseIndexConfig, DocumentIndexResult
from phase2.indexing.lexical_contracts import DocumentLexicalResult
from phase2.indexing.lexical_store import BM25LexicalIndexStore
from phase2.indexing.store import QdrantDenseIndexStore

from .contracts import IndexRef


def _publication_identity(result, identity: tuple[str, str, str, str]) -> None:
    workspace, search_key, source, published = identity
    if (result.workspace_id, result.document) != (workspace, search_key):
        raise ValueError("Index workspace or document mismatch")
    if result.status != "UNAVAILABLE" and (result.source_version, result.published_version) != (source, published):
        raise ValueError("Index source or publication version mismatch")


def dense_reference(
    identity: tuple[str, str, str, str],
    result: DocumentIndexResult | None,
    store: QdrantDenseIndexStore | None,
    config: DenseIndexConfig | None,
    *,
    doc_dir: Path,
    allow_staged: bool = False,
) -> IndexRef:
    if result is None:
        return IndexRef(reason="dense_publication_unavailable")
    _publication_identity(result, identity)
    if result.status == "UNAVAILABLE":
        return IndexRef(reason=result.reason or "dense_publication_unavailable")
    workspace, key, source, published = identity
    cfg = config or DenseIndexConfig()
    if store is None:
        raise ValueError("Dense index publication requires the active index store")
    with store.document_lock(workspace, key):
        if not allow_staged and store.get_active_generation(workspace, key) != result.index_generation:
            raise ValueError("Stale dense index generation")
        points = store.list_document_points(cfg, workspace, key, index_generation=result.index_generation)
        digest_material = {}
        for point in points:
            values = point.payload or {}
            if tuple(values.get(x) for x in ("workspace_id", "document", "source_version", "published_version",
                                             "index_generation")) != (*identity, result.index_generation):
                raise ValueError("Dense generation contains mismatched records")
            index_id = values.get("input_id")
            if not isinstance(index_id, str) or index_id in digest_material:
                raise ValueError("Invalid dense record identity")
            digest_material[index_id] = {"point_id": point.id, "input_id": index_id,
                                         "payload_sha256": values["payload_sha256"], "source_version": source}
        if len(digest_material) != result.indexed_count:
            raise ValueError("Dense index record count mismatch")
        readiness = json.loads((doc_dir / "embedding_readiness.json").read_bytes())
        if (readiness.get("workspace_id"), readiness.get("document")) != (workspace, key):
            raise ValueError("Dense readiness identity mismatch")
        order = [row["input_id"] for row in readiness["records"] if row["status"] in {"embedded", "cached"}]
        if len(order) != len(digest_material) or set(order) != digest_material.keys():
            raise ValueError("Dense readiness differs from active generation")
        digest = sha256(json.dumps([digest_material[i] for i in order], sort_keys=True).encode()).hexdigest()
        if digest != result.index_sha256:
            raise ValueError("Dense index publication digest mismatch")
    return IndexRef(status=result.status, generation=result.index_generation, digest=result.index_sha256,
                    indexed_count=result.indexed_count)


def lexical_reference(
    identity: tuple[str, str, str, str],
    result: DocumentLexicalResult | None,
    store: BM25LexicalIndexStore | None,
    *,
    dataset: DatasetRegistration | None = None,
    allow_staged: bool = False,
) -> IndexRef:
    if result is None:
        return IndexRef(reason="bm25_publication_unavailable")
    _publication_identity(result, identity)
    if result.status == "UNAVAILABLE":
        return IndexRef(reason=result.reason or "bm25_publication_unavailable")
    workspace, key, _, _ = identity
    if store is None:
        raise ValueError("BM25 publication requires the active index store")
    with store.document_lock(workspace, key):
        if not allow_staged and store.get_active_generation(workspace, key) != result.index_generation:
            raise ValueError("Stale BM25 index generation")
        rows = (
            store.list_generation_records(workspace, key, result.index_generation)
            if allow_staged
            else store.list_active_records(workspace, document=key)
        )
        if len(rows) != result.indexed_count or any(
            (r.workspace_id, r.document, r.source_version, r.published_version, r.index_generation)
            != (*identity, result.index_generation) for r in rows
        ):
            raise ValueError("BM25 publication does not match its active records")
        if dataset is not None:
            if rows != build_dataset_lexical_records(dataset, index_generation=result.index_generation):
                raise ValueError("BM25 publication contains unauthorized dataset schema")
            payload = "|".join(f"{r.input_id}:{r.payload_sha256}" for r in rows).encode()
        else:
            payload = json.dumps([
                {"input_id": r.input_id, "payload_sha256": r.payload_sha256, "source_version": r.source_version}
                for r in rows
            ], sort_keys=True).encode("utf-8")
        if sha256(payload).hexdigest() != result.index_sha256:
            raise ValueError("BM25 publication digest mismatch")
    return IndexRef(status=result.status, generation=result.index_generation, digest=result.index_sha256,
                    indexed_count=result.indexed_count)
