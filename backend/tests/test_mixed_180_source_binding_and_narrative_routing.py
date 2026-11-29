"""Regression tests for Mixed 180 source binding narrative routing and cover page evidence."""

import os
from pathlib import Path
from typing import Any
import pytest

from db.table_store.memory_store import MemoryTableStore
from db.workspace_boundary_repo import InMemoryWorkspaceBoundaryRepository
from schemas.structured_table import (
    ColumnDefinition,
    HeaderTopology,
    InferredDtype,
    StructuredTable,
    TableCell,
    TableRow,
    TableSchema,
)
from services.retrieval.planner import Planner
from services.retrieval.strategy_router import StrategyRouter
from services.retrieval.structured_query_service import (
    AmbiguousBindingError,
    StructuredQueryService,
)


def _build_test_table(
    table_id: str,
    doc_id: str,
    columns: list[str],
    rows_data: list[list[Any]],
    metadata: dict[str, Any] | None = None,
) -> StructuredTable:
    cols = tuple(
        ColumnDefinition(
            col_index=i,
            name=name,
            inferred_dtype=InferredDtype.INTEGER if name == "Year" else InferredDtype.STRING,
            sample_values=(),
            null_ratio=0.0,
        )
        for i, name in enumerate(columns)
    )
    schema = TableSchema(
        columns=cols,
        header_rows=(0,),
        header_topology=HeaderTopology.SINGLE_ROW,
        confidence=1.0,
        metadata=metadata or {},
    )
    table_rows = []
    for r_idx, r_vals in enumerate(rows_data):
        cells = tuple(
            TableCell(
                cell_id=f"{table_id}:cell:{r_idx+1}:{c_idx+1}",
                row_index=r_idx + 1,
                col_index=c_idx,
                coordinate=f"R{r_idx+1}C{c_idx+1}",
                raw_value=str(v),
                normalized_value=v,
            )
            for c_idx, v in enumerate(r_vals)
        )
        table_rows.append(
            TableRow(
                row_id=f"{table_id}:row:{r_idx+1}",
                row_index=r_idx + 1,
                cells=cells,
            )
        )
    return StructuredTable(
        table_id=table_id,
        document_id=doc_id,
        sheet_name=None,
        page_number=None,
        schema=schema,
        rows=tuple(table_rows),
        row_count=len(table_rows),
        col_count=len(cols),
    )


def test_q109_alias_resolution_and_negative_parenthesized_qualifier():
    """Q109 must resolve dataset alias from authorized metadata and ignore negative parenthetical notes."""
    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_test_q109"
    b_repo.create_workspace("Test WS", "owner_test", workspace_id=ws)

    doc_id = "doc_bills_1976"
    tid = "rs_status_bill_passed_assent_1952_2016"
    version = "ver_1976_hash"

    cols = ["Year", "Bill No.", "Short Title", "Assent Date"]
    rows = []
    for i in range(24):
        rows.append([1976, f"Bill_{i+1}", f"Title_{i+1}", f"10/05/1976"])
    for i in range(10):
        rows.append([1977, f"Bill_77_{i+1}", f"Title_77_{i+1}", f"10/05/1977"])

    table = _build_test_table(
        table_id=tid,
        doc_id=doc_id,
        columns=cols,
        rows_data=rows,
        metadata={
            "document_id": doc_id,
            "workspace_id": ws,
            "table_id": tid,
            "document_version": version,
            "aliases": ["Rajya Sabha assent", "rajya sabha assent dataset"],
        },
    )

    store.store_table(table, ws)
    store.publish_active_version(
        table_id=tid,
        workspace_id=ws,
        document_id=doc_id,
        version=version,
        manifest={"coverage_complete": True, "source_rows": 34, "persisted_rows": 34},
    )
    b_repo.create_source(workspace_id=ws, title="Rajya Sabha assent", source_id=doc_id)

    svc = StructuredQueryService(store, boundary_repo=b_repo)
    query = "How many bill records have Year exactly 1976 in the Rajya Sabha assent dataset (not assent-date year)?"

    result = svc.execute(query, ws)
    assert result is not None
    assert result.table_id == tid
    assert result.operator == "count"
    assert result.selection_count == 24
    assert result.result_value in (24, "24")
    assert result.predicate_columns == ["Year"]
    assert result.predicate_values == [1976]


