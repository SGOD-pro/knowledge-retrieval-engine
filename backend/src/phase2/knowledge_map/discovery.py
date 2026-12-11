"""Bounded lookups over published workspace metadata."""

import sqlite3
from dataclasses import dataclass, replace
from threading import RLock

from phase2.datasets.registry import DatasetRegistry

from .contracts import (
    BlockRef, ColumnRef, EndpointKind, EndpointRef, EvidenceRef, IndexRef, LocalRelationship,
    SectionRef, SheetRef, SourceSummary, VerifiedRelationship, VersionedEndpoint,
)

MAX_PAGE_SIZE = 100
_NODE_TYPES = {"section": SectionRef, "evidence": EvidenceRef, "block": BlockRef,
               "sheet": SheetRef, "column": ColumnRef}
type Node = SectionRef | EvidenceRef | BlockRef | SheetRef | ColumnRef


@dataclass(frozen=True, slots=True)
class Page[T, Cursor]:
    items: tuple[T, ...]
    next_after: Cursor | None


@dataclass(frozen=True, slots=True)
class NodeHit:
    reference: VersionedEndpoint
    node: Node
    sheet_id: str | None = None

    @property
    def document_id(self) -> str:
        return self.reference.document_id


@dataclass(frozen=True, slots=True)
class RelationshipHit:
    id: str
    relationship: LocalRelationship | VerifiedRelationship


def _limit(limit: int) -> int:
    if type(limit) is not int or not 1 <= limit <= MAX_PAGE_SIZE:
        raise ValueError(f"Knowledge Map limit must be between 1 and {MAX_PAGE_SIZE}")
    return limit + 1


def _hit(row: sqlite3.Row) -> NodeHit:
    return NodeHit(
        VersionedEndpoint(
            workspace_id=row["workspace"], document_id=row["document"], source_version=row["source_version"],
            published_version=row["publication"], endpoint=EndpointRef(kind=row["kind"], id=row["node"]),
        ),
        _NODE_TYPES[row["kind"]].model_validate_json(row["payload"]),
        row["parent"] if row["kind"] == "column" else None,
    )


_NODE_QUERY = """SELECT n.*, s.source_version, s.publication FROM map_nodes_v1 n JOIN map_sources_v1 s
                 USING(workspace, document) WHERE n.workspace=?"""


