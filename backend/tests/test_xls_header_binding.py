"""Regression test for structured header binding with punctuation (e.g. State/UT vs State)."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from db.table_store.sqlite_store import SQLiteTableStore
from ingestion.csv_table_ingester import ingest_csv_to_table_store
from services.retrieval.run_structured_aggregate import execute as run_struct_exec


def test_state_ut_header_binds_cleanly_with_separate_state_column(tmp_path: Path):
    csv_p = tmp_path / "regional_metrics.csv"
    csv_p.write_text(
        "State,State/UT,District,Revenue\n"
        "MH,Maharashtra,Pune,100\n"
        "AN,Andaman & Nicobar,Nicobars,250\n"
        "AN,Andaman & Nicobar,Port Blair,150\n",
        encoding="utf-8",
    )

    store = SQLiteTableStore(db_path=str(tmp_path / "hdr_test.db"))
    ingest_csv_to_table_store(csv_p, "doc_hdr_1", "ws_hdr", store, table_name="regional_metrics")

    state = {
        "query": "What is the sum of Revenue in regional_metrics where State/UT is Andaman & Nicobar?",
        "workspace_id": "ws_hdr",
        "stage_timings": {},
    }
    with patch("services.retrieval.run_structured_aggregate.get_shared_table_store", return_value=store):
        res = run_struct_exec(state)

    assert res.get("executed_path") == "structured_aggregate"
    assert res.get("synthesis_calls", 0) == 0
    assert "400" in str(res.get("final_answer"))
    cits = res.get("citations") or []
    assert len(cits) == 1
    assert cits[0]["predicate_columns"] == ["State/UT"]
    assert [v.lower() for v in cits[0]["predicate_values"]] == ["andaman & nicobar"]
    assert cits[0]["selection_count"] == 2


def test_real_xls_state_ut_filtered_sum(tmp_path: Path):
    from ingestion.parse_service import ingest_document

    xls_path = Path(__file__).resolve().parents[2] / "data" / "non_pdf_formats" / "NFHS_5_India_Districts_Factsheet_Data.xls"
    store = SQLiteTableStore(db_path=str(tmp_path / "xls_hdr.db"))
    with (
        patch("db.table_store.get_shared_table_store", return_value=store),
        patch("ingestion.embed_service.embed_chunks_dual", side_effect=lambda chunks, provider="dev": chunks),
    ):
        ingest_document(
            xls_path,
            document_id="doc_xls_nfhs",
            filename="NFHS_5_India_Districts_Factsheet_Data.xls",
            provider="dev",
            workspace_id="ws_xls_hdr",
        )

    state = {
        "query": "What is the sum of Number of Households surveyed in NFHS_5_India_Districts_Factsheet_Data.xls where State/UT is Andaman & Nicobar Islands?",
        "workspace_id": "ws_xls_hdr",
        "stage_timings": {},
    }
    with patch("services.retrieval.run_structured_aggregate.get_shared_table_store", return_value=store):
        res = run_struct_exec(state)

    assert res.get("executed_path") == "structured_aggregate"
    assert res.get("synthesis_calls", 0) == 0
    cits = res.get("citations") or []
    assert len(cits) == 1
    assert cits[0]["predicate_columns"] == ["State/UT"]
    assert [v.lower() for v in cits[0]["predicate_values"]] == ["andaman & nicobar islands"]
    assert cits[0]["selection_count"] == 3
