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


def _register_snapshot(b_repo: InMemoryWorkspaceBoundaryRepository, ws: str, doc_id: str, source: str, ver: str, incomplete: bool = False) -> None:
    from schemas.contracts.boundary import DocumentSnapshot

    b_repo.save_document_snapshot(
        DocumentSnapshot(
            workspace_id=ws,
            document_id=doc_id,
            source=source,
            version=ver,
            format="csv",
            incomplete_coverage_flag=incomplete,
            persisted_rows=1,
            total_rows=1,
            created_at="2026-12-02T00:00:00Z",
        )
    )


def _patch_structured_stores(monkeypatch: pytest.MonkeyPatch, store: MemoryTableStore, b_repo: InMemoryWorkspaceBoundaryRepository) -> None:
    import db.table_store as ts_mod
    import db.workspace_boundary_repo as wb_mod
    import services.retrieval.run_structured_aggregate as rsa_mod

    monkeypatch.setattr(ts_mod, "get_shared_table_store", lambda: store)
    monkeypatch.setattr(wb_mod, "get_workspace_boundary_repo", lambda: b_repo)
    monkeypatch.setattr(rsa_mod, "get_shared_table_store", lambda: store)
    monkeypatch.setattr(rsa_mod, "get_workspace_boundary_repo", lambda: b_repo)


def test_schema_bound_routing_executes_lookup_and_max_with_zero_synthesis(monkeypatch: pytest.MonkeyPatch):
    """Dotted-code lookup and single-sided max route through StrategyRouter -> run_structured_aggregate with 0 synthesis calls."""
    from services.langgraph_pipeline import route_query
    from services.retrieval.run_structured_aggregate import execute as run_structured_exec

    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_exec_structured"
    b_repo.create_workspace("Exec WS", "owner_test", workspace_id=ws)

    doc_id = "doc_emp_series"
    tid = "employment_series_quarterly"
    ver = "v_emp_1"
    cols = ["Series_reference", "Period", "Data_value", "Series_title_1"]
    dtypes = {"Period": InferredDtype.DECIMAL, "Data_value": InferredDtype.INTEGER}
    rows = [
        ["BDCQ.SEA1AA", Decimal("2011.06"), 80078, "Filled jobs"],
        ["BDCQ.SEA1AA", Decimal("2025.03"), 99703, "Filled jobs"],
        ["BDCQ.SEA1AA", Decimal("2026.03"), 103593, "Filled jobs"],
    ]
    tbl = _build_test_table(tid, doc_id, cols, rows, dtypes=dtypes)
    _register_test_table(store, tbl, ws, ver)
    _register_snapshot(b_repo, ws, doc_id, "employment_series_quarterly.csv", ver)
    _patch_structured_stores(monkeypatch, store, b_repo)

    # 1. Lookup query (no explicit .csv filename, no sum/total keyword)
    q_lookup = "For employment series BDCQ.SEA1AA, what is the Data_value for period 2011.06?"
    route_state = route_query({"query": q_lookup, "workspace_id": ws, "laya_enabled": False})
    assert route_state["planned_path"] == "structured_aggregate"
    assert "structured_table" in route_state["selected_strategies"]["primary"]

    exec_out = run_structured_exec({
        "workspace_id": ws,
        "query": q_lookup,
        "stage_timings": route_state["stage_timings"],
    })
    assert exec_out["executed_path"] == "structured_aggregate"
    assert exec_out.get("synthesis_calls", 0) == 0
    assert exec_out["final_answer"] == "The Data_value is 80078."
    assert len(exec_out["citations"]) == 1
    cit = exec_out["citations"][0]
    assert cit["document_id"] == doc_id
    assert cit["document_filename"] == "employment_series_quarterly.csv"
    assert cit["document_version"] == ver
    assert cit["table_id"] == tid
    assert cit["operator"] == "lookup"
    assert cit["result_value"] == "80078"

    # 2. Single-sided max query over all supplied periods
    q_max = "What is the maximum filled-jobs observation for BDCQ.SEA1AA over all supplied periods?"
    route_state_max = route_query({"query": q_max, "workspace_id": ws, "laya_enabled": False})
    assert route_state_max["planned_path"] == "structured_aggregate"

    exec_max = run_structured_exec({
        "workspace_id": ws,
        "query": q_max,
        "stage_timings": route_state_max["stage_timings"],
    })
    assert exec_max["executed_path"] == "structured_aggregate"
    assert exec_max.get("synthesis_calls", 0) == 0
    assert exec_max["final_answer"] == "The maximum Data_value is 103593 (at Period 2026.03)."
    assert exec_max["citations"][0]["operator"] == "max"
    assert exec_max["citations"][0]["result_value"] == "103593"
    assert exec_max["citations"][0]["secondary_value"] == "2026.03"
    assert exec_max["citations"][0]["document_version"] == ver


