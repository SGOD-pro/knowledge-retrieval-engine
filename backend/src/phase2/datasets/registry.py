"""SQLite-backed Dataset Registry with integrity verification and atomic replacement."""

from __future__ import annotations

import json
import sqlite3
import threading
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from phase1.datasets.artifact import DatasetArtifact, load_dataset
from phase1.datasets.contracts import DatasetManifest, SheetProfile
from phase2.datasets.contracts import CapabilitySet, DatasetReadiness, DatasetRegistration


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _assess_capabilities(
    manifest: DatasetManifest,
    *,
    dense_ready: bool,
    lexical_ready: bool,
) -> tuple[DatasetReadiness, CapabilitySet]:
    sheets = manifest.sheets
    all_unavailable = all(sheet.coverage == "unavailable" for sheet in sheets)
    any_non_complete = manifest.coverage != "complete" or any(sheet.coverage != "complete" for sheet in sheets)
    readiness: DatasetReadiness = (
        "UNAVAILABLE" if all_unavailable else ("PARTIAL" if any_non_complete else "READY")
    )

    uncertain_headers = any(sheet.header_detection in {"inferred", "unresolved"} for sheet in sheets)
    unverified_formulas = any(
        (sheet.formula_cache_unverified or 0) > 0
        or (sheet.formula_cache_missing or 0) > 0
        or (sheet.formula_expression_unavailable or 0) > 0
        or ("formula_metadata_unavailable" in sheet.limitations and sheet.record_count > 0)
        for sheet in sheets
    )
    has_readable_records = any(sheet.coverage != "unavailable" for sheet in sheets)
    limitations = tuple(dict.fromkeys([
        *manifest.limitations,
        *(limitation for sheet in sheets for limitation in sheet.limitations),
    ]))
    capabilities = CapabilitySet(
        schema_discovery=True,
        record_streaming=has_readable_records,
        column_projection=has_readable_records,
        pagination=has_readable_records,
        dense_discovery=dense_ready,
        lexical_discovery=lexical_ready,
        exact_calculations=has_readable_records and not all_unavailable and not uncertain_headers and not unverified_formulas,
        limitations=limitations,
    )
    return readiness, capabilities


def _verify_complete_artifact(
    artifact_dir: Path,
    *,
    workspace_id: str,
    document_id: str,
    source_version: str,
) -> DatasetArtifact:
    artifact = load_dataset(
        artifact_dir,
        workspace_id=workspace_id,
        document_id=document_id,
        source_version=source_version,
    )
    for sheet in artifact.manifest.sheets:
        for _ in artifact.iter_records(sheet.sheet_id):
            pass
    return artifact


