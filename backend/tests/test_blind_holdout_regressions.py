"""Regression tests for H3 prose comparison and H6 colon-prose fidelity bypass."""

from __future__ import annotations

import pytest

from schemas.models import Chunk
from services.retrieval.deterministic_executor import evaluate_two_operand_comparison
from services.retrieval.fidelity_check import CoverageError, check_fidelity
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