def test_q109_renamed_dataset_with_different_values():
    """Test renamed dataset with different row values and authorized alias."""
    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_test_renamed_dataset"
    b_repo.create_workspace("Test WS", "owner_test", workspace_id=ws)

    doc_id = "doc_custom_bills"
    tid = "custom_legislative_records_table"
    version = "ver_custom_v1"

    cols = ["Year", "Bill No.", "Short Title"]
    rows = []
    for i in range(5):
        rows.append([1976, f"B_{i}", f"T_{i}"])
    for i in range(15):
        rows.append([1980, f"B_old_{i}", f"T_old_{i}"])

    table = _build_test_table(
        table_id=tid,
        doc_id=doc_id,
        columns=cols,
        rows_data=rows,
        metadata={
            "document_id": doc_id,
            "workspace_id": ws,
            "table_id": tid,
            "document_version": version,
            "aliases": ["custom legislative assent", "custom legislative bills"],
        },
    )

    store.store_table(table, ws)
    store.publish_active_version(
        table_id=tid,
        workspace_id=ws,
        document_id=doc_id,
        version=version,
        manifest={"coverage_complete": True, "source_rows": 20, "persisted_rows": 20},
    )
    b_repo.create_source(workspace_id=ws, title="custom legislative assent", source_id=doc_id)

    svc = StructuredQueryService(store, boundary_repo=b_repo)
    query = "How many bill records have Year exactly 1976 in the custom legislative assent dataset?"

    result = svc.execute(query, ws)
    assert result is not None
    assert result.table_id == tid
    assert result.operator == "count"
    assert result.selection_count == 5
    assert result.result_value in (5, "5")
    assert result.predicate_columns == ["Year"]
    assert result.predicate_values == [1976]


def test_q109_ambiguous_and_unknown_aliases_request_clarification():
    """Ambiguous or unknown dataset aliases must raise AmbiguousBindingError."""
    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_test_ambiguity"
    b_repo.create_workspace("Test WS", "owner_test", workspace_id=ws)

    t1 = _build_test_table(
        table_id="table_alpha",
        doc_id="doc_a",
        columns=["Year", "Count"],
        rows_data=[[1976, 1]],
        metadata={"aliases": ["shared assent archive"]},
    )
    t2 = _build_test_table(
        table_id="table_beta",
        doc_id="doc_b",
        columns=["Year", "Count"],
        rows_data=[[1976, 2]],
        metadata={"aliases": ["shared assent archive"]},
    )
    for t in (t1, t2):
        store.store_table(t, ws)
        store.store_schema(t.table_id, ws, t.schema, t.document_id, "v1")
        store.publish_active_version(
            table_id=t.table_id,
            workspace_id=ws,
            document_id=t.document_id,
            version="v1",
            manifest={"coverage_complete": True, "source_rows": 1, "persisted_rows": 1},
        )

    svc = StructuredQueryService(store, boundary_repo=b_repo)

    # Unknown alias
    with pytest.raises(AmbiguousBindingError):
        svc.execute("How many records have Year exactly 1976 in the unknown nonexistent dataset?", ws)

    # Ambiguous alias shared by two active tables
    with pytest.raises(AmbiguousBindingError):
        svc.execute("How many records have Year exactly 1976 in the shared assent archive dataset?", ws)


def test_q053_requires_tabular_evidence_not_just_how_many_and_workspace_tables():
    """Q053 narrative question must not dispatch to structured table even when tables exist in workspace."""
    router = StrategyRouter()

    planner = Planner()
    q_narrative = "How many regional offices' in-charges did the group interact with?"

    plan = planner.route(q_narrative, workspace_id="ws_mixed_180_baseline")
    assert plan.use_structured_aggregate is False
    assert "structured_aggregate" not in plan.stages

    decision = router.route(
        query=q_narrative,
        plan=plan,
        workspace_id="ws_mixed_180_baseline",
    )
    assert "structured_table" not in decision.primary


def test_genuine_ambiguous_table_question_requires_clarification():
    """Genuine table question without specific table name should route to structured and ask for clarification."""
    router = StrategyRouter()

    planner = Planner()
    q_table = "What is the total income across all rows in the dataset?"
    plan = planner.route(q_table, workspace_id="ws_mixed_180_baseline")
    decision = router.route(
        query=q_table,
        plan=plan,
        workspace_id="ws_mixed_180_baseline",
    )
    assert "structured_table" in decision.primary
