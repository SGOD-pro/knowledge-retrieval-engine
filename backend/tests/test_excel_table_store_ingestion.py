"""Regression test verifying Excel (.xlsx/.xls) structured ingestion into TableStore."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import openpyxl

from db.table_store.sqlite_store import SQLiteTableStore
from ingestion.parse_service import ingest_document


def test_xlsx_ingests_into_table_store_with_sheet_row_cell_lineage(tmp_path: Path):
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Revenue"
    ws1.append(["Year", "Region", "Amount"])
    ws1.append([2025, "North", 1200])
    ws1.append([2026, "South", 1850])

    xlsx_path = tmp_path / "quarterly_report.xlsx"
    wb.save(xlsx_path)

    store = SQLiteTableStore(db_path=str(tmp_path / "test_tables.db"))

    with (
        patch("db.table_store.get_shared_table_store", return_value=store),
        patch("ingestion.embed_service.embed_chunks_dual", side_effect=lambda chunks, provider="dev": chunks),
    ):
        doc = ingest_document(
            xlsx_path,
            document_id="doc_xlsx_1",
            filename="quarterly_report.xlsx",
            provider="dev",
            workspace_id="ws_test_xlsx",
        )

    assert doc.source_format == "xlsx"
    tables = store.list_tables("ws_test_xlsx")
    assert len(tables) >= 1, "Expected xlsx sheet to be registered in TableStore"
    tbl_id = tables[0]
    rows = store.query_rows(tbl_id, "ws_test_xlsx")
    assert len(rows) == 2
    assert rows[0].cells[1].raw_value == "North"
    assert rows[1].cells[2].raw_value == "1850"
