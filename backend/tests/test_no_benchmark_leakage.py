"""Regression tests ensuring no benchmark leakage or topic-specific shortcuts in production."""

from __future__ import annotations

import inspect
from pathlib import Path

from services.llm import llm_service
from services.retrieval.subgoal_decomposer import decompose_query


def test_llm_service_has_no_benchmark_leakage():
    src = inspect.getsource(llm_service)
    forbidden = [
        "June 2018",
        "October 7, 2025",
        "0.539",
        "0.54",
        "Assistant Manager 4",
        "KRE180",
    ]
    for term in forbidden:
        assert term not in src, f"Found benchmark leakage term {term!r} in llm_service.py"


def test_subgoal_decomposer_has_no_topic_shortcut():
    src = inspect.getsource(decompose_query)
    assert "Smart Mobility" not in src
    assert "focus sectors" not in src

    q1 = "Name the 2018 AI strategy sector relevant to the 2025 electric mobility article, and give the latter article’s 2030 target."
    p1 = decompose_query(q1)
    assert len(p1.subgoals) == 2
    assert "Smart Mobility" not in p1.subgoals[0].query_text
    assert "2025 electric mobility article" in p1.subgoals[1].query_text

    # Unrelated topic with identical grammar
    q2 = "Name the 2020 climate policy pillar relevant to the 2024 solar grid report, and give the latter report's 2035 target."
    p2 = decompose_query(q2)
    assert len(p2.subgoals) == 2
    assert "2020 climate policy" in p2.subgoals[0].query_text
    assert "2024 solar grid report" in p2.subgoals[1].query_text
    assert "2035 target" in p2.subgoals[1].query_text
