from __future__ import annotations

import pytest
from services.evaluation.mixed_180_evaluator import (
    SCORER_VERSION,
    grade_180_record,
    resolve_180_locators,
)
from schemas.models import Chunk


def test_scorer_version():
    assert SCORER_VERSION == "2.3.0"


def test_q066_date_equivalence_and_negative_controls():
    bench_item = {
        "id": "KRE180-Q066",
        "question": "When was NFRA constituted?",
        "preferred_answer": "1 October 2018.",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": {"c_nfra_33"},
        "resolved_documents": {"2022050694-NFRA-Annual-Report.pdf"},
        "per_doc_chunk_ids": {"2022050694-NFRA-Annual-Report.pdf": {"c_nfra_33"}},
    }
    # Passing equivalent date
    resp_pass = {
        "answer": "NFRA was constituted on 1.10.2018.",
        "citations": [{"chunk_id": "c_nfra_33", "document_filename": "2022050694-NFRA-Annual-Report.pdf"}],
        "reranked_chunk_ids": ["c_nfra_33"],
    }
    g_pass = grade_180_record(bench_item, resp_pass, resolved)
    assert g_pass["answer_correct"] is True
    assert g_pass["grounded_correct"] is True
    assert g_pass["reason"] == "grounded_and_verified"

    # Negative control 1: wrong month (November instead of October)
    resp_bad_month = {
        "answer": "NFRA was constituted on 1.11.2018.",
        "citations": [{"chunk_id": "c_nfra_33", "document_filename": "2022050694-NFRA-Annual-Report.pdf"}],
    }
    g_bad_month = grade_180_record(bench_item, resp_bad_month, resolved)
    assert g_bad_month["answer_correct"] is False
    assert g_bad_month["grounded_correct"] is False

    # Negative control 2: wrong year (2019 instead of 2018)
    resp_bad_year = {
        "answer": "NFRA was constituted on 1.10.2019.",
        "citations": [{"chunk_id": "c_nfra_33", "document_filename": "2022050694-NFRA-Annual-Report.pdf"}],
    }
    g_bad_year = grade_180_record(bench_item, resp_bad_year, resolved)
    assert g_bad_year["answer_correct"] is False

    # Negative control 3: wrong day (2 instead of 1)
    resp_bad_day = {
        "answer": "NFRA was constituted on 2.10.2018.",
        "citations": [{"chunk_id": "c_nfra_33", "document_filename": "2022050694-NFRA-Annual-Report.pdf"}],
    }
    g_bad_day = grade_180_record(bench_item, resp_bad_day, resolved)
    assert g_bad_day["answer_correct"] is False


def test_q043_currency_notation_and_negative_controls():
    bench_item = {
        "id": "KRE180-Q043",
        "question": "What were quarterly services net sales for June 2026?",
        "preferred_answer": "30,739 million USD.",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": {"c_sec_4"},
        "resolved_documents": {"SEC-Form-10Q.pdf"},
        "per_doc_chunk_ids": {"SEC-Form-10Q.pdf": {"c_sec_4"}},
    }
    # Passing with $ notation and echoed query year 2026
    resp_pass = {
        "answer": "Quarterly services net sales for June 2026 were $30,739 million.",
        "citations": [{"chunk_id": "c_sec_4", "document_filename": "SEC-Form-10Q.pdf"}],
        "reranked_chunk_ids": ["c_sec_4"],
    }
    g_pass = grade_180_record(bench_item, resp_pass, resolved)
    assert g_pass["answer_correct"] is True
    assert g_pass["grounded_correct"] is True

    # Negative control 1: wrong currency (Euro instead of USD)
    resp_bad_currency = {
        "answer": "Quarterly services net sales for June 2026 were €30,739 million.",
        "citations": [{"chunk_id": "c_sec_4", "document_filename": "SEC-Form-10Q.pdf"}],
    }
    g_bad_curr = grade_180_record(bench_item, resp_bad_currency, resolved)
    assert g_bad_curr["answer_correct"] is False

    # Negative control 2: wrong currency (Rupees instead of USD)
    resp_bad_inr = {
        "answer": "Quarterly services net sales for June 2026 were ₹30,739 million.",
        "citations": [{"chunk_id": "c_sec_4", "document_filename": "SEC-Form-10Q.pdf"}],
    }
    assert grade_180_record(bench_item, resp_bad_inr, resolved)["answer_correct"] is False

    # Negative control 3: wrong number
    resp_bad_num = {
        "answer": "Quarterly services net sales for June 2026 were $35,000 million.",
        "citations": [{"chunk_id": "c_sec_4", "document_filename": "SEC-Form-10Q.pdf"}],
    }
    assert grade_180_record(bench_item, resp_bad_num, resolved)["answer_correct"] is False


