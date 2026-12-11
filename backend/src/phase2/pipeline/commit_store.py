"""Durable authoritative commit pointer store and snapshot-consistent readers."""

from __future__ import annotations

import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from phase2.datasets.contracts import RecordPage, SheetProfile
from phase2.datasets.provider import JsonlDatasetProvider
from phase2.indexing.contracts import DenseIndexConfig, DenseIndexSearchHit
from phase2.indexing.lexical_contracts import LexicalSearchHit
from phase2.indexing.lexical_service import search_lexical_index
from phase2.indexing.lexical_store import BM25LexicalIndexStore
from phase2.indexing.service import search_dense_index
from phase2.indexing.store import QdrantDenseIndexStore
from phase2.knowledge_map.contracts import SourceSummary
from phase2.knowledge_map.store import KnowledgeMapStore
from phase2.pipeline.contracts import (
    CommitPointer,
    ExecutionState,
    PublicationConflictError,
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class PublicationCommitStore:
    """SQLite WAL store holding the single authoritative commit pointer per (workspace, document)."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        if str(db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False, isolation_level=None, timeout=10)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            if str(db_path) != ":memory:":
                self._conn.execute("PRAGMA journal_mode = WAL")
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS commit_pointers_v1 (
                    workspace_id TEXT NOT NULL,
                    document_id TEXT NOT NULL,
                    pointer_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (workspace_id, document_id)
                );
                CREATE TABLE IF NOT EXISTS execution_states_v1 (
                    workspace_id TEXT NOT NULL,
                    document_id TEXT NOT NULL,
                    source_version TEXT NOT NULL,
                    published_version TEXT NOT NULL,
                    state_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (workspace_id, document_id, source_version, published_version)
                );
                CREATE TABLE IF NOT EXISTS reader_pins_v1 (
                    pin_id TEXT PRIMARY KEY,
                    workspace_id TEXT NOT NULL,
                    document_id TEXT NOT NULL,
                    generation TEXT NOT NULL,
                    pinned_at TEXT NOT NULL
                );
                """
            )

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def get_pointer(self, workspace_id: str, document_id: str) -> CommitPointer | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT pointer_json FROM commit_pointers_v1 WHERE workspace_id=? AND document_id=?",
                (workspace_id, document_id),
            ).fetchone()
            return None if row is None else CommitPointer.model_validate_json(row["pointer_json"])

    def list_active_pointers(self, workspace_id: str) -> tuple[CommitPointer, ...]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT pointer_json FROM commit_pointers_v1 WHERE workspace_id=? ORDER BY document_id",
                (workspace_id,),
            ).fetchall()
            pointers = [CommitPointer.model_validate_json(r["pointer_json"]) for r in rows]
            return tuple(p for p in pointers if p.status != "DELETED")

    def commit(
        self,
        pointer: CommitPointer,
        *,
        expected_previous_publication_id: str | None = None,
        expected_fence_revision: int | None = None,
    ) -> CommitPointer:
        """Atomically publish the single authoritative commit pointer using CAS + monotonic fencing."""
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                row = self._conn.execute(
                    "SELECT pointer_json FROM commit_pointers_v1 WHERE workspace_id=? AND document_id=?",
                    (pointer.workspace_id, pointer.document_id),
                ).fetchone()
                current = None if row is None else CommitPointer.model_validate_json(row["pointer_json"])
                current_pub_id = None if current is None else current.publication_id
                current_fence = 0 if current is None else current.fence_revision
                if expected_fence_revision is not None and current_fence != expected_fence_revision:
                    raise PublicationConflictError(
                        f"Fencing revision conflict for {pointer.workspace_id}:{pointer.document_id}: "
                        f"expected fence {expected_fence_revision}, found {current_fence} "
                        f"(status={current.status if current else 'NONE'})"
                    )
                if expected_previous_publication_id != current_pub_id:
                    raise PublicationConflictError(
                        f"Concurrent publication conflict for {pointer.workspace_id}:{pointer.document_id}: "
                        f"expected {expected_previous_publication_id!r}, found {current_pub_id!r}"
                    )
                next_pointer = pointer.model_copy(update={"fence_revision": current_fence + 1})
                self._conn.execute(
                    """
                    INSERT INTO commit_pointers_v1 (workspace_id, document_id, pointer_json, updated_at)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(workspace_id, document_id) DO UPDATE SET
                        pointer_json=excluded.pointer_json,
                        updated_at=excluded.updated_at
                    """,
                    (next_pointer.workspace_id, next_pointer.document_id, next_pointer.model_dump_json(), _utc_now()),
                )
                self._conn.commit()
                return next_pointer
            except BaseException:
                self._conn.rollback()
                raise

    def mark_deleted(
        self,
        workspace_id: str,
        document_id: str,
        *,
        reason: str = "deleted",
    ) -> CommitPointer:
        """Atomically fence and override any prior or in-flight publication with a DELETED tombstone."""
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                row = self._conn.execute(
                    "SELECT pointer_json FROM commit_pointers_v1 WHERE workspace_id=? AND document_id=?",
                    (workspace_id, document_id),
                ).fetchone()
                now = _utc_now()
                if row is None:
                    tombstone = CommitPointer(
                        workspace_id=workspace_id,
                        document_id=document_id,
                        search_key=document_id,
                        source_version="",
                        published_version="",
                        publication_id=f"deleted:{document_id}:1",
                        kind="document",
                        status="DELETED",
                        fence_revision=1,
                        limitations=(reason,),
                        committed_at=now,
                    )
                else:
                    prev = CommitPointer.model_validate_json(row["pointer_json"])
                    next_fence = prev.fence_revision + 1
                    tombstone = prev.model_copy(
                        update={
                            "status": "DELETED",
                            "publication_id": f"deleted:{document_id}:{next_fence}",
                            "fence_revision": next_fence,
                            "dense_generation": None,
                            "dense_status": "UNAVAILABLE",
                            "dense_digest": None,
                            "bm25_generation": None,
                            "bm25_status": "UNAVAILABLE",
                            "bm25_digest": None,
                            "limitations": (reason,),
                            "committed_at": now,
                        }
                    )
                self._conn.execute(
                    """
                    INSERT INTO commit_pointers_v1 (workspace_id, document_id, pointer_json, updated_at)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(workspace_id, document_id) DO UPDATE SET
                        pointer_json=excluded.pointer_json,
                        updated_at=excluded.updated_at
                    """,
                    (workspace_id, document_id, tombstone.model_dump_json(), now),
                )
                self._conn.commit()
                return tombstone
            except BaseException:
                self._conn.rollback()
                raise

    def save_execution_state(self, state: ExecutionState) -> None:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    INSERT INTO execution_states_v1
                        (workspace_id, document_id, source_version, published_version, state_json, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(workspace_id, document_id, source_version, published_version) DO UPDATE SET
                        state_json=excluded.state_json,
                        updated_at=excluded.updated_at
                    """,
                    (
                        state.workspace_id,
                        state.document_id,
                        state.source_version,
                        state.published_version,
                        state.model_dump_json(),
                        _utc_now(),
                    ),
                )
                self._conn.commit()
            except BaseException:
                self._conn.rollback()
                raise

    def load_execution_state(
        self,
        workspace_id: str,
        document_id: str,
        source_version: str,
        published_version: str,
    ) -> ExecutionState | None:
        with self._lock:
            row = self._conn.execute(
                """
                SELECT state_json FROM execution_states_v1
                WHERE workspace_id=? AND document_id=? AND source_version=? AND published_version=?
                """,
                (workspace_id, document_id, source_version, published_version),
            ).fetchone()
            return None if row is None else ExecutionState.model_validate_json(row["state_json"])

    def pin_generation(self, pin_id: str, workspace_id: str, document_id: str, generation: str) -> None:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    INSERT INTO reader_pins_v1 (pin_id, workspace_id, document_id, generation, pinned_at)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(pin_id) DO UPDATE SET generation=excluded.generation, pinned_at=excluded.pinned_at
                    """,
                    (pin_id, workspace_id, document_id, generation, _utc_now()),
                )
                self._conn.commit()
            except BaseException:
                self._conn.rollback()
                raise

    def unpin_generation(self, pin_id: str) -> None:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute("DELETE FROM reader_pins_v1 WHERE pin_id=?", (pin_id,))
                self._conn.commit()
            except BaseException:
                self._conn.rollback()
                raise

    def protected_generations(self, workspace_id: str, document_id: str) -> set[str]:
        """Return committed, in-progress staged, and reader-pinned generations that must not be deleted."""
        with self._lock:
            protected: set[str] = set()
            pointer = self.get_pointer(workspace_id, document_id)
            if pointer is not None:
                if pointer.dense_generation:
                    protected.add(pointer.dense_generation)
                if pointer.bm25_generation:
                    protected.add(pointer.bm25_generation)
            for row in self._conn.execute(
                "SELECT generation FROM reader_pins_v1 WHERE workspace_id=? AND document_id=?",
                (workspace_id, document_id),
            ).fetchall():
                protected.add(str(row["generation"]))
            for row in self._conn.execute(
                "SELECT state_json FROM execution_states_v1 WHERE workspace_id=? AND document_id=?",
                (workspace_id, document_id),
            ).fetchall():
                st = ExecutionState.model_validate_json(row["state_json"])
                if st.status == "IN_PROGRESS":
                    if st.staged_dense_gen:
                        protected.add(st.staged_dense_gen)
                    if st.staged_bm25_gen:
                        protected.add(st.staged_bm25_gen)
            return protected