class DatasetRegistry:
    """Thread-safe, workspace-isolated SQLite registry for Phase 1 dataset artifacts."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        if str(db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.execute("PRAGMA foreign_keys = ON")
            if str(db_path) != ":memory:":
                self._conn.execute("PRAGMA journal_mode = WAL")
            self._init_schema()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS datasets (
                workspace_id TEXT NOT NULL,
                dataset_id TEXT NOT NULL,
                document_id TEXT NOT NULL,
                active_artifact_id TEXT NOT NULL,
                active_source_version TEXT NOT NULL,
                source_sha256 TEXT NOT NULL,
                artifact_dir TEXT NOT NULL,
                published_generation TEXT NOT NULL,
                coverage TEXT NOT NULL,
                readiness TEXT NOT NULL,
                dense_ready INTEGER NOT NULL DEFAULT 0,
                lexical_ready INTEGER NOT NULL DEFAULT 0,
                capabilities_json TEXT NOT NULL,
                manifest_json TEXT NOT NULL,
                registered_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (workspace_id, dataset_id)
            );

            CREATE TABLE IF NOT EXISTS dataset_sheets (
                workspace_id TEXT NOT NULL,
                dataset_id TEXT NOT NULL,
                sheet_id TEXT NOT NULL,
                source_sheet INTEGER NOT NULL,
                sheet_name TEXT NOT NULL,
                header_policy TEXT NOT NULL,
                header_detection TEXT NOT NULL,
                header_row INTEGER,
                row_count INTEGER NOT NULL,
                record_count INTEGER NOT NULL,
                coverage TEXT NOT NULL,
                schema_sha256 TEXT NOT NULL,
                records_sha256 TEXT NOT NULL,
                records_path TEXT NOT NULL,
                limitations_json TEXT NOT NULL,
                columns_json TEXT NOT NULL,
                PRIMARY KEY (workspace_id, dataset_id, sheet_id),
                FOREIGN KEY (workspace_id, dataset_id)
                    REFERENCES datasets (workspace_id, dataset_id)
                    ON DELETE CASCADE
            );
            """
        )

    def register(
        self,
        artifact_dir: Path,
        *,
        workspace_id: str,
        document_id: str,
        source_version: str,
        lexical_ready: bool = False,
    ) -> DatasetRegistration:
        """Verify artifact integrity and record coverage, then atomically register or replace."""
        dense_ready = False
        resolved_dir = artifact_dir.resolve()
        artifact = _verify_complete_artifact(
            resolved_dir,
            workspace_id=workspace_id,
            document_id=document_id,
            source_version=source_version,
        )
        manifest = artifact.manifest
        now = _utc_now()
        with self._lock:
            existing = self._conn.execute(
                "SELECT * FROM datasets WHERE workspace_id = ? AND dataset_id = ?",
                (workspace_id, manifest.dataset_id),
            ).fetchone()
            if (
                existing is not None
                and existing["active_artifact_id"] == manifest.artifact_id
                and existing["active_source_version"] == manifest.source_version
                and Path(existing["artifact_dir"]).resolve() == resolved_dir
            ):
                if lexical_ready and not existing["lexical_ready"]:
                    return self.set_discovery_readiness(
                        workspace_id,
                        manifest.dataset_id,
                        artifact_id=manifest.artifact_id,
                        lexical_ready=True,
                    )
                return self._row_to_registration(existing)

            generation = uuid.uuid4().hex[:16]
            readiness, capabilities = _assess_capabilities(
                manifest,
                dense_ready=dense_ready,
                lexical_ready=lexical_ready,
            )
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    INSERT INTO datasets (
                        workspace_id, dataset_id, document_id, active_artifact_id,
                        active_source_version, source_sha256, artifact_dir,
                        published_generation, coverage, readiness, dense_ready,
                        lexical_ready, capabilities_json, manifest_json,
                        registered_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(workspace_id, dataset_id) DO UPDATE SET
                        document_id = excluded.document_id,
                        active_artifact_id = excluded.active_artifact_id,
                        active_source_version = excluded.active_source_version,
                        source_sha256 = excluded.source_sha256,
                        artifact_dir = excluded.artifact_dir,
                        published_generation = excluded.published_generation,
                        coverage = excluded.coverage,
                        readiness = excluded.readiness,
                        dense_ready = excluded.dense_ready,
                        lexical_ready = excluded.lexical_ready,
                        capabilities_json = excluded.capabilities_json,
                        manifest_json = excluded.manifest_json,
                        registered_at = excluded.registered_at,
                        updated_at = excluded.updated_at
                    """,
                    (
                        workspace_id,
                        manifest.dataset_id,
                        document_id,
                        manifest.artifact_id,
                        manifest.source_version,
                        manifest.source_sha256,
                        str(resolved_dir),
                        generation,
                        manifest.coverage,
                        readiness,
                        int(dense_ready),
                        int(lexical_ready),
                        json.dumps(asdict(capabilities), sort_keys=True),
                        manifest.model_dump_json(),
                        now,
                        now,
                    ),
                )
                self._conn.execute(
                    "DELETE FROM dataset_sheets WHERE workspace_id = ? AND dataset_id = ?",
                    (workspace_id, manifest.dataset_id),
                )
                self._insert_sheets(workspace_id, manifest)
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

            row = self._conn.execute(
                "SELECT * FROM datasets WHERE workspace_id = ? AND dataset_id = ?",
                (workspace_id, manifest.dataset_id),
            ).fetchone()
            assert row is not None
            return self._row_to_registration(row)

    def _insert_sheets(self, workspace_id: str, manifest: DatasetManifest) -> None:
        for sheet in manifest.sheets:
            self._conn.execute(
                """
                INSERT INTO dataset_sheets (
                    workspace_id, dataset_id, sheet_id, source_sheet, sheet_name,
                    header_policy, header_detection, header_row, row_count, record_count,
                    coverage, schema_sha256, records_sha256, records_path,
                    limitations_json, columns_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    workspace_id,
                    manifest.dataset_id,
                    sheet.sheet_id,
                    sheet.source_sheet,
                    sheet.name,
                    sheet.header_policy,
                    sheet.header_detection,
                    sheet.header_row,
                    sheet.row_count,
                    sheet.record_count,
                    sheet.coverage,
                    sheet.schema_sha256,
                    sheet.records_sha256,
                    sheet.records_path,
                    json.dumps(list(sheet.limitations)),
                    json.dumps([col.model_dump(mode="json") for col in sheet.columns]),
                ),
            )

    @contextmanager
    def lock_active_dataset(
        self,
        workspace_id: str,
        dataset_id: str,
        *,
        artifact_id: str,
        source_version: str,
    ) -> Iterator[DatasetRegistration]:
        """Hold the registry lock while verifying the dataset registration is still active."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM datasets WHERE workspace_id = ? AND dataset_id = ?",
                (workspace_id, dataset_id),
            ).fetchone()
            if row is None:
                raise KeyError(f"Unknown or deleted dataset registration: {workspace_id}:{dataset_id}")
            if row["active_artifact_id"] != artifact_id or row["active_source_version"] != source_version:
                raise ValueError("Stale dataset registration cannot activate index generation")
            yield self._row_to_registration(row)

    def set_discovery_readiness(
        self,
        workspace_id: str,
        dataset_id: str,
        *,
        artifact_id: str,
        dense_ready: bool | None = None,
        dense_index_sha256: str | None = None,
        lexical_ready: bool | None = None,
    ) -> DatasetRegistration:
        """Update dense/lexical discovery readiness for the active artifact version."""
        if dense_ready is True and not (dense_index_sha256 and dense_index_sha256.strip()):
            raise ValueError("dense_ready=True requires a verified dense_index_sha256 from index publication")
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM datasets WHERE workspace_id = ? AND dataset_id = ?",
                (workspace_id, dataset_id),
            ).fetchone()
            if row is None:
                raise KeyError(f"Unknown dataset registration: {workspace_id}:{dataset_id}")
            if row["active_artifact_id"] != artifact_id:
                raise ValueError("Stale artifact_id cannot update dataset readiness")
            manifest = DatasetManifest.model_validate_json(row["manifest_json"])
            new_dense = bool(row["dense_ready"]) if dense_ready is None else bool(dense_ready)
            new_lexical = bool(row["lexical_ready"]) if lexical_ready is None else bool(lexical_ready)
            readiness, capabilities = _assess_capabilities(
                manifest, dense_ready=new_dense, lexical_ready=new_lexical,
            )
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute(
                    """
                    UPDATE datasets
                    SET readiness = ?, dense_ready = ?, lexical_ready = ?,
                        capabilities_json = ?, updated_at = ?
                    WHERE workspace_id = ? AND dataset_id = ? AND active_artifact_id = ?
                    """,
                    (
                        readiness,
                        int(new_dense),
                        int(new_lexical),
                        json.dumps(asdict(capabilities), sort_keys=True),
                        _utc_now(),
                        workspace_id,
                        dataset_id,
                        artifact_id,
                    ),
                )
                self._conn.execute("COMMIT")
            except Exception:
                self._conn.execute("ROLLBACK")
                raise
            updated = self._conn.execute(
                "SELECT * FROM datasets WHERE workspace_id = ? AND dataset_id = ?",
                (workspace_id, dataset_id),
            ).fetchone()
            assert updated is not None
            return self._row_to_registration(updated)

    def get_dataset(self, workspace_id: str, dataset_id: str) -> DatasetRegistration | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM datasets WHERE workspace_id = ? AND dataset_id = ?",
                (workspace_id, dataset_id),
            ).fetchone()
            return None if row is None else self._row_to_registration(row)

    def list_datasets(self, workspace_id: str) -> tuple[DatasetRegistration, ...]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM datasets WHERE workspace_id = ? ORDER BY document_id, dataset_id",
                (workspace_id,),
            ).fetchall()
            return tuple(self._row_to_registration(row) for row in rows)

    def delete_dataset(self, workspace_id: str, dataset_id: str) -> bool:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                cur = self._conn.execute(
                    "DELETE FROM datasets WHERE workspace_id = ? AND dataset_id = ?",
                    (workspace_id, dataset_id),
                )
                self._conn.execute("COMMIT")
                return cur.rowcount > 0
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    @staticmethod
    def _row_to_registration(row: sqlite3.Row) -> DatasetRegistration:
        cap_raw = json.loads(row["capabilities_json"])
        capabilities = CapabilitySet(
            schema_discovery=bool(cap_raw["schema_discovery"]),
            record_streaming=bool(cap_raw["record_streaming"]),
            column_projection=bool(cap_raw["column_projection"]),
            pagination=bool(cap_raw["pagination"]),
            dense_discovery=bool(cap_raw["dense_discovery"]),
            lexical_discovery=bool(cap_raw["lexical_discovery"]),
            exact_calculations=bool(cap_raw["exact_calculations"]),
            limitations=tuple(cap_raw.get("limitations", ())),
        )
        manifest = DatasetManifest.model_validate_json(row["manifest_json"])
        return DatasetRegistration(
            workspace_id=row["workspace_id"],
            document_id=row["document_id"],
            dataset_id=row["dataset_id"],
            artifact_id=row["active_artifact_id"],
            artifact_dir=Path(row["artifact_dir"]),
            source_version=row["active_source_version"],
            source_sha256=row["source_sha256"],
            published_generation=row["published_generation"],
            coverage=row["coverage"],
            readiness=row["readiness"],
            dense_ready=bool(row["dense_ready"]),
            lexical_ready=bool(row["lexical_ready"]),
            capabilities=capabilities,
            manifest=manifest,
            registered_at=row["registered_at"],
        )


__all__ = ["DatasetRegistry"]