def test_q101_verified_calculation_operands():
    bench_item = {
        "id": "KRE180-Q101",
        "question": "What percentage of sanctioned medical officer posts in UNANI are vacant? Round to 2 decimals.",
        "preferred_answer": "43.81",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": set(),
        "resolved_documents": {"MO_Post_2024_25.csv"},
        "structured_targets": [{"document": "MO_Post_2024_25.csv", "version": "v1", "locator": {}}],
        "structured_documents": {"MO_Post_2024_25.csv"},
    }
    # Passing with verified operands 46 / 105 = 43.81%
    resp_pass = {
        "answer": "The percentage of VACANT to SANCTION is 43.81% (46 / 105).",
        "citations": [{"document_filename": "MO_Post_2024_25.csv", "document_version": "v1", "operator": "ratio", "operands": [46, 105], "row_ids": ["row1"]}],
        "executed_path": "structured_aggregate",
    }
    g_pass = grade_180_record(bench_item, resp_pass, resolved)
    assert g_pass["answer_correct"] is True
    assert g_pass["grounded_correct"] is True

    # Negative control: unverified / wrong calculation operands (50 / 105 != 43.81%)
    resp_bad_operands = {
        "answer": "The percentage of VACANT to SANCTION is 43.81% (50 / 105).",
        "citations": [{"document_filename": "MO_Post_2024_25.csv", "document_version": "v1", "operator": "ratio"}],
        "executed_path": "structured_aggregate",
    }
    assert grade_180_record(bench_item, resp_bad_operands, resolved)["answer_correct"] is False

    # Negative control: unrelated unsupported number in text
    resp_unsupported = {
        "answer": "The percentage of VACANT to SANCTION is 43.81% with 999 unposted.",
        "citations": [{"document_filename": "MO_Post_2024_25.csv", "document_version": "v1", "operator": "ratio", "operands": ["46", "105"]}],
        "executed_path": "structured_aggregate",
    }
    assert grade_180_record(bench_item, resp_unsupported, resolved)["answer_correct"] is False

    # Negative control: invented operands that yield the correct ratio but are absent from cited evidence
    resp_invented_operands = {
        "answer": "The percentage of VACANT to SANCTION is 43.81% (460 / 1050).",
        "citations": [
            {
                "document_filename": "MO_Post_2024_25.csv",
                "document_version": "v1",
                "operator": "ratio",
                "operands": ["46", "105"],
                "text": "The count of vacant was 46 out of 105 total sanctioned.",
            }
        ],
        "executed_path": "structured_aggregate",
    }
    g_invented = grade_180_record(bench_item, resp_invented_operands, resolved)
    assert g_invented["answer_correct"] is False
    assert g_invented["grounded_correct"] is False


