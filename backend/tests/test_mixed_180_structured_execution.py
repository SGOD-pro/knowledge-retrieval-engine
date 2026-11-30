"""Regression tests for Mixed 180 structured routing and execution."""

from decimal import Decimal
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
    dtypes: dict[str, InferredDtype] | None = None,
    metadata: dict[str, Any] | None = None,
) -> StructuredTable:
    dtypes = dtypes or {}
    cols = tuple(
        ColumnDefinition(
            col_index=i,
            name=name,
            inferred_dtype=dtypes.get(name, InferredDtype.INTEGER if name in ("Year", "Value") else InferredDtype.STRING),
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


def test_narrative_questions_do_not_route_to_structured_aggregate():
    """Q001, Q014, Q071, and Q053 must route to document search, not structured_aggregate."""
    planner = Planner()
    router = StrategyRouter()

    queries = [
        ("Q001", "How many works were critically analyzed in the attention survey?"),
        ("Q014", "What average attention score did the full attention vector attain in Table 1?"),
        ("Q071", "How many assistant managers are included in that staff table?"),
        ("Q053", "How many regional offices' in-charges did the group interact with?"),
    ]

    for qid, q in queries:
        plan = planner.route(q, workspace_id="ws_mixed_180_baseline")
        assert plan.use_structured_aggregate is False, f"{qid} should not use structured_aggregate in plan"
        assert "structured_aggregate" not in plan.stages, f"{qid} should not have structured_aggregate stage"

        strat = router.route(q, plan=plan, workspace_id="ws_mixed_180_baseline")
        assert "structured_table" not in strat.primary, f"{qid} should not select structured_table as primary"


def _register_test_table(store: MemoryTableStore, table: StructuredTable, ws: str, ver: str) -> None:
    store.store_table(table, ws)
    store.store_schema(table.table_id, ws, table.schema, table.document_id, ver)
    store._versioned_rows[(ws, table.table_id, ver)] = list(table.rows)
    store.publish_active_version(
        table_id=table.table_id,
        workspace_id=ws,
        document_id=table.document_id,
        version=ver,
        manifest={"coverage_complete": True, "source_rows": table.row_count, "persisted_rows": table.row_count},
    )


def test_q115_to_q118_avoids_bogus_units_filter_and_returns_correct_value():
    """Q115 must not bind 'Dollars' to Units when the target metric specifies 'in dollars millions'."""
    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_test_q115"
    b_repo.create_workspace("Test WS", "owner_test", workspace_id=ws)

    doc_id = "doc_financial_survey"
    tid = "survay"
    ver = "v1"

    cols = [
        "Year", "Industry_code_NZSIOC", "Industry_name_NZSIOC",
        "Units", "Variable_code", "Variable_name", "Value"
    ]
    dtypes = {
        "Year": InferredDtype.INTEGER,
        "Value": InferredDtype.INTEGER,
    }
    rows = [
        [2013, "99999", "All industries", "Dollars (millions)", "H01", "Total income", 541042],
        [2013, "99999", "All industries", "Dollars", "H02", "Salaries and wages", 123456],
        [2019, "99999", "All industries", "Dollars (millions)", "H01", "Total income", 728225],
        [2023, "99999", "All industries", "Dollars (millions)", "H01", "Total income", 929033],
        [2025, "99999", "All industries", "Dollars (millions)", "H01", "Total income", 976077],
    ]
    tbl = _build_test_table(tid, doc_id, cols, rows, dtypes=dtypes)
    _register_test_table(store, tbl, ws, ver)

    svc = StructuredQueryService(store, boundary_repo=b_repo)
    q = "What is total income (H01) for All industries (99999) in 2013, in dollars millions?"
    res = svc.execute(q, ws)
    assert res is not None
    assert res.result_value == Decimal("541042")
    assert res.selection_count == 1
    assert "Units" not in res.predicate_columns


def test_q119_signed_metric_delta_calculation():
    """Q119 must compute the signed difference between 2024 and 2025 without using sum."""
    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_test_q119"
    b_repo.create_workspace("Test WS", "owner_test", workspace_id=ws)

    doc_id = "doc_financial_survey"
    tid = "survay"
    ver = "v1"

    cols = [
        "Year", "Industry_code_NZSIOC", "Industry_name_NZSIOC",
        "Units", "Variable_code", "Variable_name", "Value"
    ]
    dtypes = {
        "Year": InferredDtype.INTEGER,
        "Value": InferredDtype.INTEGER,
    }
    rows = [
        [2024, "99999", "All industries", "Dollars (millions)", "H01", "Total income", 980268],
        [2024, "99999", "All industries", "Dollars", "H02", "Total income per employee count", 50000],
        [2025, "99999", "All industries", "Dollars (millions)", "H01", "Total income", 976077],
        [2025, "99999", "All industries", "Dollars", "H02", "Total income per employee count", 49000],
    ]
    tbl = _build_test_table(tid, doc_id, cols, rows, dtypes=dtypes)
    _register_test_table(store, tbl, ws, ver)

    svc = StructuredQueryService(store, boundary_repo=b_repo)
    q = "What is the signed change in total income for All industries from 2024 to 2025, in millions of dollars?"
    res = svc.execute(q, ws)
    assert res is not None
    assert res.operator == "compare"
    assert res.result_value == Decimal("-4191")
    assert res.selection_count == 2
    assert "Total income" in res.predicate_values


def test_unseen_renamed_table_and_changed_values():
    """Verify that structured queries work on unseen table schemas and values without hardcoded logic."""
    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_test_unseen"
    b_repo.create_workspace("Test WS", "owner_test", workspace_id=ws)

    doc_id = "doc_regional_census"
    tid = "regional_employment_stats"
    ver = "v_custom"

    cols = ["Year", "Region_Name", "Metric_Name", "Headcount"]
    dtypes = {"Year": InferredDtype.INTEGER, "Headcount": InferredDtype.INTEGER}
    rows = [
        [2021, "North", "Active Workforce", 15000],
        [2023, "North", "Active Workforce", 18500],
        [2021, "South", "Active Workforce", 12000],
        [2023, "South", "Active Workforce", 11000],
    ]
    tbl = _build_test_table(tid, doc_id, cols, rows, dtypes=dtypes)
    _register_test_table(store, tbl, ws, ver)

    svc = StructuredQueryService(store, boundary_repo=b_repo)
    q = "What was the change in Active Workforce for North from 2021 to 2023 in regional employment stats?"
    res = svc.execute(q, ws)
    assert res is not None
    assert res.operator == "compare"
    assert res.result_value == Decimal("3500")
    assert res.selection_count == 2