def test_unseen_csv_schema_routing_and_execution(monkeypatch: pytest.MonkeyPatch):
    """Unseen schema routes and executes deterministically with citation lineage and 0 synthesis calls."""
    from services.langgraph_pipeline import route_query
    from services.retrieval.run_structured_aggregate import execute as run_structured_exec

    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_unseen_schema"
    b_repo.create_workspace("Unseen WS", "owner_test", workspace_id=ws)

    doc_id = "doc_grid_energy"
    tid = "regional_energy_output"
    ver = "v_grid_1"
    cols = ["Region", "Quarter", "Megawatts"]
    dtypes = {"Quarter": InferredDtype.DECIMAL, "Megawatts": InferredDtype.INTEGER}
    rows = [
        ["NorthGrid", Decimal("2027.03"), 4120],
        ["NorthGrid", Decimal("2027.06"), 4890],
        ["SouthGrid", Decimal("2027.03"), 3100],
    ]
    tbl = _build_test_table(tid, doc_id, cols, rows, dtypes=dtypes)
    _register_test_table(store, tbl, ws, ver)
    _register_snapshot(b_repo, ws, doc_id, "regional_energy_output.csv", ver)
    _patch_structured_stores(monkeypatch, store, b_repo)

    q = "For region NorthGrid, what is the Megawatts for quarter 2027.03?"
    route_state = route_query({"query": q, "workspace_id": ws, "laya_enabled": False})
    assert route_state["planned_path"] == "structured_aggregate"

    exec_out = run_structured_exec({
        "workspace_id": ws,
        "query": q,
        "stage_timings": route_state["stage_timings"],
    })
    assert exec_out["executed_path"] == "structured_aggregate"
    assert exec_out.get("synthesis_calls", 0) == 0
    assert exec_out["final_answer"] == "The Megawatts is 4120."
    assert exec_out["citations"][0]["document_filename"] == "regional_energy_output.csv"
    assert exec_out["citations"][0]["document_version"] == ver