def test_grader_negative_wrong_fields():
    """Negative control: citation matches wrong schema field, must be rejected."""
    bench_item = {
        "id": "KRE180-Q115",
        "question": "What is the total income in 2025 for all industries?",
        "preferred_answer": "976077",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": set(),
        "resolved_documents": {"survay.csv"},
        "structured_targets": [
            {
                "document": "survay.csv",
                "version": "v1",
                "locator": {
                    "filter": {"Variable_code": "H01"},
                    "column": "Value",
                },
            }
        ],
        "structured_documents": {"survay.csv"},
    }
    # Citation supplies wrong column/field in predicate (Variable_category instead of Variable_code)
    resp_wrong_field = {
        "answer": "The sum for Value is 976077.",
        "citations": [
            {
                "document_filename": "survay.csv",
                "document_version": "v1",
                "operator": "sum",
                "column": "Value",
                "predicate_columns": ["Variable_category"],
                "predicate_values": ["Financial performance"],
                "table_id": "survay",
            }
        ],
        "executed_path": "structured_aggregate",
    }
    grade = grade_180_record(bench_item, resp_wrong_field, resolved)
    assert grade["grounded_correct"] is False
    assert grade["reason"] == "citation_locator_mismatch"


def test_grader_negative_wrong_currencies():
    """Negative control: answer states wrong currencies (e.g. British Pounds or Yen), must be rejected."""
    bench_item = {
        "id": "KRE180-Q043",
        "question": "What were quarterly services net sales for June 2026?",
        "preferred_answer": "30,739 million USD.",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": {"c_sec_4"},
        "resolved_documents": {"SEC-Form-10Q.pdf"},
        "per_doc_chunk_ids": {"SEC-Form-10Q.pdf": {"c_sec_4"}},
    }
    # Negative control: British Pounds
    resp_pounds = {
        "answer": "Quarterly services net sales for June 2026 were £30,739 million.",
        "citations": [{"chunk_id": "c_sec_4", "document_filename": "SEC-Form-10Q.pdf"}],
    }
    assert grade_180_record(bench_item, resp_pounds, resolved)["answer_correct"] is False

    # Negative control: Japanese Yen
    resp_yen = {
        "answer": "Quarterly services net sales for June 2026 were ¥30,739 million.",
        "citations": [{"chunk_id": "c_sec_4", "document_filename": "SEC-Form-10Q.pdf"}],
    }
    assert grade_180_record(bench_item, resp_yen, resolved)["answer_correct"] is False


def test_grader_negative_missing_structured_lineage():
    """Negative control: filename-only citation without structured lineage must be rejected."""
    bench_item = {
        "id": "KRE180-Q109",
        "question": "How many bills received assent in 1976?",
        "preferred_answer": "24",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": set(),
        "resolved_documents": {"rs_status_bill_passed_assent-1952-2016.csv"},
        "structured_targets": [
            {
                "document": "rs_status_bill_passed_assent-1952-2016.csv",
                "version": "v1",
                "locator": {"column": "Bill No.", "filter": {"Year": 1976}},
            }
        ],
        "structured_documents": {"rs_status_bill_passed_assent-1952-2016.csv"},
    }
    # Filename-only citation without operator, column, predicate_values, or row_ids
    resp_bare_filename = {
        "answer": "The count for Bill No. is 24.",
        "citations": [{"document_filename": "rs_status_bill_passed_assent-1952-2016.csv", "document_version": "v1"}],
        "executed_path": "structured_aggregate",
    }
    grade = grade_180_record(bench_item, resp_bare_filename, resolved)
    assert grade["grounded_correct"] is False
    assert grade["reason"] == "citation_locator_mismatch"


def test_docx_provenance_matching():
    # Chunks without authoritative page_number must fail resolution
    chunk_no_page = Chunk(
        id="doc_wf:p:0",
        document_id="doc_wf",
        source_format="docx",
        text="Project Proposal Template",
        element_type="paragraph",
        page_number=None,
        location_reference="Paragraph: 1",
    )
    # Target asks for document_section_page: 1
    bench_item = {
        "id": "KRE180-Q153",
        "expected_state": "COMPLETE",
        "expected_sources": [{"document": "Workflow Documentation.docx", "locator": {"document_section_page": 1}}],
    }
    snapshot = type("Snap", (), {"version": "v1", "document_id": "doc_wf"})()
    resolved = resolve_180_locators(
        bench_item["expected_sources"],
        [chunk_no_page],
        {"Workflow Documentation.docx": snapshot},
    )
    assert resolved["unscorable_reasons"] == ["unresolved_docx_provenance:Workflow Documentation.docx:section_page=1"]

    # When authoritative page_number is present, it resolves
    chunk_with_page = Chunk(
        id="doc_wf:p:0",
        document_id="doc_wf",
        source_format="docx",
        text="Project Proposal Template",
        element_type="paragraph",
        page_number=1,
        location_reference="Paragraph: 1",
    )
    resolved_ok = resolve_180_locators(
        bench_item["expected_sources"],
        [chunk_with_page],
        {"Workflow Documentation.docx": snapshot},
    )
    assert not resolved_ok["unscorable_reasons"]
    assert "doc_wf:p:0" in resolved_ok["resolved_chunk_ids"]


