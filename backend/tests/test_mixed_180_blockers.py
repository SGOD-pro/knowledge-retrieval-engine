import pytest
import os
from unittest.mock import MagicMock, patch
from schemas.models import Chunk
from schemas.contracts.boundary import DocumentSnapshot
from services.evaluation.mixed_180_evaluator import (
    resolve_180_locators,
    grade_180_record,
)


@pytest.fixture(autouse=True)
def memory_table_store_fixture(monkeypatch):
    monkeypatch.setenv("KRE_TABLE_STORE_BACKEND", "memory")
    monkeypatch.setenv("ENVIRONMENT", "test")
    from config import settings
    monkeypatch.setattr(settings, "TABLE_STORE_BACKEND", "memory")
    monkeypatch.setattr(settings, "ENVIRONMENT", "test")
    import db.table_store
    monkeypatch.setattr(db.table_store, "_SHARED_TABLE_STORE", None)


def _make_snapshot(doc_id: str, source: str, version: str, fmt: str = "csv") -> DocumentSnapshot:
    return DocumentSnapshot(
        workspace_id="ws_test",
        document_id=doc_id,
        source=source,
        version=version,
        format=fmt,
        incomplete_coverage_flag=False,
        created_at="2026-11-28T00:00:00Z",
    )


def test_structured_grounding_rejects_filename_only_citation():
    # A citation that only includes document filename lacks structured lineage
    bench_item = {
        "id": "KRE180-Q109",
        "question": "How many bill records have Year exactly 1976?",
        "preferred_answer": "28.",
        "expected_sources": [
            {
                "document": "rs_status_bill_passed_assent-1952-2016.csv",
                "locator": {"filter": {"Year": 1976}, "operation": "count"},
            }
        ],
        "expected_state": "COMPLETE",
    }
    snap = _make_snapshot("doc_bills_1", "rs_status_bill_passed_assent-1952-2016.csv", "v_active_bills_123")
    snaps = {snap.source: snap}
    resolved = resolve_180_locators(bench_item["expected_sources"], [], snaps)

    # Citation with filename only and no lineage
    response = {
        "answer": "28.",
        "executed_path": "structured_aggregate",
        "citations": [
            {
                "document_filename": "rs_status_bill_passed_assent-1952-2016.csv",
            }
        ],
    }
    result = grade_180_record(bench_item, response, resolved)
    assert not result["grounded_correct"]
    assert result["reason"] == "citation_locator_mismatch"


def test_structured_grounding_rejects_wrong_field_and_missing_field():
    bench_item = {
        "id": "KRE180-Q121",
        "question": "For employment series BDCQ.SEA1AA, what is the Data_value for period 2011.06?",
        "preferred_answer": "12345.",
        "expected_sources": [
            {
                "document": "machine-readable-business-employment-data-mar-2026-quarter.csv",
                "locator": {
                    "filter": {"Series_reference": "BDCQ.SEA1AA", "Period": "2011.06"},
                    "column": "Data_value",
                },
            }
        ],
        "expected_state": "COMPLETE",
    }
    snap = _make_snapshot("doc_emp_1", "machine-readable-business-employment-data-mar-2026-quarter.csv", "v_active_emp_123")
    snaps = {snap.source: snap}
    resolved = resolve_180_locators(bench_item["expected_sources"], [], snaps)

    # Case A: Citation specifies wrong column
    resp_wrong_col = {
        "answer": "12345.",
        "executed_path": "structured_aggregate",
        "citations": [
            {
                "evidence_type": "structured_aggregate",
                "document_filename": snap.source,
                "document_version": snap.version,
                "table_id": "machine-readable-business-employment-data-mar-2026-quarter",
                "target_column": "Suppressed",
                "operator": "lookup",
                "predicate_columns": ["Series_reference", "Period"],
                "predicate_values": ["BDCQ.SEA1AA", "2011.06"],
                "row_ids": ["row_10"],
            }
        ],
    }
    res_a = grade_180_record(bench_item, resp_wrong_col, resolved)
    assert not res_a["grounded_correct"]
    assert res_a["reason"] == "citation_locator_mismatch"

    # Case B: Citation missing field metadata when column was expected
    resp_missing_col = {
        "answer": "12345.",
        "executed_path": "structured_aggregate",
        "citations": [
            {
                "evidence_type": "structured_aggregate",
                "document_filename": snap.source,
                "document_version": snap.version,
                "table_id": "machine-readable-business-employment-data-mar-2026-quarter",
                "operator": "lookup",
                "predicate_columns": ["Series_reference", "Period"],
                "predicate_values": ["BDCQ.SEA1AA", "2011.06"],
                "row_ids": ["row_10"],
            }
        ],
    }
    res_b = grade_180_record(bench_item, resp_missing_col, resolved)
    assert not res_b["grounded_correct"]
    assert res_b["reason"] == "citation_locator_mismatch"


