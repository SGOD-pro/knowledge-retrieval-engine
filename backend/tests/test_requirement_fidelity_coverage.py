"""Regression tests for requirement-level evidence coverage in fidelity_check."""

from __future__ import annotations

import pytest

from services.retrieval.fidelity_check import CoverageError, check_fidelity


def test_q3_missing_named_entity_and_zero_overlap_fails_fidelity():
    q3 = "What is the default Kafka retention period in hours?"
    ctx = (
        "[doc_tel:p:0] Distributed Telemetry Architecture: A token bucket is a rate-limiting "
        "algorithm that controls API traffic. The configured burst_ceiling_ms is 240."
    )
    with pytest.raises(CoverageError):
        check_fidelity(q3, [ctx])


def test_q1_supported_query_passes_fidelity():
    q1 = "What is the configured burst_ceiling_ms in telemetry_rate_limiting?"
    ctx = (
        "[doc_tel:p:0] Distributed Telemetry Architecture: A token bucket is a rate-limiting "
        "algorithm that controls API traffic. The configured burst_ceiling_ms is 240."
    )
    score = check_fidelity(q1, [ctx])
    assert score > 0.0


def test_fresh_paraphrase_without_missing_entity_passes_fidelity():
    import numpy as np
    from unittest.mock import patch

    q_para = "What is the maximum wait time before dynamic batching times out?"
    ctx = (
        "[doc_gpu:p:0] Serving Runtime Notes: Dynamic batching groups up to 32 sequences "
        "with a 12 millisecond queue timeout."
    )
    unit_vec = np.ones(384, dtype=np.float32) / np.sqrt(384.0)
    with patch("ingestion.embed_service.embed_fast_local", return_value=unit_vec):
        score = check_fidelity(q_para, [ctx])
    assert score > 0.35