def test_stage_evidence_loss_tracking():
    bench_item = {
        "id": "KRE180-Q050",
        "preferred_answer": "June 2002.",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": {"chunk_target"},
        "resolved_documents": {"doc.pdf"},
        "per_doc_chunk_ids": {"doc.pdf": {"chunk_target"}},
    }
    # 1. Lost at candidate retrieval
    r_ret = grade_180_record(bench_item, {"answer": "June 2002.", "pre_rerank_chunk_ids": ["other"]}, resolved)
    assert r_ret["evidence_lost_stage"] == "candidate_retrieval"
    assert r_ret["hit_at_5"] is False

    # 2. Lost at reranking (present in pre-rerank, not in reranked)
    r_rerank = grade_180_record(
        bench_item,
        {"answer": "June 2002.", "pre_rerank_chunk_ids": ["chunk_target"], "reranked_chunk_ids": ["other"]},
        resolved,
    )
    assert r_rerank["evidence_lost_stage"] == "reranking"
    assert r_rerank["hit_at_5"] is False

    # 3. Lost at citation (present in top 5 reranked, but not cited)
    r_cit = grade_180_record(
        bench_item,
        {"answer": "June 2002.", "pre_rerank_chunk_ids": ["chunk_target"], "reranked_chunk_ids": ["chunk_target"], "citations": []},
        resolved,
    )
    assert r_cit["evidence_lost_stage"] == "citation"
    assert r_cit["hit_at_5"] is True
    assert r_cit["recall_at_5"] == 1.0

    # 4. Success (no evidence lost)
    r_ok = grade_180_record(
        bench_item,
        {
            "answer": "June 2002.",
            "pre_rerank_chunk_ids": ["chunk_target"],
            "reranked_chunk_ids": ["chunk_target"],
            "citations": [{"chunk_id": "chunk_target", "document_filename": "doc.pdf"}],
        },
        resolved,
    )
    assert r_ok["evidence_lost_stage"] is None
    assert r_ok["grounded_correct"] is True


def test_q119_signed_change_and_negative_controls():
    bench_item = {
        "id": "KRE180-Q119",
        "question": "What is the signed change in total income for All industries from 2024 to 2025, in millions of dollars?",
        "preferred_answer": "-4191",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": set(),
        "resolved_documents": {"survay.csv"},
        "structured_targets": [{"document": "survay.csv", "version": "v1", "locator": {}}],
        "structured_documents": {"survay.csv"},
    }
    # Passing signed change
    resp_pass = {
        "answer": "The signed change is -4,191 Dollars (millions). It fell by 4,191 Dollars (millions), from 980,268 to 976,077, a decline of approximately 0.43%.",
        "citations": [{"document_filename": "survay.csv", "document_version": "v1", "operator": "compare", "operands": [980268, 976077], "row_ids": ["row1", "row2"]}],
        "executed_path": "structured_aggregate",
    }
    g_pass = grade_180_record(bench_item, resp_pass, resolved)
    assert g_pass["answer_correct"] is True
    assert g_pass["grounded_correct"] is True

    # Negative control 1: wrong sign (positive 4191 instead of negative -4191)
    resp_wrong_sign = {
        "answer": "The signed change is 4,191 Dollars (millions). It increased by 4,191 Dollars (millions), from 976,077 to 980,268.",
        "citations": [{"document_filename": "survay.csv", "document_version": "v1", "operator": "compare"}],
        "executed_path": "structured_aggregate",
    }
    assert grade_180_record(bench_item, resp_wrong_sign, resolved)["answer_correct"] is False

    # Negative control 2: wrong delta value
    resp_wrong_val = {
        "answer": "The signed change is -5,000 Dollars (millions).",
        "citations": [{"document_filename": "survay.csv", "document_version": "v1", "operator": "compare"}],
        "executed_path": "structured_aggregate",
    }
    assert grade_180_record(bench_item, resp_wrong_val, resolved)["answer_correct"] is False


