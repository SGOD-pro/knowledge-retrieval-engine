"""Combined atomic baseline pipeline orchestrating Phase 1, Phase 2 indexing, datasets, and Knowledge Map."""

from __future__ import annotations

import json
import random
import sqlite3
import time
import uuid
from collections.abc import Callable
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from typing import Any

from aws.payroll import Usage

from phase1.datasets import HeaderPolicy, extract_dataset, load_dataset
from phase2.chunking.service import chunk_document_dir
from phase2.datasets.contracts import DatasetRegistration
from phase2.datasets.discovery import build_dataset_lexical_records
from phase2.datasets.provider import JsonlDatasetProvider
from phase2.datasets.registry import DatasetRegistry
from phase2.embedding.admission import admit_document_inputs, load_document_admission_inputs, load_document_rejections
from phase2.embedding.batch import embed_document
from phase2.embedding.preparation.builder import build_embedding_inputs, encode_manifest
from phase2.embedding.cache import EmbeddingCache
from phase2.embedding.contracts import ApprovedInputGate
from phase2.embedding.persistence import atomic_write_json
from phase2.indexing.contracts import DenseIndexConfig, DocumentIndexResult
from phase2.indexing.lexical_contracts import DocumentLexicalResult, LexicalIndexConfig
from phase2.indexing.lexical_service import index_document_lexical
from phase2.indexing.lexical_store import BM25LexicalIndexStore
from phase2.indexing.service import index_document
from phase2.indexing.store import QdrantDenseIndexStore
from phase2.knowledge_map.builder import build_dataset_map, build_document_map
from phase2.knowledge_map.store import KnowledgeMapStore, StaleKnowledgeMap
from phase2.pipeline.commit_store import PublicationCommitStore
from phase2.pipeline.contracts import (
    AttemptRecord,
    CommitPointer,
    CorruptedArtifactError,
    ExecutionState,
    FailureKind,
    PipelineResult,
    PipelineStage,
    PublicationConflictError,
    ThrottledError,
    TransientStorageError,
    UnauthorizedPublicationError,
    UncertainProviderOutcomeError,
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class _OfflineCacheOnlyClient:
    """Rejects live provider calls while allowing embed_document to reuse verified cache entries."""

    def embed(self, *args: Any, **kwargs: Any) -> Any:
        raise UnauthorizedPublicationError("Live embedding provider calls are disabled in offline pipeline mode")


def classify_failure(exc: BaseException) -> FailureKind:
    if isinstance(exc, (UnauthorizedPublicationError, UncertainProviderOutcomeError)):
        return "permanent"
    if isinstance(exc, (PublicationConflictError, StaleKnowledgeMap)):
        return "conflict"
    if isinstance(exc, CorruptedArtifactError):
        return "corrupted"
    if isinstance(exc, ThrottledError):
        return "throttled"
    if isinstance(exc, (TransientStorageError, sqlite3.OperationalError, TimeoutError, ConnectionError)):
        return "transient"
    return "permanent"


class CombinedBaselinePipeline:
    """Orchestrates staged validation, bounded retries, and atomic baseline commits."""

    def __init__(
        self,
        *,
        commit_store: PublicationCommitStore,
        knowledge_map: KnowledgeMapStore,
        dense_store: QdrantDenseIndexStore | None = None,
        lexical_store: BM25LexicalIndexStore | None = None,
        dataset_registry: DatasetRegistry | None = None,
        dataset_provider: JsonlDatasetProvider | None = None,
        embedding_cache_path: Path | None = None,
        dense_config: DenseIndexConfig | None = None,
        lexical_config: LexicalIndexConfig | None = None,
        max_retries: int = 2,
        base_backoff_s: float = 0.05,
        sleep_fn: Callable[[float], None] = time.sleep,
        rng: random.Random | None = None,
    ) -> None:
        self._commits = commit_store
        self._map = knowledge_map
        self._dense = dense_store
        self._lexical = lexical_store
        self._registry = dataset_registry
        self._provider = dataset_provider
        self._cache_path = embedding_cache_path
        self._dense_config = dense_config or DenseIndexConfig()
        self._lexical_config = lexical_config or LexicalIndexConfig()
        self._max_retries = max(0, min(2, max_retries))
        self._base_backoff_s = base_backoff_s
        self._sleep = sleep_fn
        self._rng = rng or random.Random(0)

    def _backoff(self, attempt_idx: int) -> float:
        if self._base_backoff_s <= 0:
            return 0.0
        delay = self._base_backoff_s * (2**attempt_idx)
        jitter = self._rng.uniform(0.0, delay * 0.25)
        self._sleep(delay + jitter)
        return round((delay + jitter) * 1000.0, 2)

    def _rollback_indexes(
        self,
        workspace_id: str,
        search_key: str,
        *,
        prev_dense_gen: str | None,
        new_dense_gen: str | None,
        prev_bm25_gen: str | None,
        new_bm25_gen: str | None,
    ) -> None:
        if self._dense is not None and new_dense_gen is not None:
            with self._dense.document_lock(workspace_id, search_key):
                if prev_dense_gen is not None:
                    self._dense.activate_generation(workspace_id, search_key, prev_dense_gen)
                    self._dense.delete_stale_generations(self._dense_config, workspace_id, search_key, prev_dense_gen)
                else:
                    self._dense.deactivate_document(workspace_id, search_key)
                    self._dense.delete_document(self._dense_config, workspace_id, search_key)
        if self._lexical is not None and new_bm25_gen is not None:
            with self._lexical.document_lock(workspace_id, search_key):
                if prev_bm25_gen is not None:
                    self._lexical.activate_generation(workspace_id, search_key, prev_bm25_gen)
                    self._lexical.delete_stale_generations(workspace_id, search_key, prev_bm25_gen)
                else:
                    self._lexical.deactivate_and_delete(workspace_id, search_key)

    def publish_document(
        self,
        doc_dir: Path,
        *,
        workspace_id: str,
        gate: ApprovedInputGate | None = None,
        allow_degraded_lexical: bool = True,
        authorized: bool = True,
        stage_runner: Callable[[ExecutionState], None] | None = None,
        regenerator: Callable[[PipelineStage], None] | None = None,
    ) -> PipelineResult:
        """Run or resume combined document publication with bounded retry and atomic commit."""
        if not workspace_id.strip():
            raise UnauthorizedPublicationError("workspace_id is required")
        if not authorized:
            raise UnauthorizedPublicationError("Workspace publication authorization denied")

        blocks_path = doc_dir / "blocks.json"
        if not blocks_path.is_file():
            raise CorruptedArtifactError(f"Missing blocks.json in {doc_dir}")
        blocks = json.loads(blocks_path.read_text(encoding="utf-8"))
        document_id = str(blocks.get("document_id") or doc_dir.name)
        source_version = str(blocks.get("source_version") or "")
        published_version = str(blocks.get("published_version") or "")
        if not source_version or not published_version:
            raise ValueError(f"Missing source/published version in {blocks_path}")

        pub_id = uuid.uuid4().hex[:16]
        state = self._commits.load_execution_state(workspace_id, document_id, source_version, published_version)
        if state is None:
            state = ExecutionState(
                workspace_id=workspace_id,
                document_id=document_id,
                source_version=source_version,
                published_version=published_version,
                publication_id=pub_id,
                kind="document",
                artifact_dir=str(doc_dir.resolve()),
                updated_at=_utc_now(),
            )
            self._commits.save_execution_state(state)

        previous_pointer = self._commits.get_pointer(workspace_id, document_id)
        prev_pub_id = previous_pointer.publication_id if previous_pointer else None
        timings: dict[str, float] = {}
        attempts: list[AttemptRecord] = list(state.attempts)
        current_stage: PipelineStage = "chunking"

        for attempt_num in range(1, self._max_retries + 2):
            prev_dense_gen = self._dense.get_active_generation(workspace_id, doc_dir.name) if self._dense else None
            prev_bm25_gen = self._lexical.get_active_generation(workspace_id, doc_dir.name) if self._lexical else None
            new_dense_gen: str | None = None
            new_bm25_gen: str | None = None
            try:
                if stage_runner is not None:
                    stage_runner(state)

                current_stage = "chunking"
                if "chunking" not in state.completed_stages:
                    t0 = time.perf_counter()
                    if not (doc_dir / "chunked.json").is_file():
                        chunk_document_dir(doc_dir)
                    if not (doc_dir / "embedding_inputs.json").is_file():
                        chunked_bytes = (doc_dir / "chunked.json").read_bytes()
                        chunked_obj = json.loads(chunked_bytes)
                        manifest = build_embedding_inputs(
                            chunked_obj,
                            artifact_sha256=sha256(chunked_bytes).hexdigest(),
                            integrity="chunked.json",
                        )
                        (doc_dir / "embedding_inputs.json").write_bytes(encode_manifest(manifest))
                    timings["chunking"] = round((time.perf_counter() - t0) * 1000.0, 2)
                    state.completed_stages.append("chunking")
                    state.updated_at = _utc_now()
                    self._commits.save_execution_state(state)

                current_stage = "embedding_preparation"
                if "embedding_preparation" not in state.completed_stages:
                    t0 = time.perf_counter()
                    load_document_admission_inputs(doc_dir)
                    load_document_rejections(doc_dir)
                    timings["embedding_preparation"] = round((time.perf_counter() - t0) * 1000.0, 2)
                    state.completed_stages.append("embedding_preparation")
                    state.updated_at = _utc_now()
                    self._commits.save_execution_state(state)

                current_stage = "embedding_generation"
                dense_result: DocumentIndexResult | None = None
                limitations: list[str] = []
                if "embedding_generation" not in state.completed_stages:
                    t0 = time.perf_counter()
                    readiness_ok = (doc_dir / "embedding_readiness.json").is_file() and (
                        doc_dir / "embedding_payloads.json"
                    ).is_file()
                    if not readiness_ok and self._cache_path is not None:
                        emb_res = embed_document(
                            doc_dir,
                            workspace_id=workspace_id,
                            cache=EmbeddingCache.load(self._cache_path),
                            cache_path=self._cache_path,
                            gate=gate,
                            execute=False,
                            client=_OfflineCacheOnlyClient(),  # type: ignore[arg-type]
                            readiness_dir=doc_dir.parent,
                        )
                        if any(r.status == "planned" for r in emb_res.records):
                            # Remove planned-only readiness so dense indexing is not attempted on unembedded inputs.
                            (doc_dir / "embedding_readiness.json").unlink(missing_ok=True)
                            (doc_dir / "embedding_payloads.json").unlink(missing_ok=True)
                    timings["embedding_generation"] = round((time.perf_counter() - t0) * 1000.0, 2)
                    state.completed_stages.append("embedding_generation")
                    state.updated_at = _utc_now()
                    self._commits.save_execution_state(state)

                current_stage = "dense_indexing"
                if self._dense is not None and self._cache_path is not None and (
                    doc_dir / "embedding_readiness.json"
                ).is_file():
                    t0 = time.perf_counter()
                    cache = EmbeddingCache.load(self._cache_path)
                    dense_result = index_document(
                        doc_dir, workspace_id=workspace_id, cache=cache, store=self._dense, config=self._dense_config,
                        cleanup_stale=False,
                    )
                    new_dense_gen = dense_result.index_generation or None
                    timings["dense_indexing"] = round((time.perf_counter() - t0) * 1000.0, 2)
                elif not allow_degraded_lexical:
                    raise ValueError("Dense indexing is required and unavailable")
                else:
                    limitations.append("dense_publication_unavailable")

                current_stage = "bm25_indexing"
                bm25_result: DocumentLexicalResult | None = None
                if self._lexical is not None:
                    t0 = time.perf_counter()
                    bm25_result = index_document_lexical(
                        doc_dir, workspace_id=workspace_id, store=self._lexical, config=self._lexical_config, gate=gate,
                        cleanup_stale=False,
                    )
                    new_bm25_gen = bm25_result.index_generation or None
                    timings["bm25_indexing"] = round((time.perf_counter() - t0) * 1000.0, 2)

                current_stage = "knowledge_map"
                t0 = time.perf_counter()
                doc_map = build_document_map(
                    doc_dir,
                    workspace_id=workspace_id,
                    dense_result=dense_result,
                    dense_store=self._dense,
                    dense_config=self._dense_config,
                    lexical_result=bm25_result,
                    lexical_store=self._lexical,
                )
                staged_map = self._map.stage(doc_map)
                summary = self._map.publish(staged_map)
                timings["knowledge_map"] = round((time.perf_counter() - t0) * 1000.0, 2)

                current_stage = "commit"
                t0 = time.perf_counter()
                degraded = dense_result is None or dense_result.status == "UNAVAILABLE"
                pointer = CommitPointer(
                    workspace_id=workspace_id,
                    document_id=document_id,
                    search_key=doc_dir.name,
                    source_version=source_version,
                    published_version=published_version,
                    publication_id=state.publication_id,
                    kind="document",
                    status="DEGRADED" if degraded else "ACTIVE",
                    artifact_dir=str(doc_dir.resolve()),
                    dense_generation=new_dense_gen,
                    dense_status=dense_result.status if dense_result else "UNAVAILABLE",
                    dense_digest=dense_result.index_sha256 if dense_result else None,
                    bm25_generation=new_bm25_gen,
                    bm25_status=bm25_result.status if bm25_result else "UNAVAILABLE",
                    bm25_digest=bm25_result.index_sha256 if bm25_result else None,
                    knowledge_map_revision=staged_map.prior_revision + 1,
                    knowledge_map_digest=sha256(doc_map.model_dump_json().encode()).hexdigest(),
                    limitations=tuple(dict.fromkeys([*limitations, *doc_map.limitations])),
                    committed_at=_utc_now(),
                )
                committed = self._commits.commit(pointer, expected_previous_publication_id=prev_pub_id)
                if self._dense is not None and new_dense_gen is not None:
                    with self._dense.document_lock(workspace_id, doc_dir.name):
                        self._dense.delete_stale_generations(self._dense_config, workspace_id, doc_dir.name, new_dense_gen)
                if self._lexical is not None and new_bm25_gen is not None:
                    with self._lexical.document_lock(workspace_id, doc_dir.name):
                        self._lexical.delete_stale_generations(workspace_id, doc_dir.name, new_bm25_gen)
                timings["commit"] = round((time.perf_counter() - t0) * 1000.0, 2)
                state.status = "COMMITTED"
                state.updated_at = _utc_now()
                self._commits.save_execution_state(state)
                return PipelineResult(
                    status="DEGRADED" if degraded else "PUBLISHED",
                    commit_pointer=committed,
                    previous_pointer=previous_pointer,
                    knowledge_map_summary=summary,
                    dense_result=dense_result,
                    bm25_result=bm25_result,
                    dataset_registration=None,
                    stage_timings_ms=timings,
                    attempts=tuple(attempts),
                    limitations=committed.limitations,
                )
            except Exception as exc:
                self._rollback_indexes(
                    workspace_id,
                    doc_dir.name,
                    prev_dense_gen=prev_dense_gen,
                    new_dense_gen=new_dense_gen,
                    prev_bm25_gen=prev_bm25_gen,
                    new_bm25_gen=new_bm25_gen,
                )
                kind = classify_failure(exc)
                if kind == "corrupted" and current_stage in state.completed_stages:
                    state.completed_stages.remove(current_stage)
                can_retry = attempt_num <= self._max_retries and kind in {"transient", "throttled", "conflict", "corrupted"}
                backoff_ms = self._backoff(attempt_num - 1) if can_retry else 0.0
                record = AttemptRecord(
                    attempt=attempt_num,
                    stage=current_stage,
                    failure_kind=kind,
                    reason=str(exc),
                    backoff_ms=backoff_ms,
                    timestamp=_utc_now(),
                )
                attempts.append(record)
                state.attempts = attempts
                state.failed_stage = current_stage
                state.failure_kind = kind
                state.failure_reason = str(exc)
                state.status = "IN_PROGRESS" if can_retry else "FAILED"
                state.updated_at = _utc_now()
                self._commits.save_execution_state(state)
                if not can_retry:
                    return PipelineResult(
                        status="FAILED",
                        commit_pointer=previous_pointer,
                        previous_pointer=previous_pointer,
                        knowledge_map_summary=None,
                        dense_result=None,
                        bm25_result=None,
                        dataset_registration=None,
                        stage_timings_ms=timings,
                        attempts=tuple(attempts),
                        failed_stage=current_stage,
                        failure_kind=kind,
                        failure_reason=str(exc),
                    )
                if kind == "conflict":
                    previous_pointer = self._commits.get_pointer(workspace_id, document_id)
                    prev_pub_id = previous_pointer.publication_id if previous_pointer else None
                if kind == "corrupted" and regenerator is not None:
                    regenerator(current_stage)
        raise AssertionError("Unreachable retry termination")

    def publish_dataset(
        self,
        *,
        workspace_id: str,
        document_id: str,
        source_path: Path | None = None,
        artifact_dir: Path | None = None,
        artifact_output_root: Path | None = None,
        source_version: str | None = None,
        header_policy: HeaderPolicy = "auto",
        sheet_header_policies: dict[str | int, HeaderPolicy] | None = None,
        schema_authorized: bool = True,
        authorized: bool = True,
    ) -> PipelineResult:
        """Extract/verify, register, index BM25, map, and atomically commit a dataset."""
        if not workspace_id.strip():
            raise UnauthorizedPublicationError("workspace_id is required")
        if not authorized:
            raise UnauthorizedPublicationError("Workspace dataset publication authorization denied")
        if self._registry is None or self._provider is None:
            raise ValueError("Dataset publication requires DatasetRegistry and JsonlDatasetProvider")

        timings: dict[str, float] = {}
        t0 = time.perf_counter()
        if artifact_dir is None:
            if source_path is None or artifact_output_root is None:
                raise ValueError("Dataset publication requires artifact_dir or (source_path, artifact_output_root)")
            artifact = extract_dataset(
                source_path,
                artifact_output_root,
                workspace_id=workspace_id,
                document_id=document_id,
                source_version=source_version,
                header_policy=header_policy,
                sheet_header_policies=sheet_header_policies,
                schema_authorized=schema_authorized,
                include_samples=False,
            )
            resolved_dir = artifact.directory
            resolved_version = artifact.manifest.source_version
        else:
            if source_version is None:
                raise ValueError("source_version is required when registering an existing artifact_dir")
            artifact = load_dataset(
                artifact_dir, workspace_id=workspace_id, document_id=document_id, source_version=source_version,
            )
            resolved_dir = artifact.directory
            resolved_version = source_version
        timings["phase1_extraction"] = round((time.perf_counter() - t0) * 1000.0, 2)

        previous_pointer = self._commits.get_pointer(workspace_id, document_id)
        prev_pub_id = previous_pointer.publication_id if previous_pointer else None
        t0 = time.perf_counter()
        reg = self._registry.register(
            resolved_dir, workspace_id=workspace_id, document_id=document_id, source_version=resolved_version,
        )
        timings["dataset_registration"] = round((time.perf_counter() - t0) * 1000.0, 2)

        prev_bm25_gen = self._lexical.get_active_generation(workspace_id, document_id) if self._lexical else None
        new_bm25_gen: str | None = None
        bm25_result: DocumentLexicalResult | None = None
        try:
            if self._lexical is not None:
                t0 = time.perf_counter()
                gen_id = uuid.uuid4().hex[:16]
                records = build_dataset_lexical_records(reg, index_generation=gen_id)
                with self._registry.lock_active_dataset(
                    workspace_id,
                    reg.dataset_id,
                    artifact_id=reg.artifact_id,
                    source_version=reg.source_version,
                    published_generation=reg.published_generation,
                ):
                    with self._lexical.document_lock(workspace_id, document_id):
                        self._lexical.stage_generation(workspace_id, document_id, gen_id, records)
                        self._lexical.activate_generation(workspace_id, document_id, gen_id)
                        new_bm25_gen = gen_id
                        reg = self._registry.set_discovery_readiness(
                            workspace_id,
                            reg.dataset_id,
                            artifact_id=reg.artifact_id,
                            lexical_ready=bool(records),
                            lexical_store=self._lexical,
                            lexical_generation=gen_id,
                        )
                digest_material = "|".join(f"{r.input_id}:{r.payload_sha256}" for r in records)
                bm25_result = DocumentLexicalResult(
                    document=document_id,
                    workspace_id=workspace_id,
                    status="UNAVAILABLE" if not records else ("PARTIAL" if reg.readiness == "PARTIAL" else "INDEXED"),
                    indexed_count=len(records),
                    excluded_rejected_count=0,
                    excluded_unresolved_count=0,
                    excluded_structural_count=sum(1 for s in reg.manifest.sheets if s.coverage == "unavailable"),
                    deleted_stale_count=0,
                    source_version=reg.source_version,
                    published_version=reg.published_generation,
                    index_sha256=sha256(digest_material.encode("utf-8")).hexdigest() if records else None,
                    build_ms=round((time.perf_counter() - t0) * 1000.0, 2),
                    index_generation=gen_id,
                )
                timings["bm25_indexing"] = bm25_result.build_ms

            t0 = time.perf_counter()
            doc_map = build_dataset_map(
                self._registry,
                self._provider,
                workspace_id=workspace_id,
                dataset_id=reg.dataset_id,
                lexical_result=bm25_result,
                lexical_store=self._lexical,
            )
            staged_map = self._map.stage(doc_map)
            summary = self._map.publish(staged_map)
            timings["knowledge_map"] = round((time.perf_counter() - t0) * 1000.0, 2)

            pointer = CommitPointer(
                workspace_id=workspace_id,
                document_id=document_id,
                search_key=document_id,
                source_version=reg.source_version,
                published_version=reg.published_generation,
                publication_id=uuid.uuid4().hex[:16],
                kind="dataset",
                status="DEGRADED",
                artifact_dir=str(resolved_dir),
                dataset_id=reg.dataset_id,
                dataset_artifact_id=reg.artifact_id,
                bm25_generation=new_bm25_gen,
                bm25_status=bm25_result.status if bm25_result else "UNAVAILABLE",
                bm25_digest=bm25_result.index_sha256 if bm25_result else None,
                knowledge_map_revision=staged_map.prior_revision + 1,
                knowledge_map_digest=sha256(doc_map.model_dump_json().encode()).hexdigest(),
                limitations=tuple(dict.fromkeys([*doc_map.limitations, "dense_publication_unavailable"])),
                committed_at=_utc_now(),
            )
            committed = self._commits.commit(pointer, expected_previous_publication_id=prev_pub_id)
            if self._lexical is not None and new_bm25_gen is not None:
                with self._lexical.document_lock(workspace_id, document_id):
                    self._lexical.delete_stale_generations(workspace_id, document_id, new_bm25_gen)
            return PipelineResult(
                status="DEGRADED",
                commit_pointer=committed,
                previous_pointer=previous_pointer,
                knowledge_map_summary=summary,
                dense_result=None,
                bm25_result=bm25_result,
                dataset_registration=reg,
                stage_timings_ms=timings,
                attempts=(),
                limitations=committed.limitations,
            )
        except Exception as exc:
            self._rollback_indexes(
                workspace_id,
                document_id,
                prev_dense_gen=None,
                new_dense_gen=None,
                prev_bm25_gen=prev_bm25_gen,
                new_bm25_gen=new_bm25_gen,
            )
            return PipelineResult(
                status="FAILED",
                commit_pointer=previous_pointer,
                previous_pointer=previous_pointer,
                knowledge_map_summary=None,
                dense_result=None,
                bm25_result=None,
                dataset_registration=reg,
                stage_timings_ms=timings,
                attempts=(AttemptRecord(
                    attempt=1,
                    stage="commit",
                    failure_kind=classify_failure(exc),
                    reason=str(exc),
                    backoff_ms=0.0,
                    timestamp=_utc_now(),
                ),),
                failed_stage="commit",
                failure_kind=classify_failure(exc),
                failure_reason=str(exc),
            )

    def revoke_or_delete(self, workspace_id: str, document_id: str, *, reason: str = "deleted") -> CommitPointer | None:
        """Override prior publication availability across commit pointer, Knowledge Map, registry, and indexes."""
        pointer = self._commits.mark_deleted(workspace_id, document_id, reason=reason)
        search_key = pointer.search_key if pointer else document_id
        self._map.delete(workspace_id, document_id)
        if pointer and pointer.dataset_id and self._registry is not None:
            self._registry.delete_dataset(workspace_id, pointer.dataset_id)
        if self._dense is not None:
            self._dense.deactivate_document(workspace_id, search_key)
            self._dense.delete_document(self._dense_config, workspace_id, search_key)
        if self._lexical is not None:
            self._lexical.deactivate_and_delete(workspace_id, search_key)
        return pointer


__all__ = ["CombinedBaselinePipeline", "classify_failure"]