def test_structured_routing_negative_controls(monkeypatch: pytest.MonkeyPatch):
    """Negative controls: narrative PDF table ref, ambiguous binding, and stale/unavailable data."""
    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_neg_controls"
    b_repo.create_workspace("Neg WS", "owner_test", workspace_id=ws)

    # Register two tables sharing 'Value' for ambiguity checks
    t1 = _build_test_table("alpha_metrics", "doc_a", ["Category", "Value"], [["X", 10]], dtypes={"Value": InferredDtype.INTEGER})
    t2 = _build_test_table("beta_metrics", "doc_b", ["Category", "Value"], [["Y", 20]], dtypes={"Value": InferredDtype.INTEGER})
    _register_test_table(store, t1, ws, "v_a1")
    _register_test_table(store, t2, ws, "v_b1")
    _register_snapshot(b_repo, ws, "doc_a", "alpha_metrics.csv", "v_a1")
    _register_snapshot(b_repo, ws, "doc_b", "beta_metrics.csv", "v_b1")

    router = StrategyRouter()
    planner = Planner()

    # 1. Narrative PDF table reference must never route to structured_table
    q_pdf = "What average attention score did the full attention vector attain in Table 1?"
    plan_pdf = planner.route(q_pdf, workspace_id=ws)
    sel_pdf = router.route(q_pdf, plan=plan_pdf, workspace_id=ws, table_store=store, boundary_repo=b_repo)
    assert "structured_table" not in sel_pdf.primary

    # 2. Ambiguous binding without explicit tabular ref falls back to general retrieval
    q_ambig_no_ref = "What is the total value?"
    plan_ambig = planner.route(q_ambig_no_ref, workspace_id=ws)
    sel_ambig = router.route(q_ambig_no_ref, plan=plan_ambig, workspace_id=ws, table_store=store, boundary_repo=b_repo)
    assert "structured_table" not in sel_ambig.primary

    # 3. Ambiguous binding WITH explicit tabular ref routes to structured_table -> clarification
    from services.retrieval.run_structured_aggregate import execute as run_structured_exec

    _patch_structured_stores(monkeypatch, store, b_repo)
    q_ambig_ref = "What is the total value in the dataset?"
    plan_ambig_ref = planner.route(q_ambig_ref, workspace_id=ws)
    sel_ambig_ref = router.route(q_ambig_ref, plan=plan_ambig_ref, workspace_id=ws, table_store=store, boundary_repo=b_repo)
    assert "structured_table" in sel_ambig_ref.primary
    ambig_exec = run_structured_exec({"workspace_id": ws, "query": q_ambig_ref})
    assert ambig_exec["executed_path"] == "structured_aggregate_ambiguous"
    assert ambig_exec["terminal_state"] == "CLARIFICATION_REQUIRED"

    # 4. Stale snapshot version blocks structured routing
    t_single = _build_test_table("gamma_metrics", "doc_g", ["Region", "Revenue"], [["West", 500]], dtypes={"Revenue": InferredDtype.INTEGER})
    ws_stale = "ws_stale"
    b_repo.create_workspace("Stale WS", "owner_test", workspace_id=ws_stale)
    _register_test_table(store, t_single, ws_stale, "v_g2")
    _register_snapshot(b_repo, ws_stale, "doc_g", "gamma_metrics.csv", "v_g1")  # stale v_g1 != active v_g2

    q_stale = "For region West, what is the Revenue?"
    sel_stale = router.route(q_stale, workspace_id=ws_stale, table_store=store, boundary_repo=b_repo)
    assert "structured_table" not in sel_stale.primary

    # 5. Incomplete coverage blocks structured routing
    ws_inc = "ws_incomplete"
    b_repo.create_workspace("Inc WS", "owner_test", workspace_id=ws_inc)
    _register_test_table(store, t_single, ws_inc, "v_g1")
    _register_snapshot(b_repo, ws_inc, "doc_g", "gamma_metrics.csv", "v_g1", incomplete=True)
    sel_inc = router.route(q_stale, workspace_id=ws_inc, table_store=store, boundary_repo=b_repo)
    assert "structured_table" not in sel_inc.primary


