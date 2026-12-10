"""Bounded document-level and workspace-level Titan V2 batch embedding orchestration."""

from __future__ import annotations

import argparse
import json
import math
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from typing import Any, Literal

from aws.payroll import BudgetExceeded, Pricing, Scope, Usage, UsageLedger
from phase1.audit.pricing import calculate_token_cost_usd, lookup_rate
from phase2.embedding.cache import EmbeddingCache, EmbeddingCacheEntry, embedding_cache_key
from phase2.embedding.titan import (
    TitanEmbeddingClient,
    TitanEmbeddingConfig,
    TitanEmbeddingError,
    validate_embedding_vector,
)

ReadinessStatus = Literal["READY", "PARTIAL", "NOT_READY", "DRY_RUN"]


@dataclass(frozen=True, slots=True)
class ApprovedInputGate:
    """Explicit semantic approval gate separating structurally eligible from approved inputs."""

    approved_ids: frozenset[str]
    excluded_failed_ids: frozenset[str] = frozenset()

    @classmethod
    def from_manifest(cls, manifest_path: Path) -> ApprovedInputGate:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        approved = frozenset(row["input_id"] for row in raw.get("approved_inputs", []))
        failed = frozenset(
            row["input_id"] for row in raw.get("excluded_failed_inputs", []) if row.get("input_id")
        )
        return cls(approved_ids=approved, excluded_failed_ids=failed)


@dataclass(frozen=True, slots=True)
class EmbeddingRecordOutcome:
    input_id: str
    type: str
    content_sha256: str
    source_version: str
    cache_key: str
    status: str  # "embedded" | "cached" | "failed" | "planned"
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None = None
    attempts: int = 0
    retries: int = 0
    uncertain_calls: int = 0
    confirmed_cost_usd: str = "0"
    reason: str | None = None


@dataclass(frozen=True, slots=True)
class DocumentEmbeddingResult:
    document: str
    workspace_id: str
    model_id: str
    dimensions: int
    normalize: bool
    manifest_sha256: str
    readiness_status: ReadinessStatus
    structurally_eligible_count: int
    excluded_count: int
    approved_count: int
    unapproved_count: int
    embedded_count: int
    cached_count: int
    failed_count: int
    required_calls: int
    calls_attempted: int
    retries: int
    uncertain_calls: int
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None
    confirmed_cost_usd: str
    max_possible_cost_usd: str
    records: tuple[EmbeddingRecordOutcome, ...]


@dataclass(frozen=True, slots=True)
class WorkspaceEmbeddingReport:
    executed: bool
    workspace_id: str
    model_id: str
    region: str
    documents: tuple[DocumentEmbeddingResult, ...]
    total_documents: int
    ready_documents: int
    partial_documents: int
    not_ready_documents: int
    structurally_eligible_inputs: int
    excluded_inputs: int
    approved_inputs: int
    unapproved_inputs: int
    cache_hits: int
    required_calls: int
    calls_attempted: int
    retries: int
    uncertain_calls: int
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None
    confirmed_cost_usd: str
    max_possible_cost_usd: str


def _load_verified_document_inputs(doc_dir: Path) -> tuple[str, list[dict[str, Any]], int]:
    raw_bytes = (doc_dir / "embedding_inputs.json").read_bytes()
    manifest_sha = sha256(raw_bytes).hexdigest()
    e_data = json.loads(raw_bytes)
    ca = e_data.get("canonical_artifact", {})
    chunked_path = doc_dir / "chunked.json"
    if chunked_path.exists() and ca.get("sha256"):
        if sha256(chunked_path.read_bytes()).hexdigest() != ca.get("sha256"):
            raise ValueError(f"canonical_artifact_digest_mismatch:{doc_dir.name}")
    inputs = e_data.get("inputs", [])
    eligible = [r for r in inputs if r.get("status") == "eligible"]
    excluded = len(inputs) - len(eligible)
    return manifest_sha, eligible, excluded


