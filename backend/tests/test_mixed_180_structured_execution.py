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
    """GSI1 completeness fallback: delayed/partial/oversized/missing fall back to pinned base table; paginated duplicates resolve via GSI1."""
    from db.table_store.dynamodb_store import DynamoDBTableStore

    class _FakeDynamoTable:
        def __init__(
            self,
            items_by_gsi1: dict[str, list[list[dict[str, Any]]]],
            base_items: list[dict[str, Any]],
            active_ver: str,
            indexed_cols: list[int],
        ):
            self.items_by_gsi1 = items_by_gsi1
            self.base_items = base_items
            self.active_ver = active_ver
            self.indexed_cols = indexed_cols
            self.gsi_query_calls = 0
            self.base_query_calls = 0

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
            if kwargs.get("IndexName") == "GSI1":
                self.gsi_query_calls += 1
                expr = kwargs["KeyConditionExpression"]
                gsi1_pk = expr._values[1]
                pages = self.items_by_gsi1.get(gsi1_pk, [[]])
                page_idx = kwargs.get("ExclusiveStartKey", {}).get("page", 0)
                items = pages[page_idx] if page_idx < len(pages) else []
                out: dict[str, Any] = {"Items": items}
                if page_idx + 1 < len(pages):
                    out["LastEvaluatedKey"] = {"page": page_idx + 1}
                return out
            self.base_query_calls += 1
            return {"Items": self.base_items}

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
    long_code = "L" * 2060
    r1 = _make_row_item(1, "BDCQ.DELAYED", "2011.06", 80078)
    r2 = _make_row_item(2, "BDCQ.PARTIAL_DUP", "2011.06", 100)
    r3 = _make_row_item(3, "BDCQ.PARTIAL_DUP", "2011.06", 200)
    r4 = _make_row_item(4, long_code, "2011.06", 400)
    r5 = _make_row_item(5, "BDCQ.PAGED_DUP", "2011.06", 500)
    r6 = _make_row_item(6, "BDCQ.PAGED_DUP", "2011.06", 600)

    fake_tbl = _FakeDynamoTable(
        items_by_gsi1={
            f"CELL#{ws}#{tid}#V#{ver}#C#0#V#bdcq.delayed": [[]],  # delayed -> 0 in GSI1, 1 in base
            f"CELL#{ws}#{tid}#V#{ver}#C#0#V#bdcq.partial_dup": [[r2]],  # partial -> 1 in GSI1, 2 in base
            f"CELL#{ws}#{tid}#V#{ver}#C#0#V#bdcq.paged_dup": [[r5], [r6]],  # paginated across 2 GSI1 pages
        },
        base_items=[r1, r2, r3, r4, r5, r6],
        active_ver=ver,
        indexed_cols=[0],
    )
    store = DynamoDBTableStore(table_name="kre-table", client=object(), resource=object())
    store._resource = type("R", (), {"Table": lambda self, name: fake_tbl})()

    from db.table_store.base import AggregateOp, Predicate, PredicateOp

    # 1. Paginated duplicate (>= 2 matches): unique lookup short-circuits via GSI1 (0 base scans),
    # while full-selection callers (query_rows limit=None, non-lookup SUM) fall back to base table.
    fake_tbl.gsi_query_calls = 0
    fake_tbl.base_query_calls = 0
    _, cnt_pg_lookup, r_ids_pg_lookup, _, _ = store.execute_single_pass_query(
        tid,
        ws,
        2,
        AggregateOp.SUM,
        predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.PAGED_DUP")],
        version=ver,
        is_unique_lookup=True,
    )
    assert cnt_pg_lookup == 2
    assert r_ids_pg_lookup == ["row_5", "row_6"]
    assert fake_tbl.gsi_query_calls == 2
    assert fake_tbl.base_query_calls == 0

    qr_pg = store.query_rows(tid, ws, predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.PAGED_DUP")], version=ver)
    val_pg, cnt_pg, r_ids_pg, _, _ = store.execute_single_pass_query(
        tid, ws, 2, AggregateOp.SUM, predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.PAGED_DUP")], version=ver
    )
    assert len(qr_pg) == 2
    assert cnt_pg == 2
    assert val_pg == Decimal("1100")
    assert r_ids_pg == ["row_5", "row_6"]
    assert fake_tbl.base_query_calls == 2

    # 2. Delayed entry (0 in GSI1, 1 in base) falls back to base table for unique result
    qr_del = store.query_rows(tid, ws, predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.DELAYED")], version=ver)
    val_del, cnt_del, r_ids_del, _, _ = store.execute_single_pass_query(
        tid, ws, 2, AggregateOp.SUM, predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.DELAYED")], version=ver
    )
    assert len(qr_del) == 1
    assert cnt_del == 1
    assert val_del == Decimal("80078")
    assert r_ids_del == ["row_1"]

    # 3. Partial duplicate (1 in GSI1, 2 in base) falls back to base table to preserve ambiguity
    qr_pdup = store.query_rows(tid, ws, predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.PARTIAL_DUP")], version=ver)
    _, cnt_pdup, r_ids_pdup, _, _ = store.execute_single_pass_query(
        tid, ws, 2, AggregateOp.SUM, predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.PARTIAL_DUP")], version=ver
    )
    assert len(qr_pdup) == 2
    assert cnt_pdup == 2
    assert r_ids_pdup == ["row_2", "row_3"]

    # 4. Missing row (0 in GSI1, 0 in base) falls back to base table and returns 0
    qr_miss = store.query_rows(tid, ws, predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.MISSING")], version=ver)
    _, cnt_miss, _, _, _ = store.execute_single_pass_query(
        tid, ws, 2, AggregateOp.SUM, predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.MISSING")], version=ver
    )
    assert len(qr_miss) == 0
    assert cnt_miss == 0

    # 5. Oversized key (>2048 bytes) skips GSI1 and resolves via base table
    qr_over = store.query_rows(tid, ws, predicates=[Predicate(0, PredicateOp.EQ, long_code)], version=ver)
    val_over, cnt_over, _, _, _ = store.execute_single_pass_query(
        tid, ws, 2, AggregateOp.SUM, predicates=[Predicate(0, PredicateOp.EQ, long_code)], version=ver
    )
    assert len(qr_over) == 1
    assert cnt_over == 1
    assert val_over == Decimal("400")

    # Partial index (cell_index_complete=False) or stale version must NOT use GSI1
    assert store._get_indexed_columns(tid, ws, "stale_v0") == set()

    class _PartialIndexTable(_FakeDynamoTable):
        def get_item(self, Key: dict[str, Any]) -> dict[str, Any]:
            res = super().get_item(Key=Key)
            if Key.get("SK") == "ACTIVE_VERSION" and "Item" in res:
                res["Item"]["cell_index_complete"] = False
            return res

    partial_tbl = _PartialIndexTable(
        fake_tbl.items_by_gsi1, base_items=fake_tbl.base_items, active_ver=ver, indexed_cols=[0]
    )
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


def test_two_sheet_workbook_ingest_direct_through_query_service(tmp_path, monkeypatch: pytest.MonkeyPatch):
    """Two-sheet .xlsx ingested via DocumentsService.ingest_direct publishes workbook coverage and resolves both sheets via QueryService."""
    import asyncio
    import hashlib
    from unittest.mock import patch
    import openpyxl
    from fastapi import UploadFile
    from modules.documents.documents_service import DocumentsService
    from modules.query.query_service import QueryRequest, QueryService

    xlsx_path = tmp_path / "multi_report.xlsx"
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Revenue"
    ws1.append(["Region", "Amount"])
    ws1.append(["North", 150])
    ws1.append(["South", 250])
    ws2 = wb.create_sheet("Costs")
    ws2.append(["Region", "Expense"])
    ws2.append(["North", 40])
    ws2.append(["South", 60])
    wb.save(xlsx_path)
    wb_ver = hashlib.sha256(xlsx_path.read_bytes()).hexdigest()[:32]

    mem_store = MemoryTableStore()
    mem_brepo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_multi_xlsx_e2e"
    mem_brepo.create_workspace("Multi XLSX WS", "owner_test", workspace_id=ws)
    _patch_structured_stores(monkeypatch, mem_store, mem_brepo)

    class _MemDocRepo:
        def __init__(self):
            self.docs = {}
        def save(self, doc):
            self.docs[doc.id] = doc
        def add_document_to_workspace(self, ws_id, doc, raw_bytes=None):
            pass
        def update_document_status(self, doc_id, status, **kwargs):
            pass

    dsvc = DocumentsService(repo=_MemDocRepo())
    with open(xlsx_path, "rb") as fh, \
         patch("ingestion.embed_service.embed_chunks_dual", side_effect=lambda chunks, **kw: chunks):
        up = UploadFile(filename="multi_report.xlsx", file=fh)
        ingest_res = asyncio.run(dsvc.ingest_direct(file=up, workspace_id=ws))

    doc_id = ingest_res["document_id"]
    snaps = mem_brepo.list_document_snapshots(ws)
    assert len(snaps) == 1
    assert snaps[0].version == wb_ver
    assert snaps[0].persisted_rows == 4
    assert snaps[0].total_rows == 4
    assert snaps[0].incomplete_coverage_flag is False

    man = mem_store.get_ingestion_manifest(doc_id, ws)
    assert man is not None
    assert len(man["tables"]) == 2
    assert {t["table_id"] for t in man["tables"]} == {"multi_report__revenue", "multi_report__costs"}

    qsvc = QueryService()
    out_rev = qsvc.execute_query(QueryRequest(query="What is the total Amount in Revenue of multi_report.xlsx?", workspace_id=ws, cache=False))
    assert out_rev["executed_path"] == "structured_aggregate"
    assert out_rev.get("synthesis_calls", 0) == 0
    assert "400" in out_rev["answer"]
    assert out_rev["citations"][0]["document_version"] == wb_ver
    assert out_rev["citations"][0]["table_id"] == "multi_report__revenue"

    out_cost = qsvc.execute_query(QueryRequest(query="What is the total Expense in Costs of multi_report.xlsx?", workspace_id=ws, cache=False))
    assert out_cost["executed_path"] == "structured_aggregate"
    assert out_cost.get("synthesis_calls", 0) == 0
    assert "100" in out_cost["answer"]
    assert out_cost["citations"][0]["document_version"] == wb_ver
    assert out_cost["citations"][0]["table_id"] == "multi_report__costs"

    out_ambig = qsvc.execute_query(QueryRequest(query="What is the total Amount in multi_report.xlsx?", workspace_id=ws, cache=False))
    assert out_ambig["executed_path"] == "structured_aggregate_ambiguous"


def test_partial_gsi1_two_of_three_matches_through_normal_callers():
    """When GSI1 returns 2 valid matches while base table has 3, unique lookup is ambiguous and full-selection callers return all 3."""
    import json as _json
    from db.table_store.base import Predicate, PredicateOp
    from db.table_store.dynamodb_store import DynamoDBTableStore

    ws = "ws_gsi1_2of3"
    tid = "emp_tbl"
    doc_id = "doc_emp_2of3"
    ver = "v_pinned_3"

    def _make_row(row_idx: int, series: str, val: int) -> dict[str, Any]:
        cells = [
            {"cell_id": f"c0_{row_idx}", "row_index": row_idx, "col_index": 0, "coordinate": f"R{row_idx}C1", "raw_value": series, "normalized_value": series, "inferred_dtype": "string"},
            {"cell_id": f"c1_{row_idx}", "row_index": row_idx, "col_index": 1, "coordinate": f"R{row_idx}C2", "raw_value": str(val), "normalized_value": val, "inferred_dtype": "integer"},
        ]
        return {"row_id": f"row_{row_idx}", "row_index": row_idx, "cells_json": _json.dumps(cells), "is_header": False}

    r1 = _make_row(1, "BDCQ.THREE", 100)
    r2 = _make_row(2, "BDCQ.THREE", 200)
    r3 = _make_row(3, "BDCQ.THREE", 300)

    cols = [
        {"col_index": 0, "name": "Series_reference", "inferred_dtype": "string"},
        {"col_index": 1, "name": "Data_value", "inferred_dtype": "integer"},
    ]
    schema_json = _json.dumps({"columns": cols, "header_rows": [0], "header_topology": "single_row", "confidence": 1.0})

    class _TwoOfThreeTable:
        def get_item(self, Key: dict[str, Any]) -> dict[str, Any]:
            sk = Key.get("SK")
            if sk == "ACTIVE_VERSION":
                return {
                    "Item": {
                        "active_version": ver,
                        "coverage_complete": True,
                        "cell_index_complete": True,
                        "indexed_columns": [0],
                    }
                }
            if sk == "SCHEMA":
                return {"Item": {"document_id": doc_id, "schema_json": schema_json}}
            if sk == "MANIFEST":
                return {"Item": {"manifest_json": _json.dumps({"coverage_complete": True, "source_rows": 3, "persisted_rows": 3})}}
            return {}

        def query(self, **kwargs: Any) -> dict[str, Any]:
            if kwargs.get("IndexName") == "GSI1":
                return {"Items": [r1, r2]}  # partial GSI1: only 2 of 3
            return {"Items": [r1, r2, r3]}  # authoritative base table: all 3

    fake_tbl = _TwoOfThreeTable()
    store = DynamoDBTableStore(table_name="kre-table", client=object(), resource=object())
    store._resource = type("R", (), {"Table": lambda self, name: fake_tbl})()
    store.list_tables = lambda workspace_id: [tid]  # type: ignore[method-assign]

    b_repo = InMemoryWorkspaceBoundaryRepository()
    b_repo.create_workspace("2of3 WS", "owner_test", workspace_id=ws)
    _register_snapshot(b_repo, ws, doc_id, "emp_tbl.csv", ver)

    svc = StructuredQueryService(store=store, boundary_repo=b_repo)

    # 1. Unique lookup -> must raise AmbiguousBindingError
    with pytest.raises(AmbiguousBindingError):
        svc.execute("What is the Data_value for Series_reference = BDCQ.THREE in emp_tbl?", ws)

    # 2. query_rows (full selection) -> must return all 3 rows from base table
    rows = store.query_rows(tid, ws, predicates=[Predicate(0, PredicateOp.EQ, "BDCQ.THREE")], version=ver)
    assert len(rows) == 3
    assert [r.row_id for r in rows] == ["row_1", "row_2", "row_3"]

    # 3. COUNT -> must return 3 (not 2)
    res_count = svc.execute("How many rows have Series_reference = BDCQ.THREE in emp_tbl?", ws)
    assert res_count is not None
    assert res_count.result_value == Decimal("3")
    assert res_count.selection_count == 3

    # 4. SUM -> must return 600 (100 + 200 + 300, not 300)
    res_sum = svc.execute("What is the total Data_value for Series_reference = BDCQ.THREE in emp_tbl?", ws)
    assert res_sum is not None
    assert res_sum.result_value == Decimal("600")
    assert res_sum.selection_count == 3


def test_source_binding_unique_similar_missing_and_workbook_sheet(tmp_path, monkeypatch: pytest.MonkeyPatch):
    """Fresh fixtures through QueryService: unique source, similar sources, missing named source, and named workbook sheet."""
    import asyncio
    import hashlib
    from unittest.mock import patch
    import openpyxl
    from fastapi import UploadFile
    from modules.documents.documents_service import DocumentsService
    from modules.query.query_service import QueryRequest, QueryService

    mem_store = MemoryTableStore()
    mem_brepo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_source_binding_fresh"
    mem_brepo.create_workspace("Source Binding Fresh", "owner_test", workspace_id=ws)
    _patch_structured_stores(monkeypatch, mem_store, mem_brepo)

    class _MemDocRepo:
        def __init__(self):
            self.docs = {}
        def save(self, doc):
            self.docs[doc.id] = doc
        def add_document_to_workspace(self, ws_id, doc, raw_bytes=None):
            pass
        def update_document_status(self, doc_id, status, **kwargs):
            pass

    hr25_path = tmp_path / "HR_Records_2025.csv"
    hr25_path.write_text(
        "Department,Headcount,Status\n"
        "Engineering,45,active\n"
        "Operations,30,active\n",
        encoding="utf-8",
    )
    hr25_ver = hashlib.sha256(hr25_path.read_bytes()).hexdigest()[:32]

    xlsx_path = tmp_path / "regional_ops.xlsx"
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "East"
    ws1.append(["Plant", "Output"])
    ws1.append(["E1", 120])
    ws2 = wb.create_sheet("West")
    ws2.append(["Plant", "Output"])
    ws2.append(["W1", 310])
    ws2.append(["W2", 90])
    wb.save(xlsx_path)
    wb_ver = hashlib.sha256(xlsx_path.read_bytes()).hexdigest()[:32]

    dsvc = DocumentsService(repo=_MemDocRepo())
    with patch("ingestion.embed_service.embed_chunks_dual", side_effect=lambda chunks, **kw: chunks):
        with open(hr25_path, "rb") as fh:
            asyncio.run(dsvc.ingest_direct(file=UploadFile(filename="HR_Records_2025.csv", file=fh), workspace_id=ws))
        with open(xlsx_path, "rb") as fh:
            asyncio.run(dsvc.ingest_direct(file=UploadFile(filename="regional_ops.xlsx", file=fh), workspace_id=ws))

    qsvc = QueryService()

    # 1. Uniquely named source via initialism + plural + "total <col> count"
    out_sum = qsvc.execute_query(
        QueryRequest(
            query="Across all departments in the human resources records CSV, what is the total headcount count?",
            workspace_id=ws,
            cache=False,
        )
    )
    assert out_sum["executed_path"] == "structured_aggregate"
    assert out_sum.get("synthesis_calls", 0) == 0
    assert "75" in out_sum["answer"]
    assert out_sum["citations"][0]["document_filename"] == "HR_Records_2025.csv"
    assert out_sum["citations"][0]["document_version"] == hr25_ver
    assert out_sum["citations"][0]["table_id"] == "hr_records_2025"

    # 1b. Filtered COUNT on uniquely named source with 0 matching rows
    out_cnt = qsvc.execute_query(
        QueryRequest(
            query="How many records in the human resources records CSV have Department = NONEXISTENT?",
            workspace_id=ws,
            cache=False,
        )
    )
    assert out_cnt["executed_path"] == "structured_aggregate"
    assert out_cnt.get("synthesis_calls", 0) == 0
    assert "Count is 0" in out_cnt["answer"]

    # 2. Explicitly named workbook sheet
    out_sheet = qsvc.execute_query(
        QueryRequest(
            query="What is the total Output in West of regional_ops.xlsx?",
            workspace_id=ws,
            cache=False,
        )
    )
    assert out_sheet["executed_path"] == "structured_aggregate"
    assert out_sheet.get("synthesis_calls", 0) == 0
    assert "400" in out_sheet["answer"]
    assert out_sheet["citations"][0]["document_version"] == wb_ver
    assert out_sheet["citations"][0]["table_id"] == "regional_ops__west"

    # 3. Missing named source with unrelated tables present -> must NOT bind to unrelated tables
    out_missing = qsvc.execute_query(
        QueryRequest(
            query="How many records in the payroll summary CSV have Status = active?",
            workspace_id=ws,
            cache=False,
        )
    )
    assert out_missing["executed_path"] == "structured_aggregate_fallback"
    assert not any(c.get("table_id") == "hr_records_2025" for c in (out_missing.get("citations") or []))

    # 4. Two similar source names -> ambiguous reference stays explicit, exact filename still resolves
    hr24_path = tmp_path / "HR_Records_2024.csv"
    hr24_path.write_text("Department,Headcount,Status\nEngineering,40,active\n", encoding="utf-8")
    with (
        open(hr24_path, "rb") as fh,
        patch("ingestion.embed_service.embed_chunks_dual", side_effect=lambda chunks, **kw: chunks),
    ):
        asyncio.run(dsvc.ingest_direct(file=UploadFile(filename="HR_Records_2024.csv", file=fh), workspace_id=ws))

    out_sim_ambig = qsvc.execute_query(
        QueryRequest(
            query="Across all departments in the human resources records CSV, what is the total headcount count?",
            workspace_id=ws,
            cache=False,
        )
    )
    assert out_sim_ambig["executed_path"] != "structured_aggregate"
    assert not any(c.get("table_id") in ("hr_records_2024", "hr_records_2025") for c in (out_sim_ambig.get("citations") or []))
    with pytest.raises(AmbiguousBindingError, match="hr_records_2024.*hr_records_2025|hr_records_2025.*hr_records_2024"):
        StructuredQueryService(store=mem_store, boundary_repo=mem_brepo).execute(
            "Across all departments in the human resources records CSV, what is the total headcount count?",
            ws,
        )

    out_sim_exact = qsvc.execute_query(
        QueryRequest(
            query="What is the total Headcount in HR_Records_2025.csv?",
            workspace_id=ws,
            cache=False,
        )
    )
    assert out_sim_exact["executed_path"] == "structured_aggregate"
    assert out_sim_exact.get("synthesis_calls", 0) == 0
    assert "75" in out_sim_exact["answer"]
    assert out_sim_exact["citations"][0]["document_version"] == hr25_ver


def test_dynamodb_consistent_read_and_zero_count_evidence_preservation(monkeypatch: pytest.MonkeyPatch):
    """Verify ConsistentRead=True on sequential/sharded base queries and zero-count evidence preservation."""
    import json as _json
    from db.table_store.base import AggregateOp, Predicate, PredicateOp
    from db.table_store.dynamodb_store import DynamoDBTableStore
    from services.retrieval.run_structured_aggregate import execute as run_structured_exec

    recorded_base_kwargs: list[dict[str, Any]] = []

    class _RecordingTable:
        def get_item(self, Key: dict[str, Any]) -> dict[str, Any]:
            if Key.get("SK") == "ACTIVE_VERSION":
                return {"Item": {"active_version": "v1", "coverage_complete": True, "cell_index_complete": True, "indexed_columns": [0]}}
            return {}

        def query(self, **kwargs: Any) -> dict[str, Any]:
            if kwargs.get("IndexName") == "GSI1":
                return {"Items": []}
            recorded_base_kwargs.append(dict(kwargs))
            cells = [
                {"cell_id": "c0", "row_index": 1, "col_index": 0, "coordinate": "R1C1", "raw_value": "A", "normalized_value": "A", "inferred_dtype": "string"},
                {"cell_id": "c1", "row_index": 1, "col_index": 1, "coordinate": "R1C2", "raw_value": "50", "normalized_value": 50, "inferred_dtype": "integer"},
            ]
            return {"Items": [{"row_id": "r1", "row_index": 1, "cells_json": _json.dumps(cells), "is_header": False}]}

    rec_tbl = _RecordingTable()
    ddb = DynamoDBTableStore(table_name="kre-table", client=object(), resource=object())
    ddb._resource = type("R", (), {"Table": lambda self, name: rec_tbl})()

    for hint in (None, 1000):
        ddb.query_rows("t1", "ws_cr", predicates=[Predicate(0, PredicateOp.EQ, "A")], version="v1", total_rows_hint=hint)
        ddb.execute_single_pass_query("t1", "ws_cr", 1, AggregateOp.SUM, predicates=[Predicate(0, PredicateOp.EQ, "A")], version="v1", total_rows_hint=hint)

    assert len(recorded_base_kwargs) >= 4
    assert all(kw.get("ConsistentRead") is True for kw in recorded_base_kwargs)

    # Zero-count COUNT preserves empty selection in citations and retained_evidence_items; AVG on 0 rows stays refusal
    mem_store = MemoryTableStore()
    mem_brepo = InMemoryWorkspaceBoundaryRepository()
    ws = "ws_zero_cnt_ev"
    mem_brepo.create_workspace("Zero Count WS", "owner_test", workspace_id=ws)
    tbl = _build_test_table(
        "dept_roster",
        "doc_roster",
        ["Department", "Headcount"],
        [["Engineering", 10], ["Sales", 5]],
        dtypes={"Headcount": InferredDtype.INTEGER},
    )
    _register_test_table(mem_store, tbl, ws, "v_roster_1")
    _register_snapshot(mem_brepo, ws, "doc_roster", "dept_roster.csv", "v_roster_1")
    _patch_structured_stores(monkeypatch, mem_store, mem_brepo)

    out_cnt = run_structured_exec({"workspace_id": ws, "query": "How many records in dept_roster.csv have Department = LEGAL?"})
    assert out_cnt["executed_path"] == "structured_aggregate"
    assert out_cnt["terminal_state"] == "COMPLETE"
    assert out_cnt["is_refusal"] is False
    assert "Count is 0" in out_cnt["final_answer"]
    assert len(out_cnt["citations"]) == 1
    assert out_cnt["citations"][0]["selection_count"] == 0
    assert out_cnt["citations"][0]["total_rows_in_table"] == 2
    assert out_cnt["citations"][0]["document_version"] == "v_roster_1"
    assert len(out_cnt["retained_evidence_items"]) == 1

    out_avg = run_structured_exec({"workspace_id": ws, "query": "What is the average Headcount for Department = LEGAL in dept_roster.csv?"})
    assert out_avg["executed_path"] == "structured_aggregate"
    assert out_avg["terminal_state"] == "NO_SUPPORT"
    assert out_avg["is_refusal"] is True
    assert out_avg["citations"] == []
    assert out_avg["retained_evidence_items"] == []


def test_underspecified_clarification_paraphrases_and_specified_controls():
    """Blind paraphrases lacking qualifiers trigger CLARIFICATION_REQUIRED with 0 synthesis; specified controls pass."""
    from types import SimpleNamespace
    from services.langgraph_pipeline import run_llm

    snaps = {
        "d1": "alpha_report_2025.pdf",
        "d2": "beta_paper_2024.pdf",
        "d3": "gamma_survey.csv",
    }
    chunks = [
        SimpleNamespace(id="c1", document_id="d1", document_filename="alpha_report_2025.pdf", text="Total income was 100 in 2025; Apple Q2 2026 revenue was $90B."),
        SimpleNamespace(id="c2", document_id="d2", document_filename="beta_paper_2024.pdf", text="Attention accuracy reached 88.5% on ImageNet and 78.0% on CIFAR."),
    ]

    for q in (
        "Give the total income.",
        "What accuracy did the attention model get?",
        "How much was the quarter's revenue?",
    ):
        res = run_llm({
            "query": q,
            "compressed_text": "Total income 100. Attention accuracy 88.5%. Revenue $90B.",
            "top_chunks": chunks,
            "snapshot_sources": snaps,
            "synthesis_calls": 0,
        })
        assert res["executed_path"] == "clarification_required", (q, res)
        assert res["status"] == "clarification_needed", (q, res)
        assert res["terminal_state"] == "CLARIFICATION_REQUIRED", (q, res)
        assert res["usage"] == {"input_tokens": 0, "output_tokens": 0}
        assert "Clarification needed:" in res["final_answer"]

    # Fully specified controls must NOT trigger clarification
    from services.langgraph_pipeline import _detect_underspecified_clarification
    assert _detect_underspecified_clarification("What was Apple's June 2026 quarterly revenue?", chunks, snaps) is None
    assert _detect_underspecified_clarification("What is the total income in 2025 in gamma_survey.csv?", chunks, snaps) is None
    assert _detect_underspecified_clarification("In beta_paper_2024.pdf, what was the attention accuracy?", chunks, snaps) is None
