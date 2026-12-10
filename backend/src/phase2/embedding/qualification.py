"""Bounded Titan Text Embeddings V2 qualification for pinned approved inputs."""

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
from typing import Any

from aws.payroll import BudgetExceeded, Pricing, Scope, Usage, UsageLedger
from phase1.audit.pricing import calculate_token_cost_usd, lookup_rate
from phase2.embedding.cache import EmbeddingCache, EmbeddingCacheEntry, embedding_cache_key
from phase2.embedding.titan import (
    TitanEmbeddingClient,
    TitanEmbeddingConfig,
    TitanEmbeddingError,
    cosine_similarity,
    validate_embedding_vector,
)

# Explicit approved input IDs for independent semantic acceptance checks
_ATTENTION_FORMULA_ID = "embed-814dcf3b152896345304106befab850fc55b4ba26df6e184ea381a805b35ead4"  # 1706 p4 display-4-1-47402
_ATTENTION_NARRATIVE_ID = "embed-4e3be9d364170d810fb39aef6f441a3f4e15f3d2afa7aef5e0e50849d9ec3ac1"  # 2501.09166v1 p1
_UNRELATED_SURVEY_ID = "embed-732e468303f807c9fb4b9499b60d1e3a1e4f0fa0e7162177baa0dbb798f2dbb3"  # survay.csv

_REPEATABILITY_MIN_COSINE = 0.9999
_SEMANTIC_MIN_COSINE = 0.25
_SEPARATION_MIN_DELTA = 0.10


@dataclass(frozen=True, slots=True)
class ApprovedEmbeddingSpec:
    document: str
    input_id: str
    type: str
    content_sha256: str
    source_version: str
    manifest_sha256: str
    utf8_bytes: int
    published_version: str = ""


@dataclass(frozen=True, slots=True)
class VerifiedApprovedInput:
    spec: ApprovedEmbeddingSpec
    text: str
    estimated_tokens: int
    reserved_tokens: int


@dataclass(frozen=True, slots=True)
class TitanItemResult:
    document: str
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
    latency_ms: float = 0.0
    cost_usd: str | None = None
    confirmed_cost_usd: str = "0"
    max_possible_cost_usd: str | None = None
    reason: str | None = None
    vector_norm: float | None = None


@dataclass(frozen=True, slots=True)
class TitanQualificationReport:
    executed: bool
    model_id: str
    region: str
    dimensions: int
    normalize: bool
    workspace_id: str
    items: tuple[TitanItemResult, ...]
    total_inputs: int
    unique_inputs: int
    deduplicated_inputs: int
    cache_hits: int
    calls_attempted: int
    retries: int
    uncertain_calls: int
    validation_passed: int
    failed_count: int
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None
    cost_usd: str | None
    confirmed_cost_usd: str
    max_possible_cost_usd: str | None
    p50_latency_ms: float | None
    p95_latency_ms: float | None
    acceptance_checks: dict[str, str]


def load_approved_specs(manifest_path: Path) -> tuple[ApprovedEmbeddingSpec, ...]:
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    return tuple(ApprovedEmbeddingSpec(**row) for row in raw["approved_inputs"])