def test_structured_grounding_rejects_wrong_row_and_stale_version():
    bench_item = {
        "id": "KRE180-Q109",
        "question": "How many bill records have Year exactly 1976?",
        "preferred_answer": "28.",
        "expected_sources": [
            {
                "document": "rs_status_bill_passed_assent-1952-2016.csv",
                "locator": {"filter": {"Year": 1976}, "operation": "count"},
            }
        ],
        "expected_state": "COMPLETE",
    }
    snap = _make_snapshot("doc_bills_1", "rs_status_bill_passed_assent-1952-2016.csv", "v_active_bills_123")
    snaps = {snap.source: snap}
    resolved = resolve_180_locators(bench_item["expected_sources"], [], snaps)

    # Case A: Wrong row filter value (Year 1953 instead of 1976)
    resp_wrong_row = {
        "answer": "28.",
        "executed_path": "structured_aggregate",
        "citations": [
            {
                "evidence_type": "structured_aggregate",
                "document_filename": snap.source,
                "document_version": snap.version,
                "table_id": "rs_status_bill_passed_assent-1952-2016",
                "operator": "count",
                "predicate_columns": ["Year"],
                "predicate_values": ["1953"],
                "selection_count": 28,
            }
        ],
    }
    res_wrong = grade_180_record(bench_item, resp_wrong_row, resolved)
    assert not res_wrong["grounded_correct"]

    # Case B: Stale document version
    resp_stale = {
        "answer": "28.",
        "executed_path": "structured_aggregate",
        "citations": [
            {
                "evidence_type": "structured_aggregate",
                "document_filename": snap.source,
                "document_version": "v_old_stale_999",
                "table_id": "rs_status_bill_passed_assent-1952-2016",
                "operator": "count",
                "predicate_columns": ["Year"],
                "predicate_values": ["1976"],
                "selection_count": 28,
            }
        ],
    }
    res_stale = grade_180_record(bench_item, resp_stale, resolved)
    assert not res_stale["grounded_correct"]


def test_structured_grounding_positive_control_valid_lineage():
    # Valid aggregate with matching filter, operator, version, and column passes
    bench_item = {
        "id": "KRE180-Q109",
        "question": "How many bill records have Year exactly 1976?",
        "preferred_answer": "28.",
        "expected_sources": [
            {
                "document": "rs_status_bill_passed_assent-1952-2016.csv",
                "locator": {"filter": {"Year": 1976}, "operation": "count"},
            }
        ],
        "expected_state": "COMPLETE",
    }
    snap = _make_snapshot("doc_bills_1", "rs_status_bill_passed_assent-1952-2016.csv", "v_active_bills_123")
    snaps = {snap.source: snap}
    resolved = resolve_180_locators(bench_item["expected_sources"], [], snaps)

    valid_resp = {
        "answer": "28.",
        "executed_path": "structured_aggregate",
        "citations": [
            {
                "evidence_type": "structured_aggregate",
                "document_filename": snap.source,
                "document_version": snap.version,
                "table_id": "rs_status_bill_passed_assent-1952-2016",
                "operator": "count",
                "predicate_columns": ["Year"],
                "predicate_values": ["1976"],
                "selection_count": 28,
                "location_reference": "28 row(s) from rs_status_bill_passed_assent-1952-2016",
            }
        ],
    }
    res = grade_180_record(bench_item, valid_resp, resolved)
    assert res["grounded_correct"]
    assert res["answer_correct"]