def embed_document(
    doc_dir: Path,
    *,
    workspace_id: str,
    gate: ApprovedInputGate | None = None,
    approve_all_eligible: bool = False,
    execute: bool = False,
    config: TitanEmbeddingConfig | None = None,
    client: TitanEmbeddingClient | None = None,
    cache: EmbeddingCache | None = None,
    ledger: UsageLedger | None = None,
    doc_budget: Usage | None = None,
    readiness_dir: Path | None = None,
    max_workers: int = 4,
    timeout_s: float = 120.0,
) -> DocumentEmbeddingResult:
    """Orchestrate bounded, idempotent embedding generation for a single document."""
    cfg = config or TitanEmbeddingConfig()
    if execute and (doc_budget is None or doc_budget.calls <= 0 or doc_budget.input_tokens <= 0 or doc_budget.cost_usd <= 0):
        raise ValueError("Explicit positive doc_budget is required for live execution")

    manifest_sha, eligible, excluded_count = _load_verified_document_inputs(doc_dir)
    approved_records: list[dict[str, Any]] = []
    unapproved_count = 0
    for rec in eligible:
        rid = str(rec["id"])
        if gate is not None:
            if rid in gate.approved_ids and rid not in gate.excluded_failed_ids:
                approved_records.append(rec)
            else:
                unapproved_count += 1
        elif approve_all_eligible:
            approved_records.append(rec)
        else:
            unapproved_count += 1

    active_cache = cache if cache is not None else EmbeddingCache()
    active_ledger = ledger if ledger is not None else UsageLedger()
    scope = Scope(workspace_id, doc_dir.name)
    if doc_budget is not None:
        active_ledger.configure(scope, doc_budget)
    rate = lookup_rate(cfg.model_id, cfg.region)
    pricing = Pricing(rate.input_per_million, rate.output_per_million) if rate is not None else None
    active_client = client if client is not None else (TitanEmbeddingClient(config=cfg) if execute else None)

    dedup: dict[str, list[dict[str, Any]]] = {}
    for rec in approved_records:
        text = rec.get("text", "")
        csha = rec.get("content_sha256") or sha256(text.encode("utf-8")).hexdigest()
        if sha256(text.encode("utf-8")).hexdigest() != csha:
            raise ValueError(f"content_sha256_mismatch:{rec['id']}")
        sver = str(rec.get("source", {}).get("source_version", ""))
        key = embedding_cache_key(
            workspace_id=workspace_id, model_id=cfg.model_id, dimensions=cfg.dimensions,
            normalize=cfg.normalize, content_sha256=csha, source_version=sver,
        )
        dedup.setdefault(key, []).append(rec)

    deadline = time.perf_counter() + timeout_s
    group_results: dict[str, EmbeddingRecordOutcome] = {}

    def _process(key: str, recs: list[dict[str, Any]]) -> tuple[str, EmbeddingRecordOutcome]:
        primary = recs[0]
        text = primary["text"]
        csha = primary["content_sha256"]
        sver = str(primary.get("source", {}).get("source_version", ""))
        utf8_bytes = len(text.encode("utf-8"))
        est = max(1, math.ceil(utf8_bytes / 4))
        res = max(est, utf8_bytes)

        cached = active_cache.get(key)
        if cached is not None:
            validate_embedding_vector(list(cached.vector), expected_dimensions=cfg.dimensions, normalize=cfg.normalize)
            return key, EmbeddingRecordOutcome(
                input_id=primary["id"], type=primary["type"], content_sha256=csha, source_version=sver,
                cache_key=key, status="cached", estimated_tokens=est, reserved_tokens=0,
            )

        if not execute or active_client is None:
            return key, EmbeddingRecordOutcome(
                input_id=primary["id"], type=primary["type"], content_sha256=csha, source_version=sver,
                cache_key=key, status="planned", estimated_tokens=est, reserved_tokens=res,
            )

        attempt_tokens: list[int | None] = []

        def before_attempt(_idx: int) -> Callable[[int | None, bool], None]:
            if pricing is None:
                raise BudgetExceeded(f"Unknown rate for model={cfg.model_id} region={cfg.region}")
            ticket = active_ledger._reserve(scope, pricing.usage(res, 0))

            def finish(in_tok: int | None, failed: bool) -> None:
                attempt_tokens.append(in_tok)
                actual = pricing.usage(in_tok, 0) if in_tok is not None else None
                active_ledger._settle(scope, ticket, actual)

            return finish

        try:
            vec_res = active_client.embed(text, deadline=deadline, before_attempt=before_attempt)
            unc = sum(1 for t in attempt_tokens if t is None)
            conf_in = sum(t for t in attempt_tokens if t is not None)
            conf_cost = calculate_token_cost_usd(conf_in, 0, rate) or Decimal(0)
            active_cache.put(EmbeddingCacheEntry(
                cache_key=key, workspace_id=workspace_id, model_id=cfg.model_id,
                dimensions=cfg.dimensions, normalize=cfg.normalize,
                content_sha256=csha, source_version=sver,
                vector=vec_res.vector, input_tokens=vec_res.input_tokens,
            ))
            return key, EmbeddingRecordOutcome(
                input_id=primary["id"], type=primary["type"], content_sha256=csha, source_version=sver,
                cache_key=key, status="embedded", estimated_tokens=est, reserved_tokens=res,
                actual_input_tokens=conf_in if unc == 0 else None,
                attempts=len(attempt_tokens), retries=max(0, len(attempt_tokens) - 1),
                uncertain_calls=unc, confirmed_cost_usd=str(conf_cost),
            )
        except (TitanEmbeddingError, BudgetExceeded, ValueError) as exc:
            unc = sum(1 for t in attempt_tokens if t is None)
            conf_in = sum(t for t in attempt_tokens if t is not None)
            conf_cost = calculate_token_cost_usd(conf_in, 0, rate) or Decimal(0)
            return key, EmbeddingRecordOutcome(
                input_id=primary["id"], type=primary["type"], content_sha256=csha, source_version=sver,
                cache_key=key, status="failed", estimated_tokens=est, reserved_tokens=res,
                actual_input_tokens=conf_in if attempt_tokens and unc == 0 else None,
                attempts=len(attempt_tokens), retries=max(0, len(attempt_tokens) - 1),
                uncertain_calls=unc, confirmed_cost_usd=str(conf_cost), reason=str(exc),
            )

    if dedup:
        with ThreadPoolExecutor(max_workers=max(1, min(max_workers, len(dedup)))) as pool:
            for key, outcome in pool.map(lambda kv: _process(kv[0], kv[1]), dedup.items()):
                group_results[key] = outcome

    outcomes: list[EmbeddingRecordOutcome] = []
    for rec in approved_records:
        csha = rec["content_sha256"]
        sver = str(rec.get("source", {}).get("source_version", ""))
        key = embedding_cache_key(
            workspace_id=workspace_id, model_id=cfg.model_id, dimensions=cfg.dimensions,
            normalize=cfg.normalize, content_sha256=csha, source_version=sver,
        )
        base = group_results[key]
        if base.input_id == rec["id"]:
            outcomes.append(base)
        else:
            outcomes.append(EmbeddingRecordOutcome(
                input_id=rec["id"], type=rec["type"], content_sha256=csha, source_version=sver,
                cache_key=key, status="cached" if base.status in ("embedded", "cached") else base.status,
                estimated_tokens=base.estimated_tokens, reserved_tokens=0, reason=base.reason,
            ))

    emb_cnt = sum(1 for o in outcomes if o.status == "embedded")
    cac_cnt = sum(1 for o in outcomes if o.status == "cached")
    fai_cnt = sum(1 for o in outcomes if o.status == "failed")
    req_cnt = sum(1 for g in group_results.values() if g.status == "planned")
    att_cnt = sum(g.attempts for g in group_results.values())
    ret_cnt = sum(g.retries for g in group_results.values())
    unc_cnt = sum(g.uncertain_calls for g in group_results.values())
    est_tot = sum(g.estimated_tokens for g in group_results.values())
    res_tot = sum(g.reserved_tokens for g in group_results.values())
    act_tot = sum(g.actual_input_tokens for g in group_results.values() if g.actual_input_tokens is not None) if att_cnt > 0 and unc_cnt == 0 else None
    conf_cost = sum((Decimal(g.confirmed_cost_usd) for g in group_results.values()), Decimal(0))
    max_cost = (
        calculate_token_cost_usd(res_tot, 0, rate) or Decimal(0)
        if not execute
        else conf_cost + sum(((calculate_token_cost_usd(g.reserved_tokens, 0, rate) or Decimal(0)) * g.uncertain_calls for g in group_results.values()), Decimal(0))
    )

    if not execute:
        readiness: ReadinessStatus = "DRY_RUN"
    elif approved_records and (emb_cnt + cac_cnt) == len(approved_records) and fai_cnt == 0 and unapproved_count == 0:
        readiness = "READY"
    elif (emb_cnt + cac_cnt) > 0:
        readiness = "PARTIAL"
    else:
        readiness = "NOT_READY"

    res_obj = DocumentEmbeddingResult(
        document=doc_dir.name, workspace_id=workspace_id, model_id=cfg.model_id,
        dimensions=cfg.dimensions, normalize=cfg.normalize, manifest_sha256=manifest_sha,
        readiness_status=readiness, structurally_eligible_count=len(eligible),
        excluded_count=excluded_count, approved_count=len(approved_records),
        unapproved_count=unapproved_count, embedded_count=emb_cnt, cached_count=cac_cnt,
        failed_count=fai_cnt, required_calls=req_cnt, calls_attempted=att_cnt,
        retries=ret_cnt, uncertain_calls=unc_cnt, estimated_tokens=est_tot,
        reserved_tokens=res_tot, actual_input_tokens=act_tot,
        confirmed_cost_usd=str(conf_cost), max_possible_cost_usd=str(max_cost),
        records=tuple(outcomes),
    )
    if readiness_dir is not None and execute:
        out_path = readiness_dir / doc_dir.name / "embedding_readiness.json"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(asdict(res_obj), indent=2), encoding="utf-8")
    return res_obj


