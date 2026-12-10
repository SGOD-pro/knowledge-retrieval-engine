"""Offline resilience tests for Titan V2 quota pacing, throttling, circuit breaker, cancellation, and restart."""

from __future__ import annotations

import io
import json
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
from threading import Event

import pytest
from aws.payroll import Usage, UsageLedger
from botocore.exceptions import BotoCoreError, ClientError
from phase2.embedding import (
    TITAN_V2_DIMENSIONS,
    EmbeddingCache,
    TitanEmbeddingCancelled,
    TitanEmbeddingClient,
    TitanEmbeddingConfig,
    TitanEmbeddingError,
    TitanEmbeddingThrottled,
    embed_document,
    embed_workspace,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
OUTPUT_DIR = REPO_ROOT / "backend" / "output"


def _throttle_error() -> ClientError:
    return ClientError({"Error": {"Code": "ThrottlingException", "Message": "Rate exceeded"}}, "InvokeModel")


def _ok_response(tokens: int = 20, request_id: str = "req-123") -> dict:
    vec = [1.0] + [0.0] * (TITAN_V2_DIMENSIONS - 1)
    return {
        "ResponseMetadata": {"RequestId": request_id},
        "body": io.BytesIO(json.dumps({"embedding": vec, "inputTextTokenCount": tokens}).encode()),
    }


def test_explicit_throttling_separated_from_uncertain_and_circuit_breaker_trips():
    calls = 0

    class _AlwaysThrottle:
        def invoke_model(self, **_kwargs):
            nonlocal calls
            calls += 1
            raise _throttle_error()

    cfg = TitanEmbeddingConfig(
        max_attempts=3, max_concurrent=1, requests_per_minute=None, min_interval_s=0.0,
        base_backoff_s=0.001, throttle_cooldown_s=0.01,
        circuit_breaker_threshold=2, circuit_breaker_cooldown_s=5.0,
    )
    client = TitanEmbeddingClient(_AlwaysThrottle(), config=cfg)

    with pytest.raises(TitanEmbeddingThrottled):
        client.embed("first input")
    assert client.circuit_open is True
    calls_after_trip = calls

    # While circuit is open, subsequent call fails fast without invoking Bedrock
    with pytest.raises(TitanEmbeddingThrottled, match="circuit breaker open"):
        client.embed("second input")
    assert calls == calls_after_trip


def test_circuit_breaker_recovers_after_cooldown():
    fail = True

    class _RecoveringBedrock:
        def invoke_model(self, **_kwargs):
            if fail:
                raise _throttle_error()
            return _ok_response(15, request_id="req-ok")

    cfg = TitanEmbeddingConfig(
        max_attempts=2, max_concurrent=1, requests_per_minute=None, min_interval_s=0.0,
        base_backoff_s=0.001, throttle_cooldown_s=0.005,
        circuit_breaker_threshold=2, circuit_breaker_cooldown_s=0.05,
    )
    client = TitanEmbeddingClient(_RecoveringBedrock(), config=cfg)
    with pytest.raises(TitanEmbeddingThrottled):
        client.embed("trip it")
    assert client.circuit_open is True

    time.sleep(0.06)
    fail = False
    res = client.embed("recover")
    assert res.request_id == "req-ok"
    assert client.circuit_open is False


def test_quota_pacing_and_deadline_enforced_before_dispatch():
    invoked = 0

    class _CountingBedrock:
        def invoke_model(self, **_kwargs):
            nonlocal invoked
            invoked += 1
            return _ok_response(10)

    cfg = TitanEmbeddingConfig(
        max_attempts=1, max_concurrent=2, requests_per_minute=30.0, min_interval_s=2.0,
    )
    client = TitanEmbeddingClient(_CountingBedrock(), config=cfg)
    client.embed("first")
    assert invoked == 1

    # Tight deadline shorter than 2.0s wait must fail BEFORE invoking Bedrock
    with pytest.raises(TitanEmbeddingError, match="deadline exceeded"):
        client.embed("second", deadline=time.perf_counter() + 0.05)
    assert invoked == 1


def test_concurrent_workers_and_throttling_cost_accounting(tmp_path):
    src = OUTPUT_DIR / "survay"
    doc_dir = tmp_path / "survay"
    shutil.copytree(src, doc_dir)

    attempts = 0

    class _FlakyThenOk:
        def invoke_model(self, **_kwargs):
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise _throttle_error()
            return _ok_response(25, request_id="req-survay")

    cfg = TitanEmbeddingConfig(
        max_attempts=3, max_concurrent=2, requests_per_minute=None, min_interval_s=0.0,
        base_backoff_s=0.001, throttle_cooldown_s=0.001,
    )
    client = TitanEmbeddingClient(_FlakyThenOk(), config=cfg)
    res = embed_document(
        doc_dir, workspace_id="ws-thr", gate=None, execute=True, client=client,
        cache=EmbeddingCache(), cache_path=tmp_path / "c.json",
        doc_budget=Usage(calls=5, input_tokens=5000, output_tokens=0, cost_usd=Decimal("0.01")),
        readiness_dir=tmp_path / "r",
    )
    assert res.readiness_status == "READY"
    assert res.calls_attempted == 2
    assert res.retries == 1
    assert res.throttled_calls == 1
    assert res.uncertain_calls == 0
    assert res.actual_input_tokens == 25
    assert res.records[0].request_id == "req-survay"


def test_uncertain_outcome_recorded_separately_and_ledger_preserved_across_restart(tmp_path):
    ws_dir = tmp_path / "ws"
    shutil.copytree(OUTPUT_DIR / "survay", ws_dir / "survay")
    shutil.copytree(OUTPUT_DIR / "MO_Post_2024_25", ws_dir / "MO_Post_2024_25")

    class _NetworkErrorOnSecond:
        def __init__(self):
            self.n = 0

        def invoke_model(self, **_kwargs):
            self.n += 1
            if self.n == 2:
                raise BotoCoreError()
            return _ok_response(12)

    cfg = TitanEmbeddingConfig(
        max_attempts=1, max_concurrent=1, requests_per_minute=None, min_interval_s=0.0,
    )
    shared_ledger = UsageLedger()
    ws_budget = Usage(calls=2, input_tokens=10_000, output_tokens=0, cost_usd=Decimal("0.01"))
    shared_ledger.configure_global(ws_budget)
    doc_budget = Usage(calls=2, input_tokens=5_000, output_tokens=0, cost_usd=Decimal("0.005"))
    cache_path = tmp_path / "cache.json"

    rep1 = embed_workspace(
        ws_dir, workspace_id="ws-res", gate=None, execute=True, config=cfg,
        client=TitanEmbeddingClient(_NetworkErrorOnSecond(), config=cfg),
        cache=EmbeddingCache(), cache_path=cache_path, ledger=shared_ledger,
        workspace_budget=ws_budget, doc_budget=doc_budget, readiness_dir=tmp_path / "r",
    )
    assert rep1.calls_attempted == 2
    assert rep1.uncertain_calls == 1
    assert rep1.throttled_calls == 0

    # Restart with same shared_ledger: 0 calls remain in ws_budget, cached doc still serves from cache
    rep2 = embed_workspace(
        ws_dir, workspace_id="ws-res", gate=None, execute=True, config=cfg,
        client=TitanEmbeddingClient(_NetworkErrorOnSecond(), config=cfg),
        cache=EmbeddingCache.load(cache_path), cache_path=cache_path, ledger=shared_ledger,
        workspace_budget=ws_budget, doc_budget=doc_budget, readiness_dir=tmp_path / "r",
    )
    assert rep2.cache_hits == 1
    assert rep2.documents[1].failed_count == 1  # BudgetExceeded preserved across restart!


def test_cooperative_cancellation_stops_workspace_cleanly(tmp_path):
    ws_dir = tmp_path / "ws"
    shutil.copytree(OUTPUT_DIR / "survay", ws_dir / "survay")
    shutil.copytree(OUTPUT_DIR / "MO_Post_2024_25", ws_dir / "MO_Post_2024_25")
    cancel = Event()
    cancel.set()

    rep = embed_workspace(
        ws_dir, workspace_id="ws-cancel", gate=None, execute=True,
        client=TitanEmbeddingClient(type("X", (), {"invoke_model": lambda *_a, **_k: _ok_response()})()),
        cache=EmbeddingCache(), cache_path=tmp_path / "c.json",
        workspace_budget=Usage(calls=10, input_tokens=10_000, output_tokens=0, cost_usd=Decimal("0.01")),
        doc_budget=Usage(calls=5, input_tokens=5_000, output_tokens=0, cost_usd=Decimal("0.005")),
        cancel_event=cancel,
    )
    assert rep.total_documents == 0
    assert rep.calls_attempted == 0


def test_external_ledger_enforces_workspace_budget_and_persists_across_restart(tmp_path):
    ws_dir = tmp_path / "ws"
    shutil.copytree(OUTPUT_DIR / "survay", ws_dir / "survay")
    shutil.copytree(OUTPUT_DIR / "MO_Post_2024_25", ws_dir / "MO_Post_2024_25")

    cfg = TitanEmbeddingConfig(max_attempts=1, max_concurrent=1, requests_per_minute=None, min_interval_s=0.0)
    external_ledger = UsageLedger()  # Unconfigured external ledger!
    ws_budget = Usage(calls=1, input_tokens=10_000, output_tokens=0, cost_usd=Decimal("0.01"))
    doc_budget = Usage(calls=5, input_tokens=5_000, output_tokens=0, cost_usd=Decimal("0.005"))

    rep1 = embed_workspace(
        ws_dir, workspace_id="ws-ext", gate=None, execute=True, config=cfg,
        client=TitanEmbeddingClient(type("X", (), {"invoke_model": lambda *_a, **_k: _ok_response(10)})(), config=cfg),
        cache=EmbeddingCache(), cache_path=tmp_path / "c.json",
        ledger=external_ledger, workspace_budget=ws_budget, doc_budget=doc_budget,
    )
    assert rep1.calls_attempted == 1
    assert rep1.documents[0].failed_count == 0
    assert rep1.documents[1].failed_count == 1  # Exceeded 1-call workspace_budget on 2nd doc

    # Persistent budget state survives process restart and cannot be reset
    budget_file = tmp_path / "budget_state.json"
    rep2 = embed_workspace(
        ws_dir, workspace_id="ws-pers", gate=None, execute=True, config=cfg,
        client=TitanEmbeddingClient(type("X", (), {"invoke_model": lambda *_a, **_k: _ok_response(10)})(), config=cfg),
        cache=EmbeddingCache(), cache_path=tmp_path / "c2.json",
        budget_state_path=budget_file, workspace_budget=ws_budget, doc_budget=doc_budget,
    )
    assert rep2.calls_attempted == 1
    assert budget_file.is_file()

    # Simulated restart loading budget_file must see 0 calls left and block new calls
    rep3 = embed_workspace(
        ws_dir, workspace_id="ws-pers", gate=None, execute=True, config=cfg,
        client=TitanEmbeddingClient(type("X", (), {"invoke_model": lambda *_a, **_k: _ok_response(10)})(), config=cfg),
        cache=EmbeddingCache(), cache_path=tmp_path / "c2.json",
        budget_state_path=budget_file, workspace_budget=ws_budget, doc_budget=doc_budget,
    )
    assert rep3.calls_attempted == 0


def test_single_absolute_workspace_deadline_enforced_across_documents(tmp_path):
    ws_dir = tmp_path / "ws"
    shutil.copytree(OUTPUT_DIR / "survay", ws_dir / "survay")
    shutil.copytree(OUTPUT_DIR / "MO_Post_2024_25", ws_dir / "MO_Post_2024_25")

    cfg = TitanEmbeddingConfig(max_attempts=1, max_concurrent=1, requests_per_minute=None, min_interval_s=0.0)
    # Expired deadline stops workspace before dispatching any document
    rep = embed_workspace(
        ws_dir, workspace_id="ws-dl", gate=None, execute=True, config=cfg,
        client=TitanEmbeddingClient(type("X", (), {"invoke_model": lambda *_a, **_k: _ok_response(10)})(), config=cfg),
        cache=EmbeddingCache(), cache_path=tmp_path / "c.json",
        workspace_budget=Usage(calls=10, input_tokens=10_000, output_tokens=0, cost_usd=Decimal("0.01")),
        doc_budget=Usage(calls=5, input_tokens=5_000, output_tokens=0, cost_usd=Decimal("0.005")),
        deadline=time.perf_counter() - 1.0,
    )
    assert rep.total_documents == 0
    assert rep.calls_attempted == 0
