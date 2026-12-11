"""Transactional, workspace-scoped publication of compact map metadata."""

import json
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from threading import RLock

from phase2.datasets.contracts import redact_sheet_profile
from phase2.datasets.registry import DatasetRegistry

from .contracts import DocumentMap, EndpointRef, SourceSummary, VerifiedRelationship, VersionedEndpoint
from .discovery import Discovery, _current_dataset
from .storage import SCHEMA

_MAX_ITEM_BYTES = 64 * 1024
_COLLECTIONS = {"section": "sections", "evidence": "evidence", "block": "blocks", "sheet": "sheets"}


class StaleKnowledgeMap(ValueError):
    """The staged map or requested endpoint was superseded."""


@dataclass(frozen=True, slots=True)
class StagedMap:
    document: DocumentMap
    prior_revision: int


def _compact(value: str) -> str:
    if len(value.encode("utf-8")) > _MAX_ITEM_BYTES:
        raise ValueError("Knowledge Map metadata item exceeds 64 KiB")
    return value


def _nodes(document: DocumentMap):
    for kind, attribute in _COLLECTIONS.items():
        for node in getattr(document, attribute):
            if kind == "sheet":
                yield kind, node.id, str(node.source_sheet), node.name.casefold(), node.model_dump_json(exclude={"columns"})
                for column in node.columns:
                    yield "column", column.id, node.id, column.name.casefold(), column.model_dump_json()
            else:
                terms = node.title.casefold() if kind == "section" else ""
                yield kind, node.id, None, terms, node.model_dump_json()


