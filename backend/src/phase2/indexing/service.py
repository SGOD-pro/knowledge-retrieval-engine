"""Phase 2 dense vector indexing, deletion, and workspace-isolated cosine search."""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from typing import Any

from phase2.embedding.cache import EmbeddingCache, embedding_cache_key
from phase2.embedding.persistence import atomic_write_json
from phase2.embedding.titan import validate_embedding_vector
from phase2.indexing.contracts import (
    DenseIndexConfig,
    DenseIndexRecord,
    DenseIndexSearchHit,
    DenseIndexStatus,
    DocumentIndexResult,
    WorkspaceIndexReport,
)
from phase2.indexing.store import QdrantDenseIndexStore, deterministic_point_id


def _load_validated_document_records(
    doc_dir: Path,
    *,
    workspace_id: str,
    cache: EmbeddingCache,
    cfg: DenseIndexConfig,
    generation_id: str,
) -> tuple[dict[str, Any], list[DenseIndexRecord], dict[str, list[float]]]:
    readiness_path = doc_dir / "embedding_readiness.json"
    payloads_path = doc_dir / "embedding_payloads.json"
    if not readiness_path.is_file() or not payloads_path.is_file():
        raise ValueError(f"missing_embedding_artifacts:{doc_dir.name}")

    readiness = json.loads(readiness_path.read_text(encoding="utf-8"))
    if readiness.get("workspace_id") != workspace_id:
        raise ValueError(f"workspace_id_mismatch:{doc_dir.name}:{readiness.get('workspace_id')}!={workspace_id}")
    if (
        readiness.get("model_id") != cfg.model_id
        or readiness.get("dimensions") != cfg.dimensions
        or readiness.get("normalize") != cfg.normalize
    ):
        raise ValueError(f"model_config_mismatch:{doc_dir.name}")

    payloads = json.loads(payloads_path.read_text(encoding="utf-8"))
    payload_by_id = {str(p["input_id"]): p for p in payloads}

    records: list[DenseIndexRecord] = []
    vectors_by_key: dict[str, list[float]] = {}
    for outcome in readiness.get("records", []):
        if outcome.get("status") not in ("embedded", "cached"):
            continue
        iid = str(outcome["input_id"])
        p = payload_by_id.get(iid)
        if p is None:
            raise ValueError(f"missing_payload_record:{doc_dir.name}:{iid}")

        text = str(p["text"])
        psha = str(p["payload_sha256"])
        if sha256(text.encode("utf-8")).hexdigest() != psha:
            raise ValueError(f"payload_sha256_mismatch:{iid}")
        if psha != outcome.get("payload_sha256"):
            raise ValueError(f"outcome_payload_mismatch:{iid}")

        sver = str(p.get("source_version") or "")
        pver = str(p.get("published_version") or "")
        if not sver or not pver:
            raise ValueError(f"missing_provenance:{iid}")

        expected_key = embedding_cache_key(
            workspace_id=workspace_id,
            model_id=cfg.model_id,
            dimensions=cfg.dimensions,
            normalize=cfg.normalize,
            content_sha256=psha,
            source_version=sver,
        )
        if expected_key != outcome.get("cache_key"):
            raise ValueError(f"cache_key_mismatch:{iid}")

        entry = cache.get(expected_key)
        if entry is None:
            raise ValueError(f"missing_cached_vector:{iid}:{expected_key}")
        if (
            entry.workspace_id != workspace_id
            or entry.model_id != cfg.model_id
            or entry.dimensions != cfg.dimensions
            or entry.normalize != cfg.normalize
            or entry.content_sha256 != psha
            or entry.source_version != sver
        ):
            raise ValueError(f"cache_entry_identity_mismatch:{iid}")

        if expected_key not in vectors_by_key:
            validated = validate_embedding_vector(
                list(entry.vector),
                expected_dimensions=cfg.dimensions,
                normalize=cfg.normalize,
            )
            vectors_by_key[expected_key] = list(validated)

        records.append(DenseIndexRecord(
            point_id=deterministic_point_id(workspace_id, doc_dir.name, iid, generation_id),
            workspace_id=workspace_id,
            document=doc_dir.name,
            input_id=iid,
            evidence_type=str(p["type"]),
            admission_tier=str(p["admission_tier"]),
            original_content_sha256=str(p["original_content_sha256"]),
            payload_sha256=psha,
            sanitized=bool(p.get("sanitized", False)),
            source_version=sver,
            published_version=pver,
            heading_path=tuple(str(h) for h in (p.get("heading_path") or ())),
            page_refs=tuple(int(pg) for pg in (p.get("page_refs") or ())),
            text=text,
            cache_key=expected_key,
            model_id=cfg.model_id,
            dimensions=cfg.dimensions,
            normalize=cfg.normalize,
            index_generation=generation_id,
        ))

    return readiness, records, vectors_by_key


