from __future__ import annotations

import pytest
from services.evaluation.mixed_180_evaluator import (
    SCORER_VERSION,
    grade_180_record,
    resolve_180_locators,
)
from schemas.models import Chunk


def test_scorer_version():
    assert SCORER_VERSION == "2.1.0"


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
        "citations": [{"document_filename": "MO_Post_2024_25.csv", "document_version": "v1", "operator": "ratio"}],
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
        "citations": [{"document_filename": "MO_Post_2024_25.csv", "document_version": "v1", "operator": "ratio"}],
        "executed_path": "structured_aggregate",
    }
    assert grade_180_record(bench_item, resp_unsupported, resolved)["answer_correct"] is False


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
        "citations": [{"document_filename": "survay.csv", "document_version": "v1", "operator": "compare"}],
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