class KnowledgeMapStore(Discovery):
    """Local metadata publication transactions. Workspace IDs come from trusted authorization."""

    def __init__(self, path: Path | str, *, registry: DatasetRegistry | None = None) -> None:
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        self._registry = registry
        self._conn = sqlite3.connect(str(path), isolation_level=None, check_same_thread=False, timeout=10)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.execute("PRAGMA journal_mode = WAL")
        self._conn.executescript(SCHEMA)

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    @contextmanager
    def _write(self):
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                yield
                self._conn.commit()
            except BaseException:
                self._conn.rollback()
                raise

    def _state(self, workspace: str, document: str):
        return self._conn.execute(
            "SELECT revision, digest, content_digest, source_version, publication FROM map_sources_v1 "
            "WHERE workspace=? AND document=?",
            (workspace, document),
        ).fetchone()

    def stage(self, document: DocumentMap, *, staged_registration=None) -> StagedMap:
        """Validate input, persist immutable generation snapshot, and capture current revision."""
        with self._lock:
            row = self._state(document.workspace_id, document.document_id)
        validated = self._validate(document, staged_registration=staged_registration)
        summary_json = _compact(_summary(validated).model_dump_json())
        for *_, payload in _nodes(validated):
            _compact(payload)
        for edge in validated.edges:
            _compact(edge.model_dump_json())
        digest = sha256(validated.model_dump_json().encode()).hexdigest()
        with self._write():
            existing = self._conn.execute(
                "SELECT document_json FROM map_snapshots_v1 "
                "WHERE workspace=? AND document=? AND source_version=? AND publication=? AND digest=?",
                (validated.workspace_id, validated.document_id, validated.source_version,
                 validated.published_version, digest),
            ).fetchone()
            if existing is None:
                self._conn.execute(
                    "INSERT INTO map_snapshots_v1 VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        validated.workspace_id,
                        validated.document_id,
                        validated.source_version,
                        validated.published_version,
                        digest,
                        summary_json,
                        validated.model_dump_json(),
                    ),
                )
        return StagedMap(validated, row["revision"] if row else 0)

    def get_snapshot(
        self,
        workspace_id: str,
        document_id: str,
        source_version: str,
        published_version: str,
        *,
        digest: str | None = None,
    ) -> SourceSummary | None:
        """Read an immutable generation snapshot without requiring map_sources_v1 promotion."""
        with self._lock:
            if digest is not None:
                row = self._conn.execute(
                    "SELECT summary FROM map_snapshots_v1 "
                    "WHERE workspace=? AND document=? AND source_version=? AND publication=? AND digest=?",
                    (workspace_id, document_id, source_version, published_version, digest),
                ).fetchone()
            else:
                row = self._conn.execute(
                    "SELECT summary FROM map_snapshots_v1 "
                    "WHERE workspace=? AND document=? AND source_version=? AND publication=? LIMIT 1",
                    (workspace_id, document_id, source_version, published_version),
                ).fetchone()
            return SourceSummary.model_validate_json(row["summary"]) if row else None

    def get_snapshot_document(
        self,
        workspace_id: str,
        document_id: str,
        source_version: str,
        published_version: str,
        *,
        digest: str | None = None,
    ) -> DocumentMap | None:
        """Read a committed generation DocumentMap directly from immutable snapshot storage."""
        with self._lock:
            if digest is not None:
                row = self._conn.execute(
                    "SELECT document_json FROM map_snapshots_v1 "
                    "WHERE workspace=? AND document=? AND source_version=? AND publication=? AND digest=?",
                    (workspace_id, document_id, source_version, published_version, digest),
                ).fetchone()
            else:
                row = self._conn.execute(
                    "SELECT document_json FROM map_snapshots_v1 "
                    "WHERE workspace=? AND document=? AND source_version=? AND publication=? LIMIT 1",
                    (workspace_id, document_id, source_version, published_version),
                ).fetchone()
            return DocumentMap.model_validate_json(row["document_json"]) if row else None

    def publish(self, staged: StagedMap) -> SourceSummary:
        """Publish only if its staged document revision still matches the database."""
        document = self._validate(staged.document)
        workspace, identifier = document.workspace_id, document.document_id
        summary = _summary(document)
        digest = sha256(document.model_dump_json().encode()).hexdigest()
        content_digest = _content_digest(document)
        with self._write():
            current = self._state(workspace, identifier)
            if current and current["digest"] == digest:
                return summary
            revision = current["revision"] if current else 0
            if revision != staged.prior_revision:
                raise StaleKnowledgeMap("Knowledge Map staging revision is stale")
            same_version = current and (current["source_version"], current["publication"]) == (
                document.source_version, document.published_version,
            )
            if same_version:
                if current["content_digest"] is not None and current["content_digest"] != content_digest:
                    raise ValueError(
                        "Content-changing replacement requires a new source_version or published_version"
                    )
                endpoints = document.endpoint_ids()
                existing = self._conn.execute(
                    "SELECT kind,node FROM map_nodes_v1 WHERE workspace=? AND document=?", (workspace, identifier),
                ).fetchall()
                self._conn.executemany(
                    "DELETE FROM map_nodes_v1 WHERE workspace=? AND document=? AND kind=? AND node=?",
                    ((workspace, identifier, *row) for row in existing if tuple(row) not in endpoints),
                )
                self._conn.execute(
                    "DELETE FROM map_links_v1 WHERE workspace=? AND src_doc=? AND verified=0", (workspace, identifier),
                )
            else:
                self._conn.execute("DELETE FROM map_nodes_v1 WHERE workspace=? AND document=?", (workspace, identifier))
                self._conn.execute(
                    "DELETE FROM map_links_v1 WHERE workspace=? AND (src_doc=? OR dst_doc=?)",
                    (workspace, identifier, identifier),
                )
            self._conn.execute(
                """INSERT INTO map_sources_v1 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(workspace, document) DO UPDATE SET
                   revision=excluded.revision, source_version=excluded.source_version,
                   publication=excluded.publication, filename_key=excluded.filename_key,
                   digest=excluded.digest, content_digest=excluded.content_digest, summary=excluded.summary""",
                (workspace, identifier, revision + 1, document.source_version, document.published_version,
                 document.filename.casefold(), digest, content_digest, _compact(summary.model_dump_json())),
            )
            self._conn.executemany(
                """INSERT INTO map_nodes_v1 VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(workspace, document, kind, node) DO UPDATE SET
                   parent=excluded.parent, terms=excluded.terms, payload=excluded.payload""",
                ((workspace, identifier, kind, node, parent, terms, _compact(payload))
                 for kind, node, parent, terms, payload in _nodes(document)),
            )
            for edge in document.edges:
                self._write_link(workspace, identifier, edge.source, identifier, edge.target, edge, verified=False)
        return summary

    def register(self, document: DocumentMap) -> SourceSummary:
        return self.publish(self.stage(document))

    def delete(self, workspace_id: str, document_id: str) -> bool:
        with self._write():
            self._conn.execute(
                "DELETE FROM map_snapshots_v1 WHERE workspace=? AND document=?",
                (workspace_id, document_id),
            )
            self._conn.execute(
                "DELETE FROM map_links_v1 WHERE workspace=? AND (src_doc=? OR dst_doc=?)",
                (workspace_id, document_id, document_id),
            )
            self._conn.execute("DELETE FROM map_nodes_v1 WHERE workspace=? AND document=?", (workspace_id, document_id))
            result = self._conn.execute(
                """UPDATE map_sources_v1 SET summary=NULL, digest=NULL, content_digest=NULL, revision=revision+1,
                   source_version='', publication='', filename_key=''
                   WHERE workspace=? AND document=? AND summary IS NOT NULL""", (workspace_id, document_id),
            )
            return result.rowcount == 1

    def add_verified_relationship(self, workspace_id: str, relationship: VerifiedRelationship) -> str:
        """Accept a caller-verified, source-backed link only while both source endpoints are active."""
        checked = VerifiedRelationship.model_validate(relationship.model_dump())
        if checked.source.workspace_id != workspace_id or checked.target.workspace_id != workspace_id:
            raise ValueError("Cross-workspace relationships are forbidden")
        if any(self.resolve_evidence(workspace_id, endpoint) is None for endpoint in (checked.source, checked.target)):
            raise StaleKnowledgeMap("Relationship endpoint is stale or missing")
        with self._write():
            for endpoint in (checked.source, checked.target):
                if self._resolve_row(endpoint) is None:
                    raise StaleKnowledgeMap("Relationship endpoint is stale or missing")
            return self._write_link(workspace_id, checked.source.document_id, checked.source.endpoint,
                                    checked.target.document_id, checked.target.endpoint, checked, verified=True)

    def list_verified_relationships(
        self, workspace_id: str, document_id: str, endpoint: EndpointRef,
    ) -> tuple[tuple[str, VerifiedRelationship], ...]:
        """Return stored cross-document VerifiedRelationships touching (document_id, endpoint)."""
        rows = self._rows(
            """SELECT link, payload FROM map_links_v1
               WHERE workspace=? AND verified=1
               AND ((src_doc, src_kind, src_node)=(?,?,?) OR (dst_doc, dst_kind, dst_node)=(?,?,?))
               ORDER BY link""",
            (
                workspace_id,
                document_id, endpoint.kind, endpoint.id,
                document_id, endpoint.kind, endpoint.id,
            ),
        )
        return tuple(
            (str(row["link"]), VerifiedRelationship.model_validate_json(row["payload"]))
            for row in rows
        )

    def _validate(self, document: DocumentMap, *, staged_registration=None) -> DocumentMap:
        checked = DocumentMap.model_validate(document.model_dump())
        if checked.dataset is None:
            return checked
        active = staged_registration if staged_registration is not None else _current_dataset(checked, self._registry)
        if active is None:
            raise StaleKnowledgeMap("Dataset map requires the current registry generation")
        manifest = active.manifest
        if (manifest.filename, manifest.format) != (checked.filename, checked.document_type):
            raise ValueError("Dataset map source metadata disagrees with its registration")
        if len(checked.sheets) != len(manifest.sheets):
            raise ValueError("Dataset map sheet inventory disagrees with its registration")
        for sheet, registered in zip(checked.sheets, manifest.sheets, strict=True):
            authorized = redact_sheet_profile(manifest, registered)
            expected = [(c.column_id, c.name, c.source_column, c.types, c.units) for c in authorized.columns]
            actual = [(c.id, c.name, c.source_column, c.types, c.units) for c in sheet.columns]
            if (sheet.id, sheet.name, sheet.source_sheet, sheet.row_count, sheet.coverage, actual) != (
                authorized.sheet_id, authorized.name, authorized.source_sheet,
                authorized.row_count, authorized.coverage, expected,
            ):
                raise ValueError("Dataset map contains unauthorized or mismatched schema metadata")
        return checked

    def _write_link(self, workspace, src_doc, source, dst_doc, target, edge, *, verified: bool) -> str:
        payload = _compact(edge.model_dump_json())
        key = sha256(json.dumps((src_doc, dst_doc, payload), separators=(",", ":")).encode()).hexdigest()
        self._conn.execute(
            """INSERT INTO map_links_v1 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(workspace, link) DO NOTHING""",
            (workspace, key, src_doc, source.kind, source.id, dst_doc, target.kind, target.id, verified, payload),
        )
        return key


def _content_digest(document: DocumentMap) -> str:
    payload = document.model_dump_json(
        exclude={
            "dense": True,
            "bm25": True,
            "limitations": True,
            "dataset": {"capabilities": {"dense_discovery", "lexical_discovery"}},
        }
    )
    return sha256(payload.encode()).hexdigest()


def _summary(document: DocumentMap) -> SourceSummary:
    return SourceSummary.model_validate(document.model_dump(exclude=set(_COLLECTIONS.values()) | {"edges"}))