def test_structured_grounding_positive_control_renamed_dataset_changed_values():
    # Renamed dataset and changed source values with authoritative lineage passes
    bench_item = {
        "id": "KRE180-CUSTOM-01",
        "question": "What is the headcount for Sales in 2024?",
        "preferred_answer": "85.",
        "expected_sources": [
            {
                "document": "dept_roster_renamed.csv",
                "locator": {
                    "filter": {"Department": "Sales", "Year": 2024},
                    "column": "Headcount",
                    "operation": "lookup",
                },
            }
        ],
        "expected_state": "COMPLETE",
    }
    snap = _make_snapshot("doc_custom_456", "dept_roster_renamed.csv", "v_custom_hash_987")
    snaps = {snap.source: snap}
    resolved = resolve_180_locators(bench_item["expected_sources"], [], snaps)

    resp = {
        "answer": "85.",
        "executed_path": "structured_aggregate",
        "citations": [
            {
                "evidence_type": "structured_aggregate",
                "document_filename": "dept_roster_renamed.csv",
                "document_version": "v_custom_hash_987",
                "table_id": "dept_roster_renamed",
                "operator": "lookup",
                "target_column": "Headcount",
                "predicate_columns": ["Department", "Year"],
                "predicate_values": ["Sales", "2024"],
                "row_ids": ["row_3"],
                "location_reference": "1 row(s) from dept_roster_renamed",
            }
        ],
    }
    res = grade_180_record(bench_item, resp, resolved)
    assert res["grounded_correct"]
    assert res["answer_correct"]


def test_retrieval_metrics_with_candidate_dict_and_known_values():
    from scripts.run_mixed_180_benchmark import run_mixed_180
    from unittest.mock import patch

    # Mock candidate dictionary containing ranked chunk IDs
    fake_engine_reqs = [
        {"id": "Q1", "question": "What is A?"},
        {"id": "Q2", "question": "What is B?"},
    ]
    fake_bench = {
        "Q1": {
            "id": "Q1",
            "question": "What is A?",
            "preferred_answer": "10.",
            "expected_sources": [{"document": "docA.pdf", "locator": {"page": 1}}],
            "expected_state": "COMPLETE",
        },
        "Q2": {
            "id": "Q2",
            "question": "What is B?",
            "preferred_answer": "20.",
            "expected_sources": [{"document": "docB.pdf", "locator": {"page": 2}}],
            "expected_state": "COMPLETE",
        },
    }

    # Caller returns candidate dictionary
    responses = {
        "Q1": {
            "answer": "10.",
            "executed_path": "full",
            "synthesis_calls": 1,
            "token_usage": {"input_tokens": 100, "output_tokens": 20},
            "citations": [{"chunk_id": "chunk_a1", "document_filename": "docA.pdf"}],
            "retrieval_candidates": {
                "ranked_chunk_ids": ["chunk_a1", "chunk_x", "chunk_y"],
            },
        },
        "Q2": {
            "answer": "20.",
            "executed_path": "full",
            "synthesis_calls": 1,
            "token_usage": {"input_tokens": 120, "output_tokens": 25},
            "citations": [{"chunk_id": "chunk_b2", "document_filename": "docB.pdf"}],
            "retrieval_candidates": {
                # Q2 gets an observed empty ranking
                "ranked_chunk_ids": [],
            },
        },
    }

    chunks = [
        Chunk(id="chunk_a1", document_id="doc1", source_format="pdf", text="a1", element_type="text", page_number=1, workspace_id="ws_test"),
        Chunk(id="chunk_b2", document_id="doc2", source_format="pdf", text="b2", element_type="text", page_number=2, workspace_id="ws_test"),
    ]
    snaps = [
        _make_snapshot("doc1", "docA.pdf", "v1", "pdf"),
        _make_snapshot("doc2", "docB.pdf", "v2", "pdf"),
    ]

    with patch("scripts.run_mixed_180_benchmark.load_engine_requests", return_value=fake_engine_reqs), \
         patch("scripts.run_mixed_180_benchmark.validate_180_dataset", return_value={"total_questions": 2, "defects": []}), \
         patch("scripts.run_mixed_180_benchmark.QueryRepository") as mock_qrepo, \
         patch("scripts.run_mixed_180_benchmark.get_workspace_boundary_repo") as mock_brepo, \
         patch("scripts.run_mixed_180_benchmark._git_working_tree_status", return_value={"head_sha": "abc", "is_dirty": False, "uncommitted_files_count": 0, "uncommitted_files": [], "fingerprint": "fp"}), \
         patch("pathlib.Path.read_text", return_value='{"questions": []}'):

        mock_qrepo.return_value.get_all_chunks.return_value = chunks
        mock_brepo.return_value.list_document_snapshots.return_value = snaps

        def fake_caller(payload):
            q_text = payload["query"]
            qid = "Q1" if "A" in q_text else "Q2"
            return responses[qid]

        with patch("scripts.run_mixed_180_benchmark.json.loads", return_value={"questions": list(fake_bench.values())}):
            summary = run_mixed_180(
                workspace_id="ws_test",
                query_caller=fake_caller,
            )

    # Verify retrieval metrics computed without NameError
    metrics = summary["metrics"]
    assert summary["measured_questions_count"] == 2
    # Q1 target is top 1 (recall 1.0, precision 1/3, mrr 1.0, ndcg 1.0)
    # Q2 observed empty ranking (recall 0.0, precision 0.0, mrr 0.0, ndcg 0.0)
    # Average recall at 5: (1.0 + 0.0) / 2 = 0.5
    assert metrics["grounded_recall_at_5"] == 0.5
    # Precision at 3: ((1/3) + 0.0) / 2 = 0.1667
    assert metrics["precision_at_3"] == 0.1667
    # MRR at 5: (1.0 + 0.0) / 2 = 0.5
    assert metrics["mrr_at_5"] == 0.5

    # Verify generation calls and token usage read from API response
    assert summary["total_synthesis_calls"] == 2
    assert summary["total_input_tokens"] == 220
    assert summary["total_output_tokens"] == 45
    assert metrics["llm_activation_rate"] == 1.0