def test_dynamodb_exact_lookup_uses_gsi1_single_request_and_preserves_duplicates():
    """Exact lookup uses GSI1 in 1 query request when indexed, preserving duplicate-match AmbiguousBindingError."""
    from db.table_store.dynamodb_store import DynamoDBTableStore

    class _FakeDynamoTable:
        def __init__(self, items_by_gsi1: dict[str, list[dict[str, Any]]], active_ver: str, indexed_cols: list[int]):
            self.items_by_gsi1 = items_by_gsi1
            self.active_ver = active_ver
            self.indexed_cols = indexed_cols
            self.query_calls = 0

        def get_item(self, Key: dict[str, Any]) -> dict[str, Any]:
            if Key.get("SK") == "ACTIVE_VERSION":
                return {
                    "Item": {
                        "active_version": self.active_ver,
                        "coverage_complete": True,
                        "cell_index_complete": True,
                        "indexed_columns": self.indexed_cols,
                    }
                }
            if Key.get("SK") == "SCHEMA":
                cols = [
                    {"col_index": 0, "name": "Series_reference", "inferred_dtype": "string"},
                    {"col_index": 1, "name": "Period", "inferred_dtype": "decimal"},
                    {"col_index": 2, "name": "Data_value", "inferred_dtype": "integer"},
                ]
                return {
                    "Item": {
                        "document_id": "doc_emp",
                        "schema_json": '{"columns": ' + __import__("json").dumps(cols) + ', "header_rows": [0], "header_topology": "single_row", "confidence": 1.0}',
                    }
                }
            return {}

        def query(self, **kwargs: Any) -> dict[str, Any]:
            self.query_calls += 1
            assert kwargs.get("IndexName") == "GSI1"
            # Extract GSI1PK value from KeyConditionExpression
            expr = kwargs["KeyConditionExpression"]
            gsi1_pk = expr._values[1]
            return {"Items": self.items_by_gsi1.get(gsi1_pk, [])}

    import json as _json
    def _make_row_item(row_idx: int, series: str, period: str, val: int) -> dict[str, Any]:
        cells = [
            {"cell_id": f"c0_{row_idx}", "row_index": row_idx, "col_index": 0, "coordinate": f"R{row_idx}C1", "raw_value": series, "normalized_value": series, "inferred_dtype": "string"},
            {"cell_id": f"c1_{row_idx}", "row_index": row_idx, "col_index": 1, "coordinate": f"R{row_idx}C2", "raw_value": period, "normalized_value": period, "inferred_dtype": "decimal"},
            {"cell_id": f"c2_{row_idx}", "row_index": row_idx, "col_index": 2, "coordinate": f"R{row_idx}C3", "raw_value": str(val), "normalized_value": val, "inferred_dtype": "integer"},
        ]
        return {"row_id": f"row_{row_idx}", "row_index": row_idx, "cells_json": _json.dumps(cells), "is_header": False}

    ws = "ws_gsi1_test"
    tid = "emp_tbl"
    ver = "v_1"
    gsi_key_unique = f"CELL#{ws}#{tid}#V#{ver}#C#0#V#bdcq.sea1aa"
    gsi_key_dup = f"CELL#{ws}#{tid}#V#{ver}#C#0#V#bdcq.dup"

    fake_tbl = _FakeDynamoTable(
        items_by_gsi1={
            gsi_key_unique: [
                _make_row_item(1, "BDCQ.SEA1AA", "2011.06", 80078),
                _make_row_item(2, "BDCQ.SEA1AA", "2025.03", 99703),
            ],
            gsi_key_dup: [
                _make_row_item(3, "BDCQ.DUP", "2011.06", 100),
                _make_row_item(4, "BDCQ.DUP", "2011.06", 200),
            ],
        },
        active_ver=ver,
        indexed_cols=[0],
    )
    store = DynamoDBTableStore(table_name="kre-table", client=object(), resource=object())
    store._resource = type("R", (), {"Table": lambda self, name: fake_tbl})()

    from db.table_store.base import AggregateOp, Predicate, PredicateOp

    store.reset_query_telemetry()
    val, cnt, r_ids, r_idx, digest = store.execute_single_pass_query(
        table_id=tid,
        workspace_id=ws,
        column_index=2,
        op=AggregateOp.SUM,
        predicates=[
            Predicate(column_index=0, op=PredicateOp.EQ, value="BDCQ.SEA1AA"),
            Predicate(column_index=1, op=PredicateOp.EQ, value=Decimal("2011.06")),
        ],
        version=ver,
        total_rows_hint=26059,
    )
    assert val == Decimal("80078")
    assert cnt == 1
    assert r_ids == ["row_1"]
    assert fake_tbl.query_calls == 1
    assert store.last_query_telemetry["dynamodb_query_pages"] == 2  # 1 ACTIVE_VERSION check + 1 GSI1 query

    # Duplicate match still triggers count > 1 (AmbiguousBindingError in StructuredQueryService)
    val_dup, cnt_dup, r_ids_dup, _, _ = store.execute_single_pass_query(
        table_id=tid,
        workspace_id=ws,
        column_index=2,
        op=AggregateOp.SUM,
        predicates=[
            Predicate(column_index=0, op=PredicateOp.EQ, value="BDCQ.DUP"),
            Predicate(column_index=1, op=PredicateOp.EQ, value=Decimal("2011.06")),
        ],
        version=ver,
        total_rows_hint=26059,
    )
    assert cnt_dup == 2
    assert r_ids_dup == ["row_3", "row_4"]

    # Partial index (cell_index_complete=False) or stale version must NOT use GSI1
    assert store._get_indexed_columns(tid, ws, "stale_v0") == set()

    class _PartialIndexTable(_FakeDynamoTable):
        def get_item(self, Key: dict[str, Any]) -> dict[str, Any]:
            res = super().get_item(Key=Key)
            if Key.get("SK") == "ACTIVE_VERSION" and "Item" in res:
                res["Item"]["cell_index_complete"] = False
            return res

    partial_tbl = _PartialIndexTable(fake_tbl.items_by_gsi1, active_ver=ver, indexed_cols=[0])
    partial_store = DynamoDBTableStore(table_name="kre-table", client=object(), resource=object())
    partial_store._resource = type("R", (), {"Table": lambda self, name: partial_tbl})()
    assert partial_store._get_indexed_columns(tid, ws, ver) == set()