def embed_workspace(
    output_dir: Path,
    *,
    workspace_id: str = "qualification",
    gate: ApprovedInputGate | None = None,
    approve_all_eligible: bool = False,
    execute: bool = False,
    config: TitanEmbeddingConfig | None = None,
    client: TitanEmbeddingClient | None = None,
    cache: EmbeddingCache | None = None,
    workspace_budget: Usage | None = None,
    doc_budget: Usage | None = None,
    readiness_dir: Path | None = None,
    max_workers: int = 4,
    timeout_s: float = 120.0,
) -> WorkspaceEmbeddingReport:
    """Orchestrate bounded batch embedding generation across all documents in output_dir."""
    cfg = config or TitanEmbeddingConfig()
    if execute:
        for name, b in (("workspace_budget", workspace_budget), ("doc_budget", doc_budget)):
            if b is None or b.calls <= 0 or b.input_tokens <= 0 or b.cost_usd <= 0:
                raise ValueError(f"Explicit positive {name} is required for live workspace execution")

    active_ledger = UsageLedger()
    if workspace_budget is not None:
        active_ledger.configure_global(workspace_budget)
    active_cache = cache if cache is not None else EmbeddingCache()
    active_client = client if client is not None else (TitanEmbeddingClient(config=cfg) if execute else None)

    doc_dirs = sorted(p.parent for p in output_dir.glob("*/embedding_inputs.json"))
    results = [
        embed_document(
            d, workspace_id=workspace_id, gate=gate, approve_all_eligible=approve_all_eligible,
            execute=execute, config=cfg, client=active_client, cache=active_cache,
            ledger=active_ledger, doc_budget=doc_budget, readiness_dir=readiness_dir,
            max_workers=max_workers, timeout_s=timeout_s,
        )
        for d in doc_dirs
    ]
    tot_att = sum(r.calls_attempted for r in results)
    tot_unc = sum(r.uncertain_calls for r in results)
    tot_act = sum(r.actual_input_tokens for r in results if r.actual_input_tokens is not None) if tot_att > 0 and tot_unc == 0 else None
    return WorkspaceEmbeddingReport(
        executed=execute, workspace_id=workspace_id, model_id=cfg.model_id, region=cfg.region,
        documents=tuple(results), total_documents=len(results),
        ready_documents=sum(1 for r in results if r.readiness_status == "READY"),
        partial_documents=sum(1 for r in results if r.readiness_status == "PARTIAL"),
        not_ready_documents=sum(1 for r in results if r.readiness_status == "NOT_READY"),
        structurally_eligible_inputs=sum(r.structurally_eligible_count for r in results),
        excluded_inputs=sum(r.excluded_count for r in results),
        approved_inputs=sum(r.approved_count for r in results),
        unapproved_inputs=sum(r.unapproved_count for r in results),
        cache_hits=sum(r.cached_count for r in results),
        required_calls=sum(r.required_calls for r in results),
        calls_attempted=tot_att, retries=sum(r.retries for r in results),
        uncertain_calls=tot_unc,
        estimated_tokens=sum(r.estimated_tokens for r in results),
        reserved_tokens=sum(r.reserved_tokens for r in results),
        actual_input_tokens=tot_act,
        confirmed_cost_usd=str(sum((Decimal(r.confirmed_cost_usd) for r in results), Decimal(0))),
        max_possible_cost_usd=str(sum((Decimal(r.max_possible_cost_usd) for r in results), Decimal(0))),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dry-run or execute bounded Titan V2 workspace batch embeddings.")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--approval-manifest", type=Path, default=None)
    parser.add_argument("--workspace-id", type=str, default="qualification")
    parser.add_argument("--cache-file", type=Path, default=None)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--max-ws-calls", type=int, default=100)
    parser.add_argument("--max-ws-tokens", type=int, default=100_000)
    parser.add_argument("--max-ws-cost-usd", type=Decimal, default=Decimal("0.01"))
    parser.add_argument("--max-doc-calls", type=int, default=30)
    parser.add_argument("--max-doc-tokens", type=int, default=30_000)
    parser.add_argument("--max-doc-cost-usd", type=Decimal, default=Decimal("0.005"))
    parser.add_argument("--report-json", type=Path, default=None)
    args = parser.parse_args(argv)

    gate = ApprovedInputGate.from_manifest(args.approval_manifest) if args.approval_manifest else None
    cache = EmbeddingCache.load(args.cache_file) if args.cache_file else EmbeddingCache()
    ws_budget = Usage(calls=args.max_ws_calls, input_tokens=args.max_ws_tokens, output_tokens=0, cost_usd=args.max_ws_cost_usd)
    doc_budget = Usage(calls=args.max_doc_calls, input_tokens=args.max_doc_tokens, output_tokens=0, cost_usd=args.max_doc_cost_usd)
    report = embed_workspace(
        args.output_dir, workspace_id=args.workspace_id, gate=gate, execute=args.execute,
        cache=cache, workspace_budget=ws_budget, doc_budget=doc_budget,
        readiness_dir=args.output_dir if args.execute else None,
    )
    if args.cache_file and args.execute:
        cache.save(args.cache_file)
    if args.report_json:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    print(json.dumps({
        "executed": report.executed, "workspace_id": report.workspace_id,
        "total_documents": report.total_documents,
        "structurally_eligible_inputs": report.structurally_eligible_inputs,
        "excluded_inputs": report.excluded_inputs,
        "approved_inputs": report.approved_inputs,
        "unapproved_inputs": report.unapproved_inputs,
        "cache_hits": report.cache_hits, "required_calls": report.required_calls,
        "estimated_tokens": report.estimated_tokens, "reserved_tokens": report.reserved_tokens,
        "max_possible_cost_usd": report.max_possible_cost_usd,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
