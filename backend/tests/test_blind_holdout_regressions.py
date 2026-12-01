"""Regression tests for H3 prose comparison and H6 colon-prose fidelity bypass."""

from __future__ import annotations

from unittest.mock import patch

import pytest

from schemas.models import Chunk
from services.retrieval.deterministic_executor import evaluate_two_operand_comparison
from services.retrieval.fidelity_check import CoverageError, _context_is_tabular, check_fidelity
from services.retrieval.subgoal_decomposer import decompose_query


def test_h3_prose_comparison_with_hyphenated_model_falls_through_to_llm():
    q = "Compare the efficiency of Helios-X4 from solar_inverter_spec with VoltVault-200 from battery_pack_spec."
    plan = decompose_query(q)
    sgs = [
        {
            "id": sg.subgoal_id,
            "query_text": sg.query_text,
            "source_hint": sg.source_hint,
            "eligible_sources": list(sg.eligible_sources),
            "operator": sg.target_operator.value,
        }
        for sg in plan.subgoals
    ]
    c1 = Chunk(
        id="doc_solar:p:0",
        document_id="doc_solar",
        source_format="docx",
        element_type="paragraph",
        text="Solar Inverter Spec: Model Helios-X4 converts DC array input at 97.4% peak efficiency.",
    )
    c2 = Chunk(
        id="doc_batt:p:0",
        document_id="doc_batt",
        source_format="docx",
        element_type="paragraph",
        text="Battery Pack Spec: Model VoltVault-200 stores 200 kWh with a roundtrip efficiency of 92.5%.",
    )
    res = evaluate_two_operand_comparison(q, sgs, [c1, c2])
    assert res["status"] == "unsupported", f"Expected unsupported (fall through to LLM), got {res}"


def test_h6_prose_with_colons_does_not_bypass_entity_fidelity():
    q = "What is the default Prometheus scrape interval in seconds?"
    ctx = (
        "[doc_inc:p:0] Incident Timeline: 09:14 UTC alert fired: primary database "
        "replica lag exceeded 45 seconds: failover completed at 09:19 UTC."
    )
    with pytest.raises(CoverageError):
        check_fidelity(q, [ctx])


def test_h4_supported_timeline_with_colons_passes_fidelity():
    q = "When did failover complete during the incident?"
    ctx = (
        "[doc_inc:p:0] Incident Timeline: 09:14 UTC alert fired: primary database "
        "replica lag exceeded 45 seconds: failover completed at 09:19 UTC."
    )
    score = check_fidelity(q, [ctx])
    assert score > 0.0


def test_multiline_prose_with_commas_or_pipes_does_not_bypass_fidelity():
    prose_commas = [
        "[doc1:p:0] During peak load, the inverter, battery, and controller operate in sync.",
        "[doc2:p:0] For maintenance, operators inspect cables, fuses, and cooling fans.",
    ]
    prose_pipes = [
        "[doc1:p:0] Status note: primary | secondary | standby modes are documented here.",
        "[doc2:p:0] Escalation note: tier1 | tier2 | tier3 contacts are listed below.",
    ]
    assert _context_is_tabular(prose_commas) is False
    assert _context_is_tabular(prose_pipes) is False

    # With unrelated low-similarity embeddings, fidelity must raise CoverageError instead of returning 1.0
    with patch("providers.embedding_provider.embed_text", return_value=[0.0, 1.0]):
        with pytest.raises(CoverageError):
            check_fidelity(
                "What is the maximum operating temperature?",
                prose_commas,
                query_embedding=[1.0, 0.0],
            )
        with pytest.raises(CoverageError):
            check_fidelity(
                "What is the maximum operating temperature?",
                prose_pipes,
                query_embedding=[1.0, 0.0],
            )


def test_genuine_table_metadata_bypasses_embedding_but_enforces_requirements():
    table_chunk = Chunk(
        id="doc_wh:row:0",
        document_id="doc_wh",
        source_format="csv",
        element_type="table_row",
        text="Warehouse: north | Quantity: 30",
    )
    assert _context_is_tabular([table_chunk.text], chunks=[table_chunk]) is True

    # Supported query on genuine table metadata bypasses embedding similarity gate
    with patch("providers.embedding_provider.embed_text", side_effect=AssertionError("should bypass embedding")):
        score = check_fidelity(
            "What is the Quantity for Warehouse north?",
            [table_chunk.text],
            query_embedding=[1.0, 0.0],
            chunks=[table_chunk],
        )
        assert score == 1.0

    # Unsupported lookalike with missing required entity must still fail even on genuine table metadata
    with pytest.raises(CoverageError):
        check_fidelity(
            "What is the default Prometheus scrape interval in seconds?",
            [table_chunk.text],
            query_embedding=[1.0, 0.0],
            chunks=[table_chunk],
        )