class Discovery:
    """Read side for KnowledgeMapStore. An empty candidate page leaves broad retrieval available."""

    _conn: sqlite3.Connection
    _lock: RLock
    _registry: DatasetRegistry | None

    def _rows(self, sql: str, parameters: tuple):
        with self._lock:
            return self._conn.execute(sql, parameters).fetchall()

    def list_sources(self, workspace_id: str, *, limit: int = 50, after: str | None = None) -> Page[SourceSummary, str]:
        rows = self._rows(
            """SELECT document, summary FROM map_sources_v1 WHERE workspace=? AND summary IS NOT NULL
               AND document>? ORDER BY document LIMIT ?""", (workspace_id, after or "", _limit(limit)),
        )
        return Page(tuple(SourceSummary.model_validate_json(r["summary"]) for r in rows[:limit]),
                    rows[limit-1]["document"] if len(rows) > limit else None)

    def get_source(self, workspace_id: str, document_id: str) -> SourceSummary | None:
        rows = self._rows(
            "SELECT summary FROM map_sources_v1 WHERE workspace=? AND document=? AND summary IS NOT NULL",
            (workspace_id, document_id),
        )
        return SourceSummary.model_validate_json(rows[0][0]) if rows else None

    def resolve_document(self, workspace_id: str, reference: str) -> SourceSummary | None:
        exact = self.get_source(workspace_id, reference)
        if exact is not None:
            return exact
        matches = self._rows(
            "SELECT summary FROM map_sources_v1 WHERE workspace=? AND filename_key=? AND summary IS NOT NULL LIMIT 2",
            (workspace_id, reference.casefold()),
        )
        if len(matches) > 1:
            raise ValueError("Ambiguous document filename. Use the document ID.")
        return SourceSummary.model_validate_json(matches[0][0]) if matches else None

    def _find(self, workspace: str, kind: EndpointKind, query: str, document: str | None,
              limit: int, after: tuple[str, str] | None) -> Page[NodeHit, tuple[str, str]]:
        if len(query) > 512:
            raise ValueError("Knowledge Map query exceeds 512 characters")
        restriction = " AND n.document=?" if document is not None else ""
        params = (workspace, kind, query.casefold())
        if document is not None:
            params += (document,)
        rows = self._rows(
            _NODE_QUERY + " AND n.kind=? AND instr(n.terms, ?) > 0" + restriction
            + " AND (n.document,n.node)>(?,?) ORDER BY n.document,n.node LIMIT ?",
            (*params, *(after or ("", "")), _limit(limit)),
        )
        hits = tuple(_hit(row) for row in rows[:limit])
        if kind in {"sheet", "column", "evidence"}:
            protected = tuple(hit for hit in hits if _requires_schema(hit))
            active = {document_id: self._active_schema(workspace, document_id)
                      for document_id in {hit.document_id for hit in protected}}
            hits = tuple(hit for hit in hits if not _requires_schema(hit)
                         or _matches_snapshot(hit.reference, active[hit.document_id]))
        return Page(hits,
                    (rows[limit-1]["document"], rows[limit-1]["node"]) if len(rows) > limit else None)

    def find_sections(self, workspace_id: str, query: str, *, document_id: str | None = None,
                      limit: int = 50, after: tuple[str, str] | None = None):
        return self._find(workspace_id, "section", query, document_id, limit, after)

    def find_columns(self, workspace_id: str, query: str, *, document_id: str | None = None,
                     limit: int = 50, after: tuple[str, str] | None = None):
        return self._find(workspace_id, "column", query, document_id, limit, after)

    def list_evidence(self, workspace_id: str, document_id: str, *, limit: int = 50,
                      after: tuple[str, str] | None = None):
        return self._find(workspace_id, "evidence", "", document_id, limit, after)

    def list_sheets(self, workspace_id: str, document_id: str, *, limit: int = 50,
                    after: tuple[str, str] | None = None):
        return self._find(workspace_id, "sheet", "", document_id, limit, after)

    def resolve_index_input(self, workspace_id: str, document_id: str, *, source_version: str,
                            published_version: str, input_id: str, index_generation: str | None = None,
                            index_kind: str | None = None, dense_store=None, lexical_store=None) -> NodeHit | None:
        source = self.get_source(workspace_id, document_id)
        if source is None or (source.source_version, source.published_version) != (source_version, published_version):
            return None
        if index_generation is not None:
            valid_generations = set()
            if index_kind in (None, "dense") and source.dense.generation is not None:
                if dense_store is None or dense_store.get_active_generation(workspace_id, source.search_key) == source.dense.generation:
                    valid_generations.add(source.dense.generation)
            if index_kind in (None, "bm25") and source.bm25.generation is not None:
                if lexical_store is None or lexical_store.get_active_generation(workspace_id, source.search_key) == source.bm25.generation:
                    valid_generations.add(source.bm25.generation)
            if index_generation not in valid_generations:
                return None
        rows = self._rows(
            _NODE_QUERY + " AND n.document=? AND n.kind='evidence' AND s.source_version=? AND s.publication=?"
            " AND EXISTS (SELECT 1 FROM json_each(n.payload, '$.embedding_input_ids') WHERE value=?) LIMIT 2",
            (workspace_id, document_id, source_version, published_version, input_id),
        )
        if len(rows) > 1:
            raise ValueError("Index input resolves to multiple evidence endpoints")
        if not rows:
            return None
        hit = _hit(rows[0])
        if isinstance(hit.node, EvidenceRef) and hit.node.type == "dataset_schema" and not _matches_snapshot(
            hit.reference, self._active_schema(workspace_id, document_id),
        ):
            return None
        return hit

    def resolve_sheet(self, workspace_id: str, document_id: str, reference: str | int | None) -> NodeHit | None:
        source = self._active_schema(workspace_id, document_id)
        if source is None:
            return None
        sql = _NODE_QUERY + " AND n.document=? AND n.kind='sheet'"
        params = (workspace_id, document_id)
        if isinstance(reference, str):
            exact = self._rows(sql + " AND n.node=?", (*params, reference))
            if exact:
                hit = _hit(exact[0])
                return hit if _matches_snapshot(hit.reference, source) else None
            sql += " AND n.terms=?"
            params += (reference.casefold(),)
        elif type(reference) is int:
            sql += " AND n.parent=?"
            params += (str(reference),)
        elif reference is not None:
            raise ValueError("Invalid sheet reference")
        matches = self._rows(sql + " LIMIT 2", params)
        if len(matches) > 1:
            raise ValueError("Ambiguous sheet. Use the sheet ID or source sheet number.")
        hit = _hit(matches[0]) if matches else None
        return hit if hit and _matches_snapshot(hit.reference, source) else None

    def _resolve_row(self, reference: VersionedEndpoint):
        rows = self._rows(
            _NODE_QUERY + " AND n.document=? AND n.kind=? AND n.node=? AND s.source_version=? AND s.publication=?",
            (reference.workspace_id, reference.document_id, reference.endpoint.kind, reference.endpoint.id,
             reference.source_version, reference.published_version),
        )
        return rows[0] if rows else None

    def resolve_evidence(self, workspace_id: str, reference: VersionedEndpoint) -> NodeHit | None:
        if workspace_id != reference.workspace_id:
            raise ValueError("Knowledge Map reference belongs to another workspace")
        row = self._resolve_row(reference)
        hit = _hit(row) if row else None
        if hit and _requires_schema(hit) and not _matches_snapshot(
            reference, self._active_schema(workspace_id, reference.document_id),
        ):
            return None
        return hit

    def relationships(self, workspace_id: str, reference: VersionedEndpoint, *,
                      limit: int = 50, after: str | None = None) -> Page[RelationshipHit, str]:
        if workspace_id != reference.workspace_id:
            raise ValueError("Knowledge Map reference belongs to another workspace")
        endpoint = (reference.document_id, reference.endpoint.kind, reference.endpoint.id)
        if self.resolve_evidence(workspace_id, reference) is None:
            return Page((), None)
        rows = self._rows(
            """SELECT link, verified, payload FROM map_links_v1 l
               JOIN map_sources_v1 s ON s.workspace=l.workspace AND s.document=?
               WHERE l.workspace=? AND s.source_version=? AND s.publication=? AND link>?
               AND ((src_doc, src_kind, src_node)=(?,?,?) OR (dst_doc, dst_kind, dst_node)=(?,?,?))
               ORDER BY link LIMIT ?""",
            (reference.document_id, workspace_id, reference.source_version, reference.published_version,
             after or "", *endpoint, *endpoint, _limit(limit)),
        )
        hits = []
        for row in rows[:limit]:
            model = VerifiedRelationship if row["verified"] else LocalRelationship
            edge = model.model_validate_json(row["payload"])
            if isinstance(edge, VerifiedRelationship) and any(
                self.resolve_evidence(workspace_id, endpoint) is None for endpoint in (edge.source, edge.target)
            ):
                continue
            hits.append(RelationshipHit(row["link"], edge))
        return Page(tuple(hits), rows[limit-1]["link"] if len(rows) > limit else None)

    def capabilities(self, workspace_id: str, document_id: str, *,
                     dense_store=None, lexical_store=None, registry=None) -> SourceSummary | None:
        """Recheck active dependencies at discovery time before advertising capabilities."""
        source = self.get_source(workspace_id, document_id)
        if source is None:
            return None
        dense = _active_index(source, source.dense, dense_store)
        bm25 = _active_index(source, source.bm25, lexical_store)
        dataset = source.dataset
        if dataset:
            current = _current_dataset(source, registry if registry is not None else self._registry)
            if current is None:
                dense = bm25 = IndexRef(reason="dataset_registration_unverified")
                caps = replace(dataset.capabilities, schema_discovery=False, record_streaming=False,
                               column_projection=False, pagination=False, dense_discovery=False,
                               lexical_discovery=False, exact_calculations=False)
            else:
                caps = replace(current.capabilities, dense_discovery=dense.generation is not None,
                               lexical_discovery=bm25.generation is not None)
            dataset = dataset.model_copy(update={"capabilities": caps})
        return source.model_copy(update={"dense": dense, "bm25": bm25, "dataset": dataset})

    def _active_schema(self, workspace: str, document: str) -> SourceSummary | None:
        source = self.get_source(workspace, document)
        current = _current_dataset(source, self._registry) if source else None
        return source if current and current.capabilities.schema_discovery else None


def _matches_snapshot(reference: VersionedEndpoint, source: SourceSummary | None) -> bool:
    return source is not None and (reference.source_version, reference.published_version) == (
        source.source_version, source.published_version,
    )


def _requires_schema(hit: NodeHit) -> bool:
    return isinstance(hit.node, (SheetRef, ColumnRef)) or (
        isinstance(hit.node, EvidenceRef) and hit.node.type == "dataset_schema"
    )


def _current_dataset(source: SourceSummary, registry: DatasetRegistry | None):
    if registry is None or source.dataset is None:
        return None
    current = registry.get_dataset(source.workspace_id, source.dataset.id)
    if current is not None and (current.document_id, current.source_version, current.artifact_id,
                                current.published_generation) == (
        source.document_id, source.source_version, source.dataset.artifact_id, source.published_version,
    ):
        return current
    return None


def _active_index(source: SourceSummary, index: IndexRef, store) -> IndexRef:
    if index.generation is None:
        return index
    if store is None or store.get_active_generation(source.workspace_id, source.search_key) != index.generation:
        return IndexRef(reason="index_generation_unverified")
    return index