def test_multi_source_and_group_argmax_queries_preserve_fallback_routing():
    """Multi-source phrasing and group argmax/listing queries must not route to single-table structured_table."""
    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_routing_guards"
    b_repo.create_workspace("Guard WS", "owner_test", workspace_id=ws)

    tbl = _build_test_table(
        "regional_sales",
        "doc_sales",
        ["Region", "Year", "Revenue"],
        [["North", 2025, 100], ["South", 2025, 200]],
        dtypes={"Year": InferredDtype.INTEGER, "Revenue": InferredDtype.INTEGER},
    )
    _register_test_table(store, tbl, ws, "v1")
    _register_snapshot(b_repo, ws, "doc_sales", "regional_sales.csv", "v1")

    router = StrategyRouter()
    planner = Planner()
    guarded_queries = [
        "Give the total Revenue for North in regional_sales and the headcount from the report, separately.",
        "Give the count of records in regional_sales and the EPS from 10-Q without combining units.",
        "Which region has the largest Revenue in regional_sales?",
        "List every region with fewer than 150 Revenue in regional_sales.",
    ]
    for q in guarded_queries:
        plan = planner.route(q, workspace_id=ws)
        sel = router.route(q, plan=plan, workspace_id=ws, table_store=store, boundary_repo=b_repo)
        assert "structured_table" not in sel.primary, f"Query unexpectedly routed to structured_table: {q}"


def test_single_sided_min_includes_temporal_label_and_secondary_value():
    """Single-sided min query returns operator='min' and records the matching Period label."""
    store = MemoryTableStore()
    b_repo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_min_label"
    b_repo.create_workspace("Min WS", "owner_test", workspace_id=ws)

    tbl = _build_test_table(
        "series_obs",
        "doc_series",
        ["Series_reference", "Period", "Data_value"],
        [
            ["BDCQ.SEA1AA", Decimal("2011.06"), 80078],
            ["BDCQ.SEA1AA", Decimal("2020.12"), 103593],
        ],
        dtypes={"Period": InferredDtype.DECIMAL, "Data_value": InferredDtype.INTEGER},
    )
    _register_test_table(store, tbl, ws, "v1")

    svc = StructuredQueryService(store, boundary_repo=b_repo)
    res = svc.execute("What is the minimum Data_value for BDCQ.SEA1AA over all supplied periods?", ws)
    assert res is not None
    assert res.operator == "min"
    assert res.result_value == 80078
    assert res.secondary_value == "2011.06"
    assert res.answer_text == "The minimum Data_value is 80078 (at Period 2011.06)."