def test_retrieval_metrics_distinguishes_missing_telemetry_from_observed_empty():
    from scripts.run_mixed_180_benchmark import run_mixed_180
    from unittest.mock import patch

    fake_engine_reqs = [{"id": "Q1", "question": "What is A?"}]
    fake_bench = {
        "Q1": {
            "id": "Q1",
            "question": "What is A?",
            "preferred_answer": "10.",
            "expected_sources": [{"document": "docA.pdf", "locator": {"page": 1}}],
            "expected_state": "COMPLETE",
        }
    }

    # API returns None or empty dict for retrieval candidates (missing telemetry)
    resp_no_telemetry = {
        "answer": "10.",
        "executed_path": "structured_aggregate",
        "synthesis_calls": 0,
        "token_usage": {"input_tokens": 0, "output_tokens": 0},
        "citations": [{"chunk_id": "chunk_a1", "document_filename": "docA.pdf"}],
        "retrieval_candidates": None,
    }

    chunks = [
        Chunk(id="chunk_a1", document_id="doc1", source_format="pdf", text="a1", element_type="text", page_number=1, workspace_id="ws_test"),
    ]
    snaps = [
        _make_snapshot("doc1", "docA.pdf", "v1", "pdf"),
    ]

    with patch("scripts.run_mixed_180_benchmark.load_engine_requests", return_value=fake_engine_reqs), \
         patch("scripts.run_mixed_180_benchmark.validate_180_dataset", return_value={"total_questions": 1, "defects": []}), \
         patch("scripts.run_mixed_180_benchmark.QueryRepository") as mock_qrepo, \
         patch("scripts.run_mixed_180_benchmark.get_workspace_boundary_repo") as mock_brepo, \
         patch("scripts.run_mixed_180_benchmark._git_working_tree_status", return_value={"head_sha": "abc", "is_dirty": False, "uncommitted_files_count": 0, "uncommitted_files": [], "fingerprint": "fp"}), \
         patch("pathlib.Path.read_text", return_value='{"questions": []}'):

        mock_qrepo.return_value.get_all_chunks.return_value = chunks
        mock_brepo.return_value.list_document_snapshots.return_value = snaps

        with patch("scripts.run_mixed_180_benchmark.json.loads", return_value={"questions": list(fake_bench.values())}):
            summary = run_mixed_180(
                workspace_id="ws_test",
                query_caller=lambda payload: resp_no_telemetry,
            )

    metrics = summary["metrics"]
    assert summary["measured_questions_count"] == 0
    assert metrics["grounded_recall_at_5"] == "unmeasured"
    assert metrics["precision_at_3"] == "unmeasured"


def test_coverage_readback_uses_supported_read_and_surfaces_repository_failure():
    from scripts.verify_mixed_180_coverage import verify_coverage
    from unittest.mock import patch, MagicMock

    # Test repository read error surfaces defect and fails coverage verification
    mock_store = MagicMock()
    mock_store.execute_single_pass_query.return_value = (None, 0, None, None, None)
    with patch("modules.documents.documents_repository.DocumentsRepository.get_all_chunks", side_effect=RuntimeError("Connection refused to chunk store")), \
         patch("scripts.verify_mixed_180_coverage.get_shared_table_store", return_value=mock_store):
        report = verify_coverage(
            workspace_id="ws_test",
            table_store=mock_store,
            skip_vector_check=True,
        )
        assert not report["verified"]
        assert report["status"] == "FAILED"
        assert any("Repository chunk read failure" in d or "Connection refused" in d for d in report["defects"])


