"""Version-bound, metadata-only references for workspace discovery."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from phase1.datasets.contracts import CellType
from phase2.contracts import BlockStatus, EvidenceType, RelationshipKind
from phase2.datasets.contracts import CapabilitySet
from phase2.indexing.contracts import DenseIndexStatus

Identifier = Annotated[str, Field(min_length=1, pattern=r"\S")]
EndpointKind = Literal["section", "evidence", "block", "sheet", "column"]
Strength = Literal["explicit", "proximity"]


class MapModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class EndpointRef(MapModel):
    kind: EndpointKind
    id: Identifier


class VersionedEndpoint(MapModel):
    workspace_id: Identifier
    document_id: Identifier
    source_version: Identifier
    published_version: Identifier
    endpoint: EndpointRef


class LocalRelationship(MapModel):
    source: EndpointRef
    target: EndpointRef
    kind: RelationshipKind
    strength: Strength

    @model_validator(mode="after")
    def valid_relationship(self) -> "LocalRelationship":
        if self.source == self.target:
            raise ValueError("Structural relationship cannot refer to itself")
        ends = self.source.kind, self.target.kind
        if self.kind == RelationshipKind.SECTION and (ends[0] not in {"block", "evidence"} or ends[1] != "section"):
            raise ValueError("Section relationship requires a section target and an evidence or block source")
        if self.kind in {RelationshipKind.PREVIOUS_CHUNK, RelationshipKind.NEXT_CHUNK} and (
            ends != ("evidence", "evidence") or self.strength != "proximity"
        ):
            raise ValueError("Chunk adjacency requires evidence endpoints and proximity")
        if self.kind == RelationshipKind.CAPTION and (ends[0] not in {"block", "evidence"} or ends[1] != "block"):
            raise ValueError("Caption relationship requires a caption block target")
        if self.kind == RelationshipKind.CONTINUATION and any(end not in {"block", "evidence"} for end in ends):
            raise ValueError("Continuation requires block or evidence endpoints")
        if set(ends) & {"column", "sheet"} and (self.kind, *ends) not in {
            (RelationshipKind.PARENT, "evidence", "sheet"),
            (RelationshipKind.PARENT, "column", "sheet"),
            (RelationshipKind.CHILD, "sheet", "column"),
            (RelationshipKind.CHILD, "sheet", "evidence"),
        }:
            raise ValueError("Invalid sheet or column relationship")
        if self.strength == "proximity" and self.kind not in {
            RelationshipKind.PREVIOUS_CHUNK, RelationshipKind.NEXT_CHUNK, RelationshipKind.REFERRED_TO_BY,
        }:
            raise ValueError("Structural relationship requires explicit provenance")
        return self


class VerifiedRelationship(MapModel):
    """Cross-document relationship backed by a separate verification artifact."""

    source: VersionedEndpoint
    target: VersionedEndpoint
    verification_ref: Identifier
    kind: Literal["explicit_reference"] = "explicit_reference"
    strength: Literal["explicit"] = "explicit"

    @model_validator(mode="after")
    def valid_scope(self) -> "VerifiedRelationship":
        if self.source.workspace_id != self.target.workspace_id:
            raise ValueError("Relationship endpoints must share a workspace")
        if self.source.document_id == self.target.document_id:
            raise ValueError("Cross-document endpoints must identify different documents")
        return self


class SectionRef(MapModel):
    id: Identifier
    title: str
    heading_path: tuple[str, ...]
    parent_id: Identifier | None = None
    child_ids: tuple[Identifier, ...] = ()
    level: int = Field(ge=1)
    page_refs: tuple[int, ...] = ()


class EvidenceRef(MapModel):
    id: Identifier
    type: EvidenceType
    heading_ids: tuple[Identifier, ...] = ()
    page_refs: tuple[int, ...] = ()
    source_ids: tuple[Identifier, ...] = ()
    embedding_input_ids: tuple[Identifier, ...] = ()


class BlockRef(MapModel):
    id: Identifier
    type: Identifier
    status: BlockStatus
    page: int | None = None


class ColumnRef(MapModel):
    id: Identifier
    name: str
    source_column: int = Field(ge=1)
    types: tuple[CellType, ...] = ()
    units: tuple[str, ...] = ()


class SheetRef(MapModel):
    id: Identifier
    name: str
    source_sheet: int = Field(ge=1)
    row_count: int = Field(ge=0)
    coverage: Literal["complete", "partial", "unavailable"]
    columns: tuple[ColumnRef, ...] = ()
    limitations: tuple[str, ...] = ()


class DatasetRef(MapModel):
    id: Identifier
    artifact_id: Identifier
    capabilities: CapabilitySet


class IndexRef(MapModel):
    status: DenseIndexStatus = "UNAVAILABLE"
    generation: Identifier | None = None
    digest: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    indexed_count: int = Field(default=0, ge=0)
    reason: str | None = None

    @model_validator(mode="after")
    def published_generation(self) -> "IndexRef":
        if self.status == "UNAVAILABLE":
            if self.generation is not None or self.digest is not None or self.indexed_count:
                raise ValueError("Unavailable index cannot advertise a publication")
        elif not (self.generation and self.digest and self.indexed_count):
            raise ValueError("Published index requires a generation, digest and records")
        return self


class Coverage(MapModel):
    status: Literal["COMPLETE", "PARTIAL", "FAILED", "UNAVAILABLE"] = "UNAVAILABLE"
    evidence: int = Field(default=0, ge=0)
    containers: int = Field(default=0, ge=0)
    unresolved: int = Field(default=0, ge=0)
    excluded: int = Field(default=0, ge=0)
    missing_pages: tuple[int, ...] = ()


class SourceSummary(MapModel):
    schema_version: Literal[1] = 1
    workspace_id: Identifier
    document_id: Identifier
    source_version: Identifier
    published_version: Identifier
    filename: Identifier
    document_type: Identifier
    search_key: Identifier
    dataset: DatasetRef | None = None
    dense: IndexRef = Field(default_factory=IndexRef)
    bm25: IndexRef = Field(default_factory=IndexRef)
    coverage: Coverage = Field(default_factory=Coverage)
    limitations: tuple[str, ...] = ()


class DocumentMap(SourceSummary):
    sections: tuple[SectionRef, ...] = ()
    evidence: tuple[EvidenceRef, ...] = ()
    blocks: tuple[BlockRef, ...] = ()
    sheets: tuple[SheetRef, ...] = ()
    edges: tuple[LocalRelationship, ...] = ()

    def endpoint_ids(self) -> set[tuple[EndpointKind, str]]:
        return {
            *(("section", ref.id) for ref in self.sections),
            *(("evidence", ref.id) for ref in self.evidence),
            *(("block", ref.id) for ref in self.blocks),
            *(("sheet", ref.id) for ref in self.sheets),
            *(("column", ref.id) for sheet in self.sheets for ref in sheet.columns),
        }

    @model_validator(mode="after")
    def validate_references(self) -> "DocumentMap":
        endpoints = self.endpoint_ids()
        total = len(self.sections) + len(self.evidence) + len(self.blocks) + len(self.sheets)
        if len(endpoints) != total + sum(len(sheet.columns) for sheet in self.sheets):
            raise ValueError("Duplicate Knowledge Map endpoint")
        if self.sheets and not self.dataset:
            raise ValueError("Sheet endpoints must identify a registered dataset")
        if len(set(self.edges)) != len(self.edges):
            raise ValueError("Duplicate Knowledge Map relationship")
        for edge in self.edges:
            if any((ref.kind, ref.id) not in endpoints for ref in (edge.source, edge.target)):
                raise ValueError("Dangling structural relationship")
        sections = {ref.id: ref for ref in self.sections}
        for ref in self.sections:
            self._validate_ancestry(ref, sections)
        for evidence in self.evidence:
            if any(("section", ref) not in endpoints for ref in evidence.heading_ids):
                raise ValueError("Dangling evidence heading")
            if any(sections[heading].parent_id != parent for parent, heading in zip(
                (None, *evidence.heading_ids), evidence.heading_ids
            )):
                raise ValueError("Evidence heading IDs disagree with ancestry")
            if any(("block", ref) not in endpoints for ref in evidence.source_ids):
                raise ValueError("Dangling evidence source")
        return self

    @staticmethod
    def _validate_ancestry(ref: SectionRef, sections: dict[str, SectionRef]) -> None:
        if len(set(ref.child_ids)) != len(ref.child_ids) or any(
            child not in sections or sections[child].parent_id != ref.id for child in ref.child_ids
        ):
            raise ValueError("Invalid section child")
        titles = [ref.title]
        seen = {ref.id}
        node = ref
        while node.parent_id is not None:
            parent = sections.get(node.parent_id)
            if parent is None or parent.id in seen or node.id not in parent.child_ids:
                raise ValueError("Invalid or cyclic section ancestry")
            seen.add(parent.id)
            titles.append(parent.title)
            node = parent
        if ref.heading_path != tuple(reversed(titles)):
            raise ValueError("Section path disagrees with ancestry")