def verify_approved_inputs(
    specs: tuple[ApprovedEmbeddingSpec, ...],
    output_dir: Path,
) -> tuple[VerifiedApprovedInput, ...]:
    """Verify upstream manifest integrity, content hashes, and source versions without altering text."""
    verified: list[VerifiedApprovedInput] = []
    manifest_cache: dict[str, dict[str, Any]] = {}
    for spec in specs:
        doc_dir = output_dir / spec.document
        if spec.document not in manifest_cache:
            q_data = json.loads((doc_dir / "qualification.json").read_text(encoding="utf-8"))
            raw_bytes = (doc_dir / "embedding_inputs.json").read_bytes()
            if q_data.get("manifest_sha256") != spec.manifest_sha256:
                raise ValueError(f"qualification_manifest_mismatch:{spec.document}")
            if sha256(raw_bytes).hexdigest() != spec.manifest_sha256:
                raise ValueError(f"embedding_manifest_digest_mismatch:{spec.document}")
            e_data = json.loads(raw_bytes)
            ca = e_data.get("canonical_artifact", {})
            allowed_integrity = {"upstream_digests_verified"} if spec.type != "dataset_schema" else {"upstream_digests_verified", "chunked_artifact_only"}
            if ca.get("integrity") not in allowed_integrity:
                raise ValueError(f"upstream_integrity_unverified:{spec.document}")
            chunked_path = doc_dir / "chunked.json"
            if chunked_path.exists() and sha256(chunked_path.read_bytes()).hexdigest() != ca.get("sha256"):
                raise ValueError(f"canonical_artifact_digest_mismatch:{spec.document}")
            manifest_cache[spec.document] = {row["id"]: row for row in e_data.get("inputs", [])}

        record = manifest_cache[spec.document].get(spec.input_id)
        if record is None or record.get("status") != "eligible":
            raise ValueError(f"input_not_eligible:{spec.document}:{spec.input_id}")
        if record.get("content_sha256") != spec.content_sha256:
            raise ValueError(f"content_sha256_mismatch:{spec.input_id}")
        if str(record.get("source", {}).get("source_version")) != spec.source_version:
            raise ValueError(f"source_version_mismatch:{spec.input_id}")
        text = record.get("text", "")
        if sha256(text.encode("utf-8")).hexdigest() != spec.content_sha256:
            raise ValueError(f"approved_text_modified:{spec.input_id}")

        utf8_bytes = len(text.encode("utf-8"))
        est = max(1, math.ceil(utf8_bytes / 4))
        res = max(est, utf8_bytes)  # Conservative 1 token/byte upper bound for UsageLedger
        verified.append(VerifiedApprovedInput(spec=spec, text=text, estimated_tokens=est, reserved_tokens=res))
    return tuple(verified)


def _percentile(values: list[float], pct: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, math.ceil(pct * len(ordered)) - 1))
    return round(ordered[idx], 3)