def index_document(
    doc_dir: Path,
    *,
    workspace_id: str,
    cache: EmbeddingCache,
    store: QdrantDenseIndexStore,
    config: DenseIndexConfig | None = None,
    index_state_dir: Path | None = None,
    activate: bool = True,
    cleanup_stale: bool = True,
    generation_id: str | None = None,
) -> DocumentIndexResult:
    """Atomically publish a new generation of verified vectors without exposing unpublished data."""
    cfg = config or DenseIndexConfig()
    t0 = time.perf_counter()
    generation_id = generation_id or uuid.uuid4().hex[:16]
    readiness, records, vectors_by_key = _load_validated_document_records(
        doc_dir, workspace_id=workspace_id, cache=cache, cfg=cfg, generation_id=generation_id,
    )
    rej_cnt = int(readiness.get("rejected_count", 0))
    unres_cnt = int(readiness.get("genuine_unresolved_count", 0))
    fail_cnt = int(readiness.get("failed_count", 0))
    src_ver = records[0].source_version if records else ""
    pub_ver = records[0].published_version if records else ""

    with store.document_lock(workspace_id, doc_dir.name):
        # 1. Stage new generation into Qdrant while previous active generation remains intact.
        store.upsert_records(cfg, records, vectors_by_key)
        stored_points = store.list_document_points(
            cfg, workspace_id, doc_dir.name, index_generation=generation_id,
        )
        if len(stored_points) != len(records):
            raise RuntimeError(f"Dense index verification mismatch for {doc_dir.name}: {len(stored_points)} != {len(records)}")

        # 2. Atomically flip active generation when requested so readers only ever see complete generations.
        if activate:
            store.activate_generation(workspace_id, doc_dir.name, generation_id)

        if not records:
            status: DenseIndexStatus = "UNAVAILABLE"
        elif readiness.get("readiness_status") == "READY" and rej_cnt == 0 and unres_cnt == 0 and fail_cnt == 0:
            status = "INDEXED"
        else:
            status = "PARTIAL"

        digest_payload = [
            {"point_id": r.point_id, "input_id": r.input_id, "payload_sha256": r.payload_sha256, "source_version": r.source_version}
            for r in records
        ]
        index_sha = sha256(json.dumps(digest_payload, sort_keys=True).encode("utf-8")).hexdigest()

        # 3. Clean up superseded generations after atomic activation when requested.
        deleted_stale = (
            store.delete_stale_generations(cfg, workspace_id, doc_dir.name, generation_id)
            if activate and cleanup_stale
            else 0
        )

        result = DocumentIndexResult(
            document=doc_dir.name,
            workspace_id=workspace_id,
            status=status,
            indexed_count=len(records),
            unique_vectors_count=len(vectors_by_key),
            deduplicated_count=max(0, len(records) - len(vectors_by_key)),
            excluded_rejected_count=rej_cnt,
            excluded_unresolved_count=unres_cnt,
            excluded_failed_count=fail_cnt,
            deleted_stale_count=deleted_stale,
            source_version=src_ver,
            published_version=pub_ver,
            index_sha256=index_sha,
            build_ms=round((time.perf_counter() - t0) * 1000.0, 3),
            index_generation=generation_id,
        )
        if index_state_dir is not None:
            atomic_write_json(index_state_dir / doc_dir.name / "dense_index_manifest.json", asdict(result))
        return result


def index_workspace(
    output_dir: Path,
    *,
    workspace_id: str,
    cache: EmbeddingCache,
    store: QdrantDenseIndexStore,
    config: DenseIndexConfig | None = None,
    index_state_dir: Path | None = None,
) -> WorkspaceIndexReport:
    """Index all documents with persisted embedding artifacts in output_dir."""
    cfg = config or DenseIndexConfig()
    t0 = time.perf_counter()
    doc_dirs = sorted(p.parent for p in output_dir.glob("*/embedding_readiness.json"))
    results = [
        index_document(
            d, workspace_id=workspace_id, cache=cache, store=store,
            config=cfg, index_state_dir=index_state_dir,
        )
        for d in doc_dirs
    ]
    return WorkspaceIndexReport(
        workspace_id=workspace_id,
        collection_name=cfg.collection_name,
        model_id=cfg.model_id,
        dimensions=cfg.dimensions,
        total_documents=len(results),
        indexed_documents=sum(1 for r in results if r.status == "INDEXED"),
        partial_documents=sum(1 for r in results if r.status == "PARTIAL"),
        unavailable_documents=sum(1 for r in results if r.status == "UNAVAILABLE"),
        total_indexed_records=sum(r.indexed_count for r in results),
        total_unique_vectors=sum(r.unique_vectors_count for r in results),
        total_deduplicated_records=sum(r.deduplicated_count for r in results),
        total_excluded_rejected=sum(r.excluded_rejected_count for r in results),
        total_excluded_unresolved=sum(r.excluded_unresolved_count for r in results),
        total_excluded_failed=sum(r.excluded_failed_count for r in results),
        total_deleted_stale=sum(r.deleted_stale_count for r in results),
        build_ms=round((time.perf_counter() - t0) * 1000.0, 3),
        documents=tuple(results),
    )


def remove_document_from_index(
    workspace_id: str,
    document: str,
    *,
    store: QdrantDenseIndexStore,
    config: DenseIndexConfig | None = None,
    index_state_dir: Path | None = None,
) -> int:
    """Atomically deactivate and delete all dense index points and manifest for a removed source."""
    cfg = config or DenseIndexConfig()
    with store.document_lock(workspace_id, document):
        store.deactivate_document(workspace_id, document)
        deleted = store.delete_document(cfg, workspace_id, document)
        if index_state_dir is not None:
            manifest_path = index_state_dir / document / "dense_index_manifest.json"
            manifest_path.unlink(missing_ok=True)
        return deleted


def search_dense_index(
    query_vector: list[float] | tuple[float, ...],
    *,
    workspace_id: str,
    store: QdrantDenseIndexStore,
    config: DenseIndexConfig | None = None,
    limit: int = 10,
    document: str | None = None,
    evidence_type: str | None = None,
    allowed_generations: list[str] | None = None,
) -> list[DenseIndexSearchHit]:
    """Validate query vector dimensions/normalization and run workspace-isolated cosine search."""
    cfg = config or DenseIndexConfig()
    validated = validate_embedding_vector(
        list(query_vector),
        expected_dimensions=cfg.dimensions,
        normalize=cfg.normalize,
    )
    return store.search(
        cfg,
        workspace_id,
        list(validated),
        limit=limit,
        document=document,
        evidence_type=evidence_type,
        allowed_generations=allowed_generations,
    )
