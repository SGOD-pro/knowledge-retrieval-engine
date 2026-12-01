#!/usr/bin/env python3
"""Mixed-corpus 180-question benchmark runner exercising the normal query API and persisting per-question evidence."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import httpx

SCRIPT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPT_DIR.parent
SRC_DIR = BACKEND_DIR / "src"
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(SRC_DIR))
sys.path.insert(0, str(BACKEND_DIR))

from config import settings
from db.workspace_boundary_repo import get_workspace_boundary_repo
from modules.query.query_repository import QueryRepository
from providers.bedrock_models import get_embedding_model, get_llm_model
from services.evaluation.mixed_180_evaluator import (
    SCORER_VERSION,
    grade_180_record,
    load_engine_requests,
    resolve_180_locators,
    validate_180_dataset,
)
from services.retrieval.bm25_retriever import invalidate_chunk_cache


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def _json_safe(obj: Any) -> Any:
    """Convert sets and model objects into deterministic JSON-serializable structures."""
    if isinstance(obj, set):
        return sorted(_json_safe(v) for v in obj)
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if hasattr(obj, "model_dump"):
        return _json_safe(obj.model_dump())
    if hasattr(obj, "to_dict"):
        return _json_safe(obj.to_dict())
    return obj


def replay_saved_180_results(
    results_path: Path,
    benchmark_path: Path,
) -> list[dict[str, Any]]:
    """Regrade saved mixed_180_results.json offline without workspace reads or provider calls."""
    records = json.loads(results_path.read_text(encoding="utf-8"))
    bench_data = json.loads(benchmark_path.read_text(encoding="utf-8"))
    bench_by_id = {q["id"]: q for q in bench_data["questions"]}
    replayed: list[dict[str, Any]] = []
    for rec in records:
        qid = rec["id"]
        b_item = bench_by_id[qid]
        raw_res = rec.get("resolved_evidence")
        if isinstance(raw_res, dict):
            resolved = dict(raw_res)
            for set_key in ("resolved_chunk_ids", "resolved_documents", "structured_documents"):
                if set_key in resolved and resolved[set_key] is not None:
                    resolved[set_key] = set(resolved[set_key])
            if isinstance(resolved.get("per_doc_chunk_ids"), dict):
                resolved["per_doc_chunk_ids"] = {
                    str(k): set(v or []) for k, v in resolved["per_doc_chunk_ids"].items()
                }
        else:
            resolved = {
                "unscorable_reasons": rec.get("unscorable_reasons") or [],
                "scorable": rec.get("scorable", True),
            }
        replayed.append(grade_180_record(b_item, rec, resolved))
    return replayed


def _git_head_sha() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(ROOT_DIR), text=True).strip()
    except Exception:
        return "unknown"


def _git_working_tree_status() -> dict[str, Any]:
    head_sha = _git_head_sha()
    try:
        status_out = subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=str(ROOT_DIR), text=True
        ).strip()
        diff_summary = subprocess.check_output(
            ["git", "diff", "--stat"], cwd=str(ROOT_DIR), text=True
        ).strip()
        lines = [line.strip() for line in status_out.splitlines() if line.strip()]
        is_dirty = len(lines) > 0
        fingerprint_raw = f"{head_sha}\n{status_out}\n{diff_summary}"
        fingerprint = hashlib.sha256(fingerprint_raw.encode("utf-8")).hexdigest()
        return {
            "head_sha": head_sha,
            "is_dirty": is_dirty,
            "uncommitted_files_count": len(lines),
            "uncommitted_files": [l[3:] if len(l) > 3 else l for l in lines],
            "fingerprint": fingerprint,
        }
    except Exception:
        return {
            "head_sha": head_sha,
            "is_dirty": True,
            "uncommitted_files_count": 0,
            "uncommitted_files": [],
            "fingerprint": "unknown",
        }


def get_reranker_policy() -> str:
    """Return effective configured reranker provider, model, and fallback policy."""
    if os.environ.get("RERANKER_POLICY"):
        return os.environ["RERANKER_POLICY"]

    bedrock_enabled = (
        os.environ.get("BEDROCK_RERANKER_ENABLED", "").lower() in ("true", "1")
        or getattr(settings, "BEDROCK_RERANKER_ENABLED", False)
        or os.environ.get("RERANKER_PROVIDER") == "bedrock"
        or getattr(settings, "RERANKER_PROVIDER", "") == "bedrock"
    )
    if bedrock_enabled:
        model = getattr(settings, "BEDROCK_RERANKER_MODEL", "amazon.rerank-v1:0")
        region = getattr(settings, "BEDROCK_RERANKER_REGION", "us-west-2")
        return f"bedrock:{model}:{region} (fallback: lexical_bm25_plus)"

    if os.environ.get("RERANKER_PROVIDER") in ("lexical", "bm25", "bm25plus") or getattr(settings, "RERANKER_PROVIDER", "") in ("lexical", "bm25", "bm25plus"):
        return "lexical_bm25_plus"

    model = getattr(settings, "BEDROCK_RERANKER_MODEL", "amazon.rerank-v1:0")
    region = getattr(settings, "BEDROCK_RERANKER_REGION", "us-west-2")
    return f"bedrock:{model}:{region} (fallback: lexical_bm25_plus)"


def _classify_failure(grade: dict[str, Any], http_error: str | None) -> str | None:
    if http_error:
        return "infrastructure_failure"
    if not grade.get("scorable"):
        return "ingestion_failure"
    if grade.get("grounded_correct"):
        return None
    reason = str(grade.get("reason") or "")
    if reason in ("unexpected_refusal", "citation_locator_mismatch", "refusal_with_citations"):
        return "retrieval_miss"
    return "answer_failure"


def _default_query_caller(base_url: str | None, headers: dict[str, str]):
    if base_url:
        client = httpx.Client(base_url=base_url, timeout=90.0)

        def _call(payload: dict[str, Any]) -> dict[str, Any]:
            r = client.post("/api/v1/query", json=payload, headers=headers)
            r.raise_for_status()
            return r.json()

        return _call, client.close

    from fastapi.testclient import TestClient
    import main as app_main

    tc = TestClient(app_main.app)

    def _call_tc(payload: dict[str, Any]) -> dict[str, Any]:
        r = tc.post("/api/v1/query", json=payload, headers=headers)
        r.raise_for_status()
        return r.json()

    return _call_tc, tc.close


def run_mixed_180(
    *,
    workspace_id: str,
    shuffle_seed: int | None = None,
    limit: int | None = None,
    question_ids: list[str] | None = None,
    staged_dir: Path | None = None,
    base_url: str | None = None,
    auth_token: str = "test_token_alice",
    output_dir: Path | None = None,
    baseline_commit_sha: str | None = None,
    query_caller=None,
) -> dict[str, Any]:
    q_only_p = ROOT_DIR / "data" / "kre_questions_only_180.json"
    bench_p = ROOT_DIR / "data" / "kre_benchmark_180.json"
    docs_p = ROOT_DIR / "data" / "kre_shuffled_documents.json"

    val_summary = validate_180_dataset(q_only_p, bench_p, docs_p, staged_dir=staged_dir)
    engine_reqs = load_engine_requests(q_only_p)
    bench_by_id = {q["id"]: q for q in json.loads(bench_p.read_text(encoding="utf-8"))["questions"]}

    if question_ids:
        normalized_qids = {
            qid if qid.startswith("KRE180-") else f"KRE180-{qid}"
            for qid in question_ids
        }
        req_by_id = {r["id"]: r for r in engine_reqs}
        ordered_reqs = []
        for qid in question_ids:
            norm_id = qid if qid.startswith("KRE180-") else f"KRE180-{qid}"
            if norm_id in req_by_id and req_by_id[norm_id] not in ordered_reqs:
                ordered_reqs.append(req_by_id[norm_id])
            elif qid in req_by_id and req_by_id[qid] not in ordered_reqs:
                ordered_reqs.append(req_by_id[qid])
        engine_reqs = ordered_reqs if ordered_reqs else [r for r in engine_reqs if r["id"] in normalized_qids]

    test_suite_sha256 = _file_sha256(bench_p)
    questions_only_sha256 = _file_sha256(q_only_p)
    corpus_manifest_sha256 = _file_sha256(docs_p)
    git_status = _git_working_tree_status()
    effective_head = git_status["head_sha"]
    effective_baseline_commit = baseline_commit_sha or effective_head

    if shuffle_seed is not None:
        random.Random(shuffle_seed).shuffle(engine_reqs)
    if limit:
        engine_reqs = engine_reqs[:limit]

    invalidate_chunk_cache()
    b_repo = get_workspace_boundary_repo()
    snaps = {s.source: s for s in b_repo.list_document_snapshots(workspace_id)}
    chunks = QueryRepository().get_all_chunks(workspace_id=workspace_id)

    # Resolve required locators before paid query calls
    precheck_by_id: dict[str, dict[str, Any]] = {}
    for req_item in engine_reqs:
        qid = req_item["id"]
        b_item = bench_by_id[qid]
        precheck_by_id[qid] = resolve_180_locators(b_item.get("expected_sources") or [], chunks, snaps)

    closer = None
    if query_caller is None:
        headers = {"Authorization": f"Bearer {auth_token}"}
        query_caller, closer = _default_query_caller(base_url, headers)

    results: list[dict[str, Any]] = []
    try:
        for req_item in engine_reqs:
            qid = req_item["id"]
            b_item = bench_by_id[qid]
            resolved = precheck_by_id[qid]
            exp_state = b_item.get("expected_state", "COMPLETE")

            if resolved.get("unscorable_reasons") and exp_state in ("COMPLETE", "PARTIAL"):
                grade = grade_180_record(b_item, {"answer": "", "citations": []}, resolved)
                grade["latency_ms"] = 0.0
                grade["executed_path"] = None
                grade["skipped_paid_query"] = True
                grade["failure_category"] = "ingestion_failure"
                grade["answer"] = ""
                grade["citations"] = []
                grade["resolved_evidence"] = _json_safe(resolved)
                grade["synthesis_calls"] = 0
                grade["token_usage"] = {"input_tokens": 0, "output_tokens": 0}
                grade["retrieval_candidates"] = None
                results.append(grade)
                continue

            # Verify that gold fields never reach the runtime query API
            disallowed_gold_keys = {"expected_sources", "preferred_answer", "expected_state", "locator", "ground_truth", "gold"}
            leaked_in_req = set(req_item.keys()) & disallowed_gold_keys
            if leaked_in_req:
                raise ValueError(f"Gold fields leaked into request item: {leaked_in_req}")

            # Send ONLY question text and normal query parameters to the runtime
            payload = {
                "query": req_item["question"],
                "workspace_id": workspace_id,
                "cache": False,
                "benchmark_mode": True,
            }
            leaked_in_payload = set(payload.keys()) & disallowed_gold_keys
            if leaked_in_payload:
                raise ValueError(f"Gold fields leaked into query payload: {leaked_in_payload}")
            t0 = time.perf_counter()
            http_error: str | None = None
            resp: dict[str, Any] = {}
            try:
                resp = query_caller(payload)
            except Exception as exc:
                http_error = f"{type(exc).__name__}: {exc}"
            ms = round((time.perf_counter() - t0) * 1000.0, 2)

            if http_error:
                grade = {
                    "id": qid,
                    "expected_state": exp_state,
                    "scorable": True,
                    "unscorable_reasons": [],
                    "answer_correct": False,
                    "grounded_correct": False,
                    "reason": f"infrastructure_error:{http_error}",
                }
            else:
                grade = grade_180_record(b_item, resp, resolved)

            grade["latency_ms"] = ms
            grade["executed_path"] = resp.get("executed_path")
            grade["skipped_paid_query"] = False
            grade["failure_category"] = _classify_failure(grade, http_error)
            grade["answer"] = resp.get("answer")
            grade["citations"] = [
                _json_safe(c)
                for c in (resp.get("citations") or [])
                if isinstance(c, dict)
            ]
            if resp.get("cited_evidence") is not None:
                grade["cited_evidence"] = _json_safe(resp.get("cited_evidence"))
            if resp.get("cited_chunks"):
                grade["cited_chunks"] = _json_safe(resp.get("cited_chunks"))
            elif resp.get("retained_evidence_items"):
                grade["retained_evidence_items"] = _json_safe(resp.get("retained_evidence_items"))
            grade["resolved_evidence"] = _json_safe(resolved)
            grade["retrieval_candidates"] = resp.get("retrieval_candidates")
            grade["reranked_chunk_ids"] = resp.get("reranked_chunk_ids")
            grade["pre_rerank_chunk_ids"] = resp.get("pre_rerank_chunk_ids")
            grade["synthesis_calls"] = resp.get("synthesis_calls", resp.get("generation_calls", 0))
            grade["token_usage"] = resp.get("token_usage") or resp.get("usage") or {"input_tokens": 0, "output_tokens": 0}
            results.append(grade)
    finally:
        if closer is not None:
            closer()

    scorable = [r for r in results if r["scorable"]]
    counts = {
        "infrastructure_failures": sum(1 for r in results if r.get("failure_category") == "infrastructure_failure"),
        "ingestion_failures": sum(1 for r in results if r.get("failure_category") == "ingestion_failure"),
        "retrieval_misses": sum(1 for r in results if r.get("failure_category") == "retrieval_miss"),
        "answer_failures": sum(1 for r in results if r.get("failure_category") == "answer_failure"),
    }

    overall_acc = round(sum(1 for r in scorable if r["grounded_correct"]) / max(1, len(scorable)), 4)
    ans_text_acc = round(sum(1 for r in scorable if r["answer_correct"]) / max(1, len(scorable)), 4)
    grounded_acc = overall_acc
    refusal_subset = [r for r in results if r.get("expected_state") == "NO_SUPPORT"]
    refusal_acc = (
        round(
            sum(1 for r in refusal_subset if r.get("answer_correct", False))
            / max(1, len(refusal_subset)),
            4,
        )
        if refusal_subset
        else 1.0
    )

    # Compute retrieval metrics from recorded evidence where available
    import math

    recalls: list[float] = []
    precisions: list[float] = []
    mrrs: list[float] = []
    ndcgs: list[float] = []

    for r in scorable:
        cands = r.get("retrieval_candidates")
        reranked_ids = r.get("reranked_chunk_ids")
        pre_rerank_ids = r.get("pre_rerank_chunk_ids")

        telemetry_present = False
        cand_ids: list[str] = []

        if isinstance(reranked_ids, list) and reranked_ids:
            cand_ids = [str(c) for c in reranked_ids]
            telemetry_present = True
        elif isinstance(cands, list):
            cand_ids = [c if isinstance(c, str) else str(c.get("chunk_id", "")) for c in cands]
            telemetry_present = True
        elif isinstance(cands, dict) and cands:
            telemetry_present = True
            for k in ("ranked_chunk_ids", "reranked", "pre_rerank", "rrf", "vector", "bm25", "structured_rows"):
                if k in cands and isinstance(cands[k], list):
                    cand_ids = [str(x) for x in cands[k]]
                    break
        elif isinstance(pre_rerank_ids, list) and pre_rerank_ids:
            cand_ids = [str(c) for c in pre_rerank_ids]
            telemetry_present = True
        elif isinstance(cands, list) and len(cands) == 0:
            cand_ids = []
            telemetry_present = True
        elif isinstance(cands, dict) and "ranked_chunk_ids" in cands:
            cand_ids = [str(x) for x in cands.get("ranked_chunk_ids", [])]
            telemetry_present = True

        if telemetry_present:
            resolved_for_q = precheck_by_id.get(r["id"], {})
            target_ids = set(resolved_for_q.get("resolved_chunk_ids") or [])
            if target_ids:
                if cand_ids:
                    top5 = cand_ids[:5]
                    top3 = cand_ids[:3]
                    recalls.append(1.0 if any(cid in target_ids for cid in top5) else 0.0)
                    precisions.append(sum(1 for cid in top3 if cid in target_ids) / 3.0)
                    mrr_val = 0.0
                    for rank, cid in enumerate(top5, 1):
                        if cid in target_ids:
                            mrr_val = 1.0 / rank
                            break
                    mrrs.append(mrr_val)
                    dcg = sum(1.0 / math.log2(rank + 1) for rank, cid in enumerate(top5, 1) if cid in target_ids)
                    ndcgs.append(min(1.0, dcg / 1.0))
                else:
                    recalls.append(0.0)
                    precisions.append(0.0)
                    mrrs.append(0.0)
                    ndcgs.append(0.0)

    measured_questions_count = len(recalls)
    grounded_recall_5 = round(sum(recalls) / len(recalls), 4) if recalls else "unmeasured"
    precision_3 = round(sum(precisions) / len(precisions), 4) if precisions else "unmeasured"
    mrr_5 = round(sum(mrrs) / len(mrrs), 4) if mrrs else "unmeasured"
    ndcg_5 = round(sum(ndcgs) / len(ndcgs), 4) if ndcgs else "unmeasured"

    total_synthesis_calls = sum(r.get("synthesis_calls", 0) for r in results)
    total_input_tokens = sum(r.get("token_usage", {}).get("input_tokens", 0) for r in results)
    total_output_tokens = sum(r.get("token_usage", {}).get("output_tokens", 0) for r in results)
    total_tokens = sum(
        r.get("token_usage", {}).get("total_tokens", r.get("token_usage", {}).get("input_tokens", 0) + r.get("token_usage", {}).get("output_tokens", 0))
        for r in results
    )

    llm_active_count = sum(
        1
        for r in results
        if not r.get("skipped_paid_query", False)
        and (r.get("synthesis_calls", 0) > 0 or r.get("token_usage", {}).get("output_tokens", 0) > 0)
    )
    llm_activation_rate = round(llm_active_count / max(1, len(results)), 4)

    summary = {
        # Baseline reference and comparator requirement fields
        "commit_sha": effective_head,
        "baseline_commit_sha": effective_baseline_commit,
        "test_suite_sha256": test_suite_sha256,
        "questions_only_sha256": questions_only_sha256,
        "corpus_manifest_sha256": corpus_manifest_sha256,
        "workspace_id": workspace_id,
        "runner_version": "2.4.0",
        "scorer_version": SCORER_VERSION,
        "embedding_model": get_embedding_model(),
        "llm_model": get_llm_model(),
        "reranker_policy": get_reranker_policy(),
        "cache_mode": "bypass_exact_and_semantic",
        "benchmark_type": "mixed_180",
        # Test Suite metadata
        "test_suite_name": "kre_benchmark_180",
        "shuffle_seed": shuffle_seed,
        "total": len(results),
        "scorable": len(scorable),
        "unscorable": len(results) - len(scorable),
        "measured_questions_count": measured_questions_count,
        "total_synthesis_calls": total_synthesis_calls,
        "total_input_tokens": total_input_tokens,
        "total_output_tokens": total_output_tokens,
        "total_tokens": total_tokens,
        # Accuracy & nested metrics for benchmark_comparator
        "answer_accuracy": ans_text_acc,
        "grounded_accuracy": grounded_acc,
        "metrics": {
            "overall_accuracy": overall_acc,
            "answer_text_accuracy": ans_text_acc,
            "grounded_accuracy": grounded_acc,
            "refusal_accuracy": refusal_acc,
            "grounded_recall_at_5": grounded_recall_5,
            "precision_at_3": precision_3,
            "mrr_at_5": mrr_5,
            "ndcg_at_5": ndcg_5,
            "measured_questions_count": measured_questions_count,
            "llm_activation_rate": llm_activation_rate,
        },
        # Effective runtime settings
        "runtime_settings": {
            "workspace_repo_backend": os.getenv("KRE_WORKSPACE_REPO_BACKEND")
            or getattr(settings, "WORKSPACE_REPO_BACKEND", "dynamodb"),
            "table_store_backend": os.getenv("KRE_TABLE_STORE_BACKEND")
            or getattr(settings, "TABLE_STORE_BACKEND", "dynamodb"),
            "reranker_provider": os.getenv("RERANKER_PROVIDER")
            or getattr(settings, "RERANKER_PROVIDER", "bm25plus"),
            "okf_enabled": os.getenv("OKF_ENABLED", "").lower() in ("true", "1")
            or getattr(settings, "OKF_ENABLED", False),
            "graph_enabled": os.getenv("GRAPH_ENABLED", "").lower() in ("true", "1")
            or getattr(settings, "GRAPH_ENABLED", False),
            "laya_enabled": os.getenv("LAYA_ENABLED", "").lower() in ("true", "1")
            or getattr(settings, "LAYA_ENABLED", False),
        },
        # Working tree fingerprint
        "dirty_working_tree": {
            "is_dirty": git_status["is_dirty"],
            "uncommitted_files_count": git_status["uncommitted_files_count"],
            "uncommitted_files": git_status["uncommitted_files"],
            "fingerprint": git_status["fingerprint"],
        },
        "failure_breakdown": counts,
        "validation": val_summary,
    }

    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_dir = output_dir or (BACKEND_DIR / "reports" / summary["commit_sha"] / ts)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (out_dir / "mixed_180_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    summary["output_dir"] = str(out_dir)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run mixed-corpus 180-question benchmark.")
    parser.add_argument("--workspace-id", required=True)
    parser.add_argument("--shuffle-seed", type=int, default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument(
        "--question-id",
        action="append",
        default=None,
        help="Specific question ID(s) to execute (repeatable, e.g. --question-id Q109 --question-id Q053)",
    )
    parser.add_argument("--staged-dir", default=None)
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--auth-token", default="test_token_alice")
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--baseline-commit-sha", default=None)
    args = parser.parse_args()

    summary = run_mixed_180(
        workspace_id=args.workspace_id,
        shuffle_seed=args.shuffle_seed,
        limit=args.limit,
        question_ids=args.question_id,
        staged_dir=Path(args.staged_dir) if args.staged_dir else None,
        base_url=args.base_url,
        auth_token=args.auth_token,
        output_dir=Path(args.output_dir) if args.output_dir else None,
        baseline_commit_sha=args.baseline_commit_sha,
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