def qualify_titan_embeddings(
    verified_inputs: tuple[VerifiedApprovedInput, ...],
    *,
    execute: bool = False,
    workspace_id: str = "qualification",
    config: TitanEmbeddingConfig | None = None,
    client_factory: Callable[[], TitanEmbeddingClient] | None = None,
    cache: EmbeddingCache | None = None,
    budget: Usage | None = None,
    ledger: UsageLedger | None = None,
    max_workers: int = 4,
    timeout_s: float = 120.0,
) -> TitanQualificationReport:
    """Validate and optionally execute bounded Titan V2 embedding qualification."""
    cfg = config or TitanEmbeddingConfig()
    if execute:
        if budget is None or budget.calls <= 0 or budget.input_tokens <= 0 or budget.cost_usd <= 0:
            raise ValueError("Explicit positive budget (calls, input_tokens, cost_usd) is required for live execution")

    active_cache = cache if cache is not None else EmbeddingCache()
    active_ledger = ledger if ledger is not None else UsageLedger()
    scope = Scope(workspace_id, "titan-v2-qualification")
    if budget is not None:
        active_ledger.configure(scope, budget)
    rate = lookup_rate(cfg.model_id, cfg.region)
    pricing = Pricing(rate.input_per_million, rate.output_per_million) if rate is not None else None
    client = client_factory() if (execute and client_factory is not None) else (TitanEmbeddingClient(config=cfg) if execute else None)

    dedup_groups: dict[str, list[VerifiedApprovedInput]] = {}
    for item in verified_inputs:
        key = embedding_cache_key(
            workspace_id=workspace_id, model_id=cfg.model_id, dimensions=cfg.dimensions,
            normalize=cfg.normalize, content_sha256=item.spec.content_sha256,
            source_version=item.spec.source_version,
        )
        dedup_groups.setdefault(key, []).append(item)

    deadline = time.perf_counter() + timeout_s
    group_outcomes: dict[str, tuple[TitanItemResult, tuple[float, ...] | None]] = {}

    def _run_group(key: str, group: list[VerifiedApprovedInput]) -> tuple[str, TitanItemResult, tuple[float, ...] | None]:
        primary = group[0]
        cached = active_cache.get(key)
        if cached is not None:
            vec = validate_embedding_vector(list(cached.vector), expected_dimensions=cfg.dimensions, normalize=cfg.normalize)
            norm = math.sqrt(sum(x * x for x in vec))
            return key, TitanItemResult(
                document=primary.spec.document, input_id=primary.spec.input_id, type=primary.spec.type,
                content_sha256=primary.spec.content_sha256, source_version=primary.spec.source_version,
                cache_key=key, status="cached", estimated_tokens=primary.estimated_tokens,
                reserved_tokens=primary.reserved_tokens, vector_norm=round(norm, 6),
            ), vec

        if not execute or client is None:
            return key, TitanItemResult(
                document=primary.spec.document, input_id=primary.spec.input_id, type=primary.spec.type,
                content_sha256=primary.spec.content_sha256, source_version=primary.spec.source_version,
                cache_key=key, status="planned", estimated_tokens=primary.estimated_tokens,
                reserved_tokens=primary.reserved_tokens,
            ), None

        attempt_tokens: list[int | None] = []

        def before_attempt(_idx: int) -> Callable[[int | None, bool], None]:
            if pricing is None:
                raise BudgetExceeded(f"Unknown rate for model={cfg.model_id} region={cfg.region}")
            ticket = active_ledger._reserve(scope, pricing.usage(primary.reserved_tokens, 0))

            def finish(in_tok: int | None, failed: bool) -> None:
                attempt_tokens.append(in_tok)
                actual = pricing.usage(in_tok, 0) if in_tok is not None else None
                active_ledger._settle(scope, ticket, actual)

            return finish

        try:
            vec_res = client.embed(primary.text, deadline=deadline, before_attempt=before_attempt)
            norm = math.sqrt(sum(x * x for x in vec_res.vector))
            unc = sum(1 for t in attempt_tokens if t is None)
            conf_in = sum(t for t in attempt_tokens if t is not None)
            conf_cost = calculate_token_cost_usd(conf_in, 0, rate) or Decimal(0)
            unc_unit = calculate_token_cost_usd(primary.reserved_tokens, 0, rate) or Decimal(0)
            max_cost = conf_cost + unc_unit * unc
            active_cache.put(EmbeddingCacheEntry(
                cache_key=key, workspace_id=workspace_id, model_id=cfg.model_id,
                dimensions=cfg.dimensions, normalize=cfg.normalize,
                content_sha256=primary.spec.content_sha256, source_version=primary.spec.source_version,
                vector=vec_res.vector, input_tokens=vec_res.input_tokens,
            ))
            return key, TitanItemResult(
                document=primary.spec.document, input_id=primary.spec.input_id, type=primary.spec.type,
                content_sha256=primary.spec.content_sha256, source_version=primary.spec.source_version,
                cache_key=key, status="embedded", estimated_tokens=primary.estimated_tokens,
                reserved_tokens=primary.reserved_tokens,
                actual_input_tokens=conf_in if unc == 0 else None,
                attempts=len(attempt_tokens), retries=max(0, len(attempt_tokens) - 1),
                uncertain_calls=unc, latency_ms=round(vec_res.latency_ms, 3),
                cost_usd=str(conf_cost) if unc == 0 else None,
                confirmed_cost_usd=str(conf_cost), max_possible_cost_usd=str(max_cost),
                vector_norm=round(norm, 6),
            ), vec_res.vector
        except (TitanEmbeddingError, BudgetExceeded, ValueError) as exc:
            unc = sum(1 for t in attempt_tokens if t is None)
            conf_in = sum(t for t in attempt_tokens if t is not None)
            conf_cost = calculate_token_cost_usd(conf_in, 0, rate) or Decimal(0)
            unc_unit = calculate_token_cost_usd(primary.reserved_tokens, 0, rate) or Decimal(0)
            max_cost = conf_cost + unc_unit * unc
            return key, TitanItemResult(
                document=primary.spec.document, input_id=primary.spec.input_id, type=primary.spec.type,
                content_sha256=primary.spec.content_sha256, source_version=primary.spec.source_version,
                cache_key=key, status="failed", estimated_tokens=primary.estimated_tokens,
                reserved_tokens=primary.reserved_tokens,
                actual_input_tokens=conf_in if attempt_tokens and unc == 0 else None,
                attempts=len(attempt_tokens), retries=max(0, len(attempt_tokens) - 1),
                uncertain_calls=unc,
                cost_usd=str(conf_cost) if attempt_tokens and unc == 0 else None,
                confirmed_cost_usd=str(conf_cost), max_possible_cost_usd=str(max_cost),
                reason=str(exc),
            ), None

    with ThreadPoolExecutor(max_workers=max(1, min(max_workers, len(dedup_groups)))) as pool:
        for key, res, vec in pool.map(lambda kv: _run_group(kv[0], kv[1]), dedup_groups.items()):
            group_outcomes[key] = (res, vec)

    items: list[TitanItemResult] = []
    vectors_by_id: dict[str, tuple[float, ...]] = {}
    for item in verified_inputs:
        key = embedding_cache_key(
            workspace_id=workspace_id, model_id=cfg.model_id, dimensions=cfg.dimensions,
            normalize=cfg.normalize, content_sha256=item.spec.content_sha256,
            source_version=item.spec.source_version,
        )
        base_res, vec = group_outcomes[key]
        if base_res.input_id == item.spec.input_id:
            items.append(base_res)
        else:
            items.append(TitanItemResult(
                document=item.spec.document, input_id=item.spec.input_id, type=item.spec.type,
                content_sha256=item.spec.content_sha256, source_version=item.spec.source_version,
                cache_key=key, status="cached" if base_res.status in ("embedded", "cached") else base_res.status,
                estimated_tokens=item.estimated_tokens, reserved_tokens=0,
                vector_norm=base_res.vector_norm, reason=base_res.reason,
            ))
        if vec is not None:
            vectors_by_id[item.spec.input_id] = vec

    latencies = [r.latency_ms for r in group_outcomes.values() for r in (r[0],) if r.attempts > 0]
    calls_att = sum(r[0].attempts for r in group_outcomes.values())
    retries_tot = sum(r[0].retries for r in group_outcomes.values())
    unc_calls = sum(r[0].uncertain_calls for r in group_outcomes.values())
    conf_cost_tot = sum((Decimal(r[0].confirmed_cost_usd) for r in group_outcomes.values()), Decimal(0))
    max_cost_tot = sum((Decimal(r[0].max_possible_cost_usd) for r in group_outcomes.values() if r[0].max_possible_cost_usd is not None), Decimal(0))
    act_in = sum(r[0].actual_input_tokens for r in group_outcomes.values() if r[0].actual_input_tokens is not None) if calls_att > 0 and unc_calls == 0 else None

    # Bounded fresh repeatability probe bypassing cache, accounted within the same budget
    repeat_status = "UNMEASURED"
    if execute and client is not None and verified_inputs:
        probe = next((v for v in verified_inputs if v.spec.input_id in vectors_by_id), None)
        if probe is None:
            repeat_status = "FAIL (no_probe_vector)"
        else:
            probe_tokens: list[int | None] = []

            def probe_before(_idx: int) -> Callable[[int | None, bool], None]:
                if pricing is None:
                    raise BudgetExceeded(f"Unknown rate for model={cfg.model_id} region={cfg.region}")
                ticket = active_ledger._reserve(scope, pricing.usage(probe.reserved_tokens, 0))

                def finish(in_tok: int | None, failed: bool) -> None:
                    probe_tokens.append(in_tok)
                    actual = pricing.usage(in_tok, 0) if in_tok is not None else None
                    active_ledger._settle(scope, ticket, actual)

                return finish

            try:
                probe_res = client.embed(probe.text, deadline=deadline, before_attempt=probe_before)
                probe_cos = cosine_similarity(vectors_by_id[probe.spec.input_id], probe_res.vector)
                repeat_status = f"PASS (cos={probe_cos:.6f})" if probe_cos >= _REPEATABILITY_MIN_COSINE else f"FAIL (cos={probe_cos:.6f})"
            except (TitanEmbeddingError, BudgetExceeded, ValueError) as exc:
                repeat_status = f"FAIL ({exc})"
            probe_unc = sum(1 for t in probe_tokens if t is None)
            probe_in = sum(t for t in probe_tokens if t is not None)
            probe_conf = calculate_token_cost_usd(probe_in, 0, rate) or Decimal(0)
            probe_unc_unit = calculate_token_cost_usd(probe.reserved_tokens, 0, rate) or Decimal(0)
            calls_att += len(probe_tokens)
            retries_tot += max(0, len(probe_tokens) - 1)
            unc_calls += probe_unc
            conf_cost_tot += probe_conf
            max_cost_tot += probe_conf + probe_unc_unit * probe_unc
            if act_in is not None and probe_unc == 0:
                act_in += probe_in
            else:
                act_in = None

    checks = {
        "vector_integrity": "PASS" if execute and all(r.status in ("embedded", "cached") and r.vector_norm is not None for r in items) else ("UNMEASURED" if not execute else "FAIL"),
        "repeatability": repeat_status,
        "semantic_similarity": "UNMEASURED" if not execute else "FAIL (missing_vector)",
        "unrelated_separation": "UNMEASURED" if not execute else "FAIL (missing_vector)",
    }
    if _ATTENTION_FORMULA_ID in vectors_by_id and _ATTENTION_NARRATIVE_ID in vectors_by_id and _UNRELATED_SURVEY_ID in vectors_by_id:
        sim_attn = cosine_similarity(vectors_by_id[_ATTENTION_FORMULA_ID], vectors_by_id[_ATTENTION_NARRATIVE_ID])
        sim_unrel = cosine_similarity(vectors_by_id[_ATTENTION_FORMULA_ID], vectors_by_id[_UNRELATED_SURVEY_ID])
        delta = sim_attn - sim_unrel
        checks["semantic_similarity"] = (
            f"PASS ({sim_attn:.4f})" if sim_attn >= _SEMANTIC_MIN_COSINE and sim_attn > sim_unrel
            else f"FAIL ({sim_attn:.4f} vs unrel={sim_unrel:.4f})"
        )
        checks["unrelated_separation"] = (
            f"PASS (delta={delta:.4f})" if delta >= _SEPARATION_MIN_DELTA
            else f"FAIL (delta={delta:.4f} < {_SEPARATION_MIN_DELTA})"
        )

    return TitanQualificationReport(
        executed=execute, model_id=cfg.model_id, region=cfg.region, dimensions=cfg.dimensions,
        normalize=cfg.normalize, workspace_id=workspace_id, items=tuple(items),
        total_inputs=len(verified_inputs), unique_inputs=len(dedup_groups),
        deduplicated_inputs=len(verified_inputs) - len(dedup_groups),
        cache_hits=sum(1 for i in items if i.status == "cached"),
        calls_attempted=calls_att, retries=retries_tot,
        uncertain_calls=unc_calls,
        validation_passed=sum(1 for i in items if i.status in ("embedded", "cached")),
        failed_count=sum(1 for i in items if i.status == "failed"),
        estimated_tokens=sum(r[0].estimated_tokens for r in group_outcomes.values()),
        reserved_tokens=sum(r[0].reserved_tokens for r in group_outcomes.values()),
        actual_input_tokens=act_in,
        cost_usd=str(conf_cost_tot) if calls_att > 0 and unc_calls == 0 else None,
        confirmed_cost_usd=str(conf_cost_tot),
        max_possible_cost_usd=str(max_cost_tot) if calls_att > 0 else None,
        p50_latency_ms=_percentile(latencies, 0.50), p95_latency_ms=_percentile(latencies, 0.95),
        acceptance_checks=checks,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate or run bounded Titan V2 embedding qualification.")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--max-calls", type=int, default=30)
    parser.add_argument("--max-input-tokens", type=int, default=20_000)
    parser.add_argument("--max-cost-usd", type=Decimal, default=Decimal("0.005"))
    parser.add_argument("--cache-file", type=Path, default=None)
    parser.add_argument("--report-json", type=Path, default=None)
    args = parser.parse_args(argv)

    specs = load_approved_specs(args.manifest)
    verified = verify_approved_inputs(specs, args.output_dir)
    cache = EmbeddingCache.load(args.cache_file) if args.cache_file else EmbeddingCache()
    budget = Usage(calls=args.max_calls, input_tokens=args.max_input_tokens, output_tokens=0, cost_usd=args.max_cost_usd)
    report = qualify_titan_embeddings(verified, execute=args.execute, cache=cache, budget=budget)
    if args.cache_file and args.execute:
        cache.save(args.cache_file)
    if args.report_json:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    print(json.dumps({
        "executed": report.executed, "total_inputs": report.total_inputs, "unique_inputs": report.unique_inputs,
        "estimated_tokens": report.estimated_tokens, "reserved_tokens": report.reserved_tokens,
        "actual_input_tokens": report.actual_input_tokens, "confirmed_cost_usd": report.confirmed_cost_usd,
        "max_possible_cost_usd": report.max_possible_cost_usd, "cache_hits": report.cache_hits,
        "calls_attempted": report.calls_attempted, "retries": report.retries,
        "p50_latency_ms": report.p50_latency_ms, "p95_latency_ms": report.p95_latency_ms,
        "acceptance_checks": report.acceptance_checks,
    }, indent=2))
    if args.execute:
        if report.failed_count > 0 or not all(v.startswith("PASS") for v in report.acceptance_checks.values()):
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