class CommittedSnapshotReader:
    """Resolves Knowledge Map, Dense, BM25, and Dataset reads strictly through CommitPointer."""

    def __init__(
        self,
        commit_store: PublicationCommitStore,
        *,
        knowledge_map: KnowledgeMapStore,
        dense_store: QdrantDenseIndexStore | None = None,
        lexical_store: BM25LexicalIndexStore | None = None,
        dataset_provider: JsonlDatasetProvider | None = None,
        dense_config: DenseIndexConfig | None = None,
    ) -> None:
        self._commits = commit_store
        self._map = knowledge_map
        self._dense = dense_store
        self._lexical = lexical_store
        self._provider = dataset_provider
        self._dense_config = dense_config or DenseIndexConfig()

    def get_source(self, workspace_id: str, document_id: str) -> SourceSummary | None:
        pointer = self._commits.get_pointer(workspace_id, document_id)
        if pointer is None or pointer.status == "DELETED":
            return None
        snapshot = self._map.get_snapshot(
            workspace_id, document_id, pointer.source_version, pointer.published_version,
        )
        if snapshot is not None:
            return snapshot
        source = self._map.get_source(workspace_id, document_id)
        if source is None:
            return None
        if (source.source_version, source.published_version) != (pointer.source_version, pointer.published_version):
            return None
        return source

    def search_dense(
        self,
        workspace_id: str,
        query_vector: list[float],
        *,
        top_k: int = 10,
    ) -> list[DenseIndexSearchHit]:
        if self._dense is None:
            return []
        committed = [p.dense_generation for p in self._commits.list_active_pointers(workspace_id) if p.dense_generation]
        if not committed:
            return []
        return search_dense_index(
            query_vector,
            workspace_id=workspace_id,
            store=self._dense,
            config=self._dense_config,
            limit=top_k,
            allowed_generations=committed,
        )

    def search_lexical(self, workspace_id: str, query: str, *, top_k: int = 10) -> list[LexicalSearchHit]:
        if self._lexical is None:
            return []
        gen_by_doc = {
            p.search_key: p.bm25_generation
            for p in self._commits.list_active_pointers(workspace_id)
            if p.bm25_generation
        }
        if not gen_by_doc:
            return []
        return search_lexical_index(
            query,
            workspace_id=workspace_id,
            store=self._lexical,
            limit=top_k,
            generation_by_document=gen_by_doc,
        )

    def get_dataset_schema(
        self, workspace_id: str, document_id: str, sheet_ref: str | int | None = None,
    ) -> tuple[SheetProfile, tuple[str, ...]] | None:
        pointer = self._commits.get_pointer(workspace_id, document_id)
        if pointer is None or pointer.status == "DELETED" or pointer.dataset_id is None or self._provider is None:
            return None
        return self._provider.get_schema(
            workspace_id,
            pointer.dataset_id,
            sheet_ref,
            expected_artifact_id=pointer.dataset_artifact_id,
            expected_source_version=pointer.source_version,
        )

    def read_dataset_page(
        self,
        workspace_id: str,
        document_id: str,
        sheet_ref: str | int | None = None,
        *,
        page_size: int = 100,
        cursor: str | None = None,
    ) -> RecordPage | None:
        pointer = self._commits.get_pointer(workspace_id, document_id)
        if pointer is None or pointer.status == "DELETED" or pointer.dataset_id is None or self._provider is None:
            return None
        return self._provider.read_page(
            workspace_id,
            pointer.dataset_id,
            sheet_ref,
            page_size=page_size,
            cursor=cursor,
            expected_artifact_id=pointer.dataset_artifact_id,
            expected_source_version=pointer.source_version,
        )


__all__ = ["CommittedSnapshotReader", "PublicationCommitStore"]
