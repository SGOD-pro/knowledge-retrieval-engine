"""Readiness status evaluation and result builders for batch embeddings."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from typing import Any

from phase1.audit.pricing import calculate_token_cost_usd
from phase2.embedding.admission import AdmissionSummary
from phase2.embedding.contracts import (
    DocumentEmbeddingResult,
    EmbeddingRecordOutcome,
    ReadinessStatus,
    WorkspaceEmbeddingReport,
)
from phase2.embedding.titan import TitanEmbeddingConfig


def compute_readiness_status(
    *,
    execute: bool,
    admitted_count: int,
    embedded_count: int,
    cached_count: int,
    failed_count: int,
    pending_review_count: int,
    genuine_unresolved_count: int,
    rejected_count: int,
    coverage_blockers: tuple[str, ...] = (),
) -> ReadinessStatus:
    """Compute truthful document readiness status from execution and admission counts."""
    if not execute:
        return "DRY_RUN"
    if (
        admitted_count > 0
        and (embedded_count + cached_count) == admitted_count
        and failed_count == 0
        and pending_review_count == 0
        and genuine_unresolved_count == 0
        and rejected_count == 0
        and not coverage_blockers
    ):
        return "READY"
    if (embedded_count + cached_count) > 0:
        return "PARTIAL"
    return "NOT_READY"


def build_document_result(
    *,
    doc_name: str,
    workspace_id: str,
    cfg: TitanEmbeddingConfig,
    manifest_sha: str,
    eligible_count: int,
    unresolved_count: int,
    admission: AdmissionSummary,
    outcomes: list[EmbeddingRecordOutcome],
    group_results: dict[str, EmbeddingRecordOutcome],
    deduplicated_count: int,
    rate: Any,
    execute: bool,
    coverage_blockers: tuple[str, ...] = (),
) -> DocumentEmbeddingResult:
    """Aggregate group and per-record outcomes into a DocumentEmbeddingResult."""
    emb_cnt = sum(1 for o in outcomes if o.status == "embedded")
    cac_cnt = sum(1 for o in outcomes if o.status == "cached")
    fai_cnt = sum(1 for o in outcomes if o.status == "failed")
    req_cnt = sum(1 for g in group_results.values() if g.status == "planned")
    att_cnt = sum(g.attempts for g in group_results.values())
    ret_cnt = sum(g.retries for g in group_results.values())
    thr_cnt = sum(g.throttled_calls for g in group_results.values())
    unc_cnt = sum(g.uncertain_calls for g in group_results.values())
    est_tot = sum(g.estimated_tokens for g in group_results.values())
    res_tot = sum(g.reserved_tokens for g in group_results.values())
    act_tot = (
        sum(g.actual_input_tokens for g in group_results.values() if g.actual_input_tokens is not None)
        if att_cnt > 0 and unc_cnt == 0
        else None
    )
    conf_cost = sum((Decimal(g.confirmed_cost_usd) for g in group_results.values()), Decimal(0))
    max_cost = (
        calculate_token_cost_usd(res_tot, 0, rate) or Decimal(0)
        if not execute
        else conf_cost
        + sum(
            ((calculate_token_cost_usd(g.reserved_tokens, 0, rate) or Decimal(0)) * g.uncertain_calls for g in group_results.values()),
            Decimal(0),
        )
    )
    readiness = compute_readiness_status(
        execute=execute,
        admitted_count=len(admission.admitted_pairs),
        embedded_count=emb_cnt,
        cached_count=cac_cnt,
        failed_count=fai_cnt,
        pending_review_count=admission.pending_review_count,
        genuine_unresolved_count=admission.genuine_unresolved_count,
        rejected_count=admission.rejected_count,
        coverage_blockers=coverage_blockers,
    )
    return DocumentEmbeddingResult(
        document=doc_name, workspace_id=workspace_id, model_id=cfg.model_id,
        dimensions=cfg.dimensions, normalize=cfg.normalize, manifest_sha256=manifest_sha,
        readiness_status=readiness, structurally_eligible_count=eligible_count,
        excluded_count=unresolved_count,
        structural_exclusions_count=admission.structural_exclusions_count,
        genuine_unresolved_count=admission.genuine_unresolved_count,
        approved_count=len(admission.admitted_pairs),
        source_verified_count=admission.source_verified_count,
        auto_admitted_count=admission.auto_admitted_count,
        rejected_count=admission.rejected_count,
        pending_review_count=admission.pending_review_count,
        embedded_count=emb_cnt, cached_count=cac_cnt, failed_count=fai_cnt,
        deduplicated_count=deduplicated_count, required_calls=req_cnt, calls_attempted=att_cnt,
        retries=ret_cnt, throttled_calls=thr_cnt, uncertain_calls=unc_cnt, estimated_tokens=est_tot,
        reserved_tokens=res_tot, actual_input_tokens=act_tot,
        confirmed_cost_usd=str(conf_cost), max_possible_cost_usd=str(max_cost),
        by_type=dict(admission.by_type), admission_reasons=dict(admission.admission_reasons),
        rejection_reasons=dict(admission.rejection_reasons), unresolved_reasons=dict(admission.unresolved_reasons),
        records=tuple(outcomes),
        coverage_blockers=coverage_blockers,
    )


def build_workspace_report(
    *,
    execute: bool,
    workspace_id: str,
    cfg: TitanEmbeddingConfig,
    results: list[DocumentEmbeddingResult],
) -> WorkspaceEmbeddingReport:
    """Aggregate document results into a WorkspaceEmbeddingReport."""
    tot_att = sum(r.calls_attempted for r in results)
    tot_unc = sum(r.uncertain_calls for r in results)
    tot_act = (
        sum(r.actual_input_tokens for r in results if r.actual_input_tokens is not None)
        if tot_att > 0 and tot_unc == 0
        else None
    )
    agg_type: dict[str, dict[str, int]] = defaultdict(
        lambda: {"source_verified": 0, "auto_admitted": 0, "rejected": 0, "structural_excluded": 0, "unresolved": 0, "pending_review": 0},
    )
    for r in results:
        for tp, counts in r.by_type.items():
            for k, v in counts.items():
                agg_type[tp][k] += v

    return WorkspaceEmbeddingReport(
        executed=execute, workspace_id=workspace_id, model_id=cfg.model_id, region=cfg.region,
        documents=tuple(results), total_documents=len(results),
        ready_documents=sum(1 for r in results if r.readiness_status == "READY"),
        partial_documents=sum(1 for r in results if r.readiness_status == "PARTIAL"),
        not_ready_documents=sum(1 for r in results if r.readiness_status == "NOT_READY"),
        structurally_eligible_inputs=sum(r.structurally_eligible_count for r in results),
        excluded_inputs=sum(r.excluded_count for r in results),
        structural_exclusions_inputs=sum(r.structural_exclusions_count for r in results),
        genuine_unresolved_inputs=sum(r.genuine_unresolved_count for r in results),
        approved_inputs=sum(r.approved_count for r in results),
        source_verified_inputs=sum(r.source_verified_count for r in results),
        auto_admitted_inputs=sum(r.auto_admitted_count for r in results),
        rejected_inputs=sum(r.rejected_count for r in results),
        pending_review_inputs=sum(r.pending_review_count for r in results),
        deduplicated_inputs=sum(r.deduplicated_count for r in results),
        cache_hits=sum(r.cached_count for r in results),
        required_calls=sum(r.required_calls for r in results),
        calls_attempted=tot_att, retries=sum(r.retries for r in results),
        throttled_calls=sum(r.throttled_calls for r in results),
        uncertain_calls=tot_unc,
        estimated_tokens=sum(r.estimated_tokens for r in results),
        reserved_tokens=sum(r.reserved_tokens for r in results),
        actual_input_tokens=tot_act,
        confirmed_cost_usd=str(sum((Decimal(r.confirmed_cost_usd) for r in results), Decimal(0))),
        max_possible_cost_usd=str(sum((Decimal(r.max_possible_cost_usd) for r in results), Decimal(0))),
        by_type=dict(agg_type),
    )