def test_q071_staff_table_compression_and_grading():
    from schemas.models import Chunk
    from services.retrieval.compressor import compress_chunks

    c34 = Chunk(
        id="781fb8e7-79a0-5c1b-bfb6-113e6faf9b57:page:34:element:28",
        document_id="781fb8e7-79a0-5c1b-bfb6-113e6faf9b57",
        source_format="pdf",
        element_type="narrative_text",
        text="""2.4 The recruitment of staff in NFRA via deputation / short term contract, etc. was vigorously pursued
and as on 31.3.2021 the staff working in NFRA was as follows:
Serial Number Designation Number
7. Secretary 1
8. Executive Director 1
9. Chief General Manager 1
10. Assistant General Manager 1
11. Manager 1
12. Assistant Manager 4
Total 9 29""",
        metadata={"page_number": 34},
    )
    c_deap = Chunk(
        id="7383f935-50e3-503e-8c76-daf71ce50802:page:67:element:65",
        document_id="7383f935-50e3-503e-8c76-daf71ce50802",
        source_format="pdf",
        element_type="narrative_text",
        text="Matters relating to Staffing: each Regional Office should be manned by two Assistant Managers.",
        metadata={"page_number": 67},
    )

    q = "How many assistant managers are included in that staff table?"
    compressed = compress_chunks(q, [c_deap, c34])
    assert "Assistant Manager 4" in compressed

    bench_item = {
        "id": "KRE180-Q071",
        "question": q,
        "preferred_answer": "4.",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": {c34.id},
        "resolved_documents": {"2022050694-NFRA-Annual-Report.pdf"},
        "per_doc_chunk_ids": {"2022050694-NFRA-Annual-Report.pdf": {c34.id}},
        "structured_targets": [],
        "structured_documents": set(),
    }
    grade = grade_180_record(
        bench_item,
        {"answer": "4", "citations": [{"chunk_id": c34.id, "document_filename": "2022050694-NFRA-Annual-Report.pdf"}]},
        resolved,
    )
    assert grade["answer_correct"] is True
    assert grade["grounded_correct"] is True


def test_q139_compound_multi_source_scoring():
    bench_item = {
        "id": "KRE180-Q139",
        "question": "Name the 2018 AI strategy sector relevant to the 2025 electric mobility article, and give the latter article’s 2030 target.",
        "preferred_answer": "Smart mobility and transportation; 30% EV share of total vehicle sales by 2030.",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": {
            "0613a3f2-bfae-5873-b964-1a4226ba2623:page:7:element:5:s0",
            "147f1a56-51df-5dcc-8e9e-778723b96fdc:page:2:element:1:s0",
        },
        "resolved_documents": {
            "National-Strategy-for-Artificial-Intelligence.pdf",
            "Newsletter-NITI-SandhanOct-25.pdf",
        },
        "per_doc_chunk_ids": {
            "National-Strategy-for-Artificial-Intelligence.pdf": {"0613a3f2-bfae-5873-b964-1a4226ba2623:page:7:element:5:s0"},
            "Newsletter-NITI-SandhanOct-25.pdf": {"147f1a56-51df-5dcc-8e9e-778723b96fdc:page:2:element:1:s0"},
        },
        "structured_targets": [],
        "structured_documents": set(),
    }
    resp = {
        "answer": "The 2018 AI strategy sector relevant to the 2025 electric mobility article is Smart Mobility and Transportation. The 2030 target for electric mobility in the latter article is achieving a 30% EV share in total vehicle sales.",
        "citations": [
            {"chunk_id": "0613a3f2-bfae-5873-b964-1a4226ba2623:page:7:element:5:s0", "document_filename": "National-Strategy-for-Artificial-Intelligence.pdf"},
            {"chunk_id": "147f1a56-51df-5dcc-8e9e-778723b96fdc:page:2:element:1:s0", "document_filename": "Newsletter-NITI-SandhanOct-25.pdf"},
        ],
    }
    grade = grade_180_record(bench_item, resp, resolved)
    assert grade["answer_correct"] is True
    assert grade["grounded_correct"] is True
    assert grade["reason"] == "grounded_and_verified"