def test_dynamodb_parallel_sk_ranges_and_gsi1_write_population():
    """Parallel SK range reads merge all shards deterministically and write_row_batch_with_checkpoint sets GSI1 keys."""
    import json as _json
    from db.table_store.base import AggregateOp
    from db.table_store.dynamodb_store import DynamoDBTableStore
    from schemas.structured_table import TableCell, TableRow

    captured_batches: list[list[dict[str, Any]]] = []

    class _FakeClient:
        def transact_write_items(self, TransactItems: list[dict[str, Any]]) -> None:
            captured_batches.append(TransactItems)

    class _ShardedTable:
        def __init__(self):
            self.query_calls = 0

        def get_item(self, Key: dict[str, Any]) -> dict[str, Any]:
            if Key.get("SK") == "ACTIVE_VERSION":
                return {"Item": {"active_version": "v1", "coverage_complete": True, "cell_index_complete": False}}
            return {}

        def query(self, **kwargs: Any) -> dict[str, Any]:
            self.query_calls += 1
            expr = kwargs["KeyConditionExpression"]
            # And(Eq(PK, ...), Between(SK, start, end))
            sk_cond = expr._values[1]
            start_sk = sk_cond._values[1]
            # Return one matching row in first shard and one in second shard
            if start_sk == "ROW#0000000000":
                cells = [{"cell_id": "c1", "row_index": 1, "col_index": 0, "coordinate": "R1C1", "raw_value": "10", "normalized_value": 10, "inferred_dtype": "integer"}]
                return {"Items": [{"row_id": "r1", "row_index": 1, "cells_json": _json.dumps(cells), "is_header": False}]}
            if start_sk == "ROW#0000002001":
                cells = [{"cell_id": "c2", "row_index": 3500, "col_index": 0, "coordinate": "R3500C1", "raw_value": "25", "normalized_value": 25, "inferred_dtype": "integer"}]
                return {"Items": [{"row_id": "r2", "row_index": 3500, "cells_json": _json.dumps(cells), "is_header": False}]}
            return {"Items": []}

    sharded_tbl = _ShardedTable()
    store = DynamoDBTableStore(table_name="kre-table", client=_FakeClient(), resource=object())
    store._resource = type("R", (), {"Table": lambda self, name: sharded_tbl})()

    # 1. Parallel SK range execution merges across shards
    val, cnt, r_ids, r_idx, _ = store.execute_single_pass_query(
        table_id="t_sharded",
        workspace_id="ws_sharded",
        column_index=0,
        op=AggregateOp.SUM,
        version="v1",
        total_rows_hint=4000,
    )
    assert val == Decimal("35")
    assert cnt == 2
    assert sorted(r_ids) == ["r1", "r2"]
    assert sharded_tbl.query_calls == 2

    # 2. write_row_batch_with_checkpoint writes GSI1PK/GSI1SK on non-header rows only
    rows = [
        TableRow(row_id="hdr", row_index=0, is_header=True, cells=(TableCell(cell_id="h0", row_index=0, col_index=0, coordinate="R0C1", raw_value="Code", normalized_value="Code"),)),
        TableRow(row_id="r1", row_index=1, is_header=False, cells=(TableCell(cell_id="c0", row_index=1, col_index=0, coordinate="R1C1", raw_value="ABC.1", normalized_value="ABC.1"),)),
    ]
    store.write_row_batch_with_checkpoint(
        table_id="t_idx",
        workspace_id="ws_idx",
        document_id="doc_idx",
        version="v1",
        rows=rows,
        checkpoint_batch=1,
        source_rows=2,
        attempted_rows=2,
        persisted_rows=2,
        rejected_rows=0,
        parser_version="1.0.0",
        schema_version="s1",
        content_hash="h1",
        indexed_columns=[0],
    )
    put_items = [act["Put"]["Item"] for act in captured_batches[0] if "Put" in act and act["Put"]["Item"]["SK"]["S"].startswith("ROW#")]
    assert "GSI1PK" not in put_items[0]
    assert put_items[1]["GSI1PK"]["S"] == "CELL#ws_idx#t_idx#V#v1#C#0#V#abc.1"
    assert put_items[1]["GSI1SK"]["S"] == "ROW#0000000001"