def test_coverage_readback_fails_on_wrong_version_evidence():
    from scripts.verify_mixed_180_coverage import verify_coverage
    from unittest.mock import patch, MagicMock

    mock_snap = _make_snapshot("doc_pdf_1", "CR640_20026D3C6848957549C28BC67D580FE05683.pdf", "v_active_good_hash", "pdf")
    wrong_chunk = Chunk(
        id="chunk_wrong_ver",
        document_id="doc_pdf_1",
        source_format="pdf",
        text="text",
        element_type="text",
        page_number=3,
        workspace_id="ws_test",
        document_version="v_wrong_stale_hash",
    )

    mock_store = MagicMock()
    mock_store.execute_single_pass_query.return_value = (None, 0, None, None, None)
    with patch("modules.documents.documents_repository.DocumentsRepository.get_all_chunks", return_value=[wrong_chunk]), \
         patch("scripts.verify_mixed_180_coverage.get_shared_table_store", return_value=mock_store), \
         patch("scripts.verify_mixed_180_coverage.get_workspace_boundary_repo") as mock_brepo:
        mock_brepo.return_value.list_document_snapshots.return_value = [mock_snap]
        report = verify_coverage(
            workspace_id="ws_test",
            table_store=mock_store,
            skip_vector_check=True,
        )
        assert not report["verified"]
        assert report["status"] == "FAILED"
        assert any("version" in d.lower() or "unresolved" in d.lower() for d in report["defects"])


def test_run_mixed_180_question_id_filter():
    from scripts.run_mixed_180_benchmark import run_mixed_180
    from unittest.mock import patch

    fake_engine_reqs = [
        {"id": "KRE180-Q053", "question": "Question 53"},
        {"id": "KRE180-Q109", "question": "Question 109"},
        {"id": "KRE180-Q133", "question": "Question 133"},
        {"id": "KRE180-Q163", "question": "Question 163"},
    ]
    fake_bench = {
        r["id"]: {
            "id": r["id"],
            "question": r["question"],
            "preferred_answer": "ans",
            "expected_sources": [],
            "expected_state": "NO_SUPPORT" if "163" in r["id"] else "COMPLETE",
        }
        for r in fake_engine_reqs
    }

    seen_qids = []
    def fake_caller(payload):
        q_text = payload["query"]
        for r in fake_engine_reqs:
            if r["question"] == q_text:
                seen_qids.append(r["id"])
                break
        return {
            "answer": "ans",
            "executed_path": "full",
            "synthesis_calls": 0,
            "token_usage": {"input_tokens": 0, "output_tokens": 0},
            "citations": [],
            "retrieval_candidates": None,
        }

    with patch("scripts.run_mixed_180_benchmark.load_engine_requests", return_value=fake_engine_reqs), \
         patch("scripts.run_mixed_180_benchmark.validate_180_dataset", return_value={"total_questions": 4, "defects": []}), \
         patch("scripts.run_mixed_180_benchmark.QueryRepository") as mock_qrepo, \
         patch("scripts.run_mixed_180_benchmark.get_workspace_boundary_repo") as mock_brepo, \
         patch("scripts.run_mixed_180_benchmark._git_working_tree_status", return_value={"head_sha": "abc", "is_dirty": False, "uncommitted_files_count": 0, "uncommitted_files": [], "fingerprint": "fp"}), \
         patch("pathlib.Path.read_text", return_value='{"questions": []}'):

        mock_qrepo.return_value.get_all_chunks.return_value = []
        mock_brepo.return_value.list_document_snapshots.return_value = []

        with patch("scripts.run_mixed_180_benchmark.json.loads", return_value={"questions": list(fake_bench.values())}):
            summary = run_mixed_180(
                workspace_id="ws_test",
                question_ids=["Q109", "KRE180-Q053", "Q163"],
                query_caller=fake_caller,
            )

    assert summary["total"] == 3
    assert seen_qids == ["KRE180-Q109", "KRE180-Q053", "KRE180-Q163"]
