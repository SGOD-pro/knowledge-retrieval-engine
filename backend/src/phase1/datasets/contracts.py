"""Versioned tabular source records and pre-registration dataset references."""

from dataclasses import dataclass
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

CellType = Literal[
    "null", "string", "integer", "decimal", "boolean", "date", "datetime", "time", "duration", "error",
]
CacheStatus = Literal["unverified", "missing", "unavailable"]
WorkbookFormat = Literal["csv", "xls", "xlsx", "xlsm"]
HeaderPolicy = Literal["auto", "first_row", "none"]
HeaderDetection = Literal["confirmed", "inferred", "unresolved", "none", "empty", "unavailable"]
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


@dataclass(frozen=True, slots=True)
class Cell:
    type: CellType
    value: str | int | bool | None
    raw: str | None = None
    unit: str | None = None
    formula: str | None = None
    cache_status: CacheStatus | None = None
    formula_kind: str | None = None
    formula_ref: str | None = None
    formula_anchor: str | None = None
    formula_attributes: tuple[tuple[str, str], ...] = ()

    def __post_init__(self) -> None:
        # JSON numbers would lose large integers in consumers that use IEEE 754.
        if self.type == "integer" and type(self.value) is int:
            object.__setattr__(self, "value", str(self.value))
        expected = {"null": type(None), "boolean": bool}.get(self.type, str)
        if type(self.value) is not expected:
            raise ValueError("Dataset cell value and type disagree")


class DatasetModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class RowRecord(DatasetModel):
    row_id: str
    source_row: int = Field(ge=1)
    kind: Literal["header", "record"]
    cells: tuple[Cell, ...]


class ColumnProfile(DatasetModel):
    column_id: str
    source_column: int = Field(ge=1)
    name: str
    types: tuple[CellType, ...]
    units: tuple[str, ...]
    null_count: int = Field(ge=0)
    empty_string_count: int = Field(ge=0)


class SheetProfile(DatasetModel):
    sheet_id: str
    source_sheet: int = Field(ge=1)
    name: str
    visibility: str
    header_row: int | None = Field(default=None, ge=1)
    header_policy: HeaderPolicy = "auto"
    header_detection: HeaderDetection
    row_count: int = Field(ge=0)
    record_count: int = Field(ge=0)
    columns: tuple[ColumnProfile, ...]
    coverage: Literal["complete", "partial", "unavailable"]
    limitations: tuple[str, ...]
    formula_availability: Literal["not_applicable", "unavailable", "source_metadata"]
    formula_cells: int | None = Field(default=None, ge=0)
    formula_cache_unverified: int | None = Field(default=None, ge=0)
    formula_cache_missing: int | None = Field(default=None, ge=0)
    formula_expression_unavailable: int | None = Field(default=None, ge=0)
    records_path: str
    records_sha256: Digest
    schema_sha256: Digest


class DatasetSourceRef(DatasetModel):
    """Immutable source and locator before a storage provider registers a dataset."""

    kind: Literal["dataset_source"] = "dataset_source"
    schema_version: Literal[1] = 1
    workspace_id: str
    document_id: str
    dataset_id: str
    artifact_id: str
    source_version: str
    source_sha256: Digest
    sheet_id: str
    records_path: str
    records_sha256: Digest
    schema_sha256: Digest
    total_rows: int = Field(ge=0)
    total_columns: int = Field(ge=0)


class DatasetManifest(DatasetModel):
    schema_version: Literal[2] = 2
    record_encoding: Literal["kre-typed-jsonl-v1"] = "kre-typed-jsonl-v1"
    workspace_id: str
    document_id: str
    dataset_id: str
    artifact_id: str
    source_version: str
    source_sha256: Digest
    source_bytes: int = Field(gt=0)
    filename: str
    format: WorkbookFormat
    encoding: Literal["utf-8", "utf-8-sig", "latin-1"] | None = None
    coverage: Literal["complete", "partial"]
    limitations: tuple[str, ...]
    header_policy: HeaderPolicy = "auto"
    sheet_header_policies: dict[str, HeaderPolicy] = Field(default_factory=dict)
    schema_authorized: bool = True
    include_samples: bool
    sheets: tuple[SheetProfile, ...] = Field(min_length=1)
    descriptor_sha256: Digest
    index_sha256: Digest

    def display_column_name(self, column: ColumnProfile, sheet: SheetProfile | None = None) -> str:
        if sheet is not None and sheet.header_detection != "confirmed":
            return f"Column {column.source_column}"
        if not self.schema_authorized:
            return f"Column {column.source_column}"
        return column.name

    def reference_for(self, sheet: SheetProfile) -> DatasetSourceRef:
        return DatasetSourceRef(
            workspace_id=self.workspace_id,
            document_id=self.document_id,
            dataset_id=self.dataset_id,
            artifact_id=self.artifact_id,
            source_version=self.source_version,
            source_sha256=self.source_sha256,
            sheet_id=sheet.sheet_id,
            records_path=sheet.records_path,
            records_sha256=sheet.records_sha256,
            schema_sha256=sheet.schema_sha256,
            total_rows=sheet.row_count,
            total_columns=len(sheet.columns),
        )