def test_predicate_field_and_missing_predicate_controls():
    from services.evaluation.mixed_180_evaluator import SCORER_VERSION

    assert SCORER_VERSION == "2.3.0"

    bench_item = {
        "id": "KRE180-PRED-TEST",
        "question": "What is the sum of Value for Year 2026?",
        "preferred_answer": "500",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": set(),
        "resolved_documents": {"data.csv"},
        "structured_targets": [
            {"document": "data.csv", "version": "v1", "locator": {"filter": {"Year": "2026"}}}
        ],
        "structured_documents": {"data.csv"},
    }

    # Positive control: exact field and value
    resp_ok = {
        "answer": "The sum for Value is 500.",
        "citations": [{
            "document_filename": "data.csv",
            "document_version": "v1",
            "operator": "sum",
            "predicate_columns": ["Year"],
            "predicate_values": ["2026"],
        }],
        "executed_path": "structured_aggregate",
    }
    assert grade_180_record(bench_item, resp_ok, resolved)["grounded_correct"] is True

    # Negative control 1: missing predicates
    resp_missing = {
        "answer": "The sum for Value is 500.",
        "citations": [{
            "document_filename": "data.csv",
            "document_version": "v1",
            "operator": "sum",
        }],
        "executed_path": "structured_aggregate",
    }
    assert grade_180_record(bench_item, resp_missing, resolved)["grounded_correct"] is False

    # Negative control 2: wrong field (Branch=2026 instead of Year=2026)
    resp_wrong_field = {
        "answer": "The sum for Value is 500.",
        "citations": [{
            "document_filename": "data.csv",
            "document_version": "v1",
            "operator": "sum",
            "predicate_columns": ["Branch"],
            "predicate_values": ["2026"],
        }],
        "executed_path": "structured_aggregate",
    }
    assert grade_180_record(bench_item, resp_wrong_field, resolved)["grounded_correct"] is False


def test_paired_ratio_operand_controls():
    bench_item = {
        "id": "VERIFY-RATIO-1",
        "question": "What is the ratio of Assets to Liabilities?",
        "preferred_answer": "2.0",
        "expected_state": "COMPLETE",
    }
    resolved = {
        "unscorable_reasons": [],
        "resolved_chunk_ids": {"doc1:page:1"},
        "resolved_documents": {"balance.pdf"},
        "per_doc_chunk_ids": {"balance.pdf": {"doc1:page:1"}},
        "structured_targets": [],
        "structured_documents": set(),
    }

    # Positive control: valid operands backed by cited evidence
    r_valid = grade_180_record(
        bench_item,
        {
            "answer": "The ratio is 2.0 (500 / 250).",
            "citations": [{"chunk_id": "doc1:page:1", "document_filename": "balance.pdf"}],
            "cited_evidence": "Total Assets: 500; Total Liabilities: 250.",
        },
        resolved,
    )
    assert r_valid["grounded_correct"] is True

    # Negative control: invented operands yielding same ratio 2.0
    r_invented = grade_180_record(
        bench_item,
        {
            "answer": "The ratio is 2.0 (200 / 100).",
            "citations": [{"chunk_id": "doc1:page:1", "document_filename": "balance.pdf"}],
            "cited_evidence": "Total Assets: 500; Total Liabilities: 250.",
        },
        resolved,
    )
    assert r_invented["grounded_correct"] is False
