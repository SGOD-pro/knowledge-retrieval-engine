"""Pipeline node for deterministic structured aggregate queries."""

import hashlib
import logging
import re
import time
from typing import Any

from db.table_store import get_shared_table_store
from db.workspace_boundary_repo import get_workspace_boundary_repo
from schemas.models import RerankerMode
from services.retrieval.structured_query_service import (
    AmbiguousBindingError,
    IncompleteDataError,
    StorageFailureError,
    StructuredQueryResult,
    StructuredQueryService,
    UnresolvedFilterError,
    UnsupportedQueryError,
)
from services.telemetry import record_structured_aggregate

logger = logging.getLogger(__name__)


def _resolve_document_filename(
    workspace_id: str,
    document_id: str,
    document_version: str | None,
) -> str | None:
    """Resolve authoritative registered filename from workspace document metadata."""
    try:
        snap = get_workspace_boundary_repo().get_document_snapshot(workspace_id, document_id)
    except Exception:
        return None
    if snap is None or not getattr(snap, "source", None):
        return None
    snap_version = getattr(snap, "version", None)
    if not document_version or not snap_version or str(snap_version) != str(document_version):
        return None
    return str(snap.source)


def _merge_timings(
    existing_timings: dict[str, float],
    svc: StructuredQueryService,
    latency_ms: float,
) -> dict[str, float]:
    sub_timings = getattr(svc, "last_stage_timings", None) or {}
    return {**existing_timings, **sub_timings, "structured_aggregate_ms": latency_ms}


def build_structured_evidence_ref(
    result: StructuredQueryResult,
    workspace_id: str,
    document_filename: str | None = None,
) -> dict[str, Any]:
    """Build a verifiable structured-evidence reference containing typed predicates and row digest."""
    ref: dict[str, Any] = {
        "evidence_type": "structured_aggregate",
        "document_id": result.document_id,
        "document_version": result.document_version,
        "table_id": result.table_id,
        "operator": result.operator,
        "target_column": result.target_column,
        "predicate_columns": result.predicate_columns,
        "predicate_values": [str(v) for v in result.predicate_values],
        "selection_count": result.selection_count,
        "total_rows_in_table": result.total_rows_in_table,
        "selection_hash": result.selection_hash,
        "result_value": str(result.result_value) if result.result_value is not None else None,
        "secondary_value": str(result.secondary_value) if result.secondary_value is not None else None,
        "unit": result.unit,
        "schema_binding_confidence": result.schema_binding_confidence,
        "location_reference": f"{result.selection_count} row(s) from {result.table_id}",
        "strategy": "structured_table",
        "text": result.answer_text,
        "text_snippet": result.answer_text[:200],
    }
    if result.operator == "lookup":
        ref["row_ids"] = list(result.row_ids)
    if document_filename:
        ref["document_filename"] = document_filename
    return ref


def execute(state: dict[str, Any]) -> dict[str, Any]:
    t0 = time.perf_counter()
    workspace_id = state["workspace_id"]
    query = state["query"]
    document_ids = state.get("document_ids")

    store = get_shared_table_store()
    try:
        b_repo = get_workspace_boundary_repo()
    except Exception:
        b_repo = None
    svc = StructuredQueryService(store, boundary_repo=b_repo)
    existing_timings = state.get("stage_timings", {})

    try:
        result = svc.execute(query, workspace_id, document_ids=document_ids)
    except IncompleteDataError as e:
        latency_ms = (time.perf_counter() - t0) * 1000.0
        logger.error("structured_aggregate.incomplete_data table=%s manifest=%s", e.table_id, e.manifest)
        return {
            "final_answer": "NOT_FOUND",
            "executed_path": "structured_aggregate_incomplete",
            "status": "error",
            "terminal_state": "RETRIEVAL_INCOMPLETE",
            "error_code": "incomplete_data",
            "error": f"Table data is incomplete: {e}",
            "reranker_mode": RerankerMode.BYPASSED.value,
            "stage_timings": _merge_timings(existing_timings, svc, latency_ms),
        }
    except AmbiguousBindingError as e:
        latency_ms = (time.perf_counter() - t0) * 1000.0
        logger.warning("structured_aggregate.ambiguous_binding query='%s' error=%s", query[:60], e)
        q_low = query.lower()
        has_explicit_tabular = bool(
            re.search(r'\.(?:csv|xlsx?|tsv)\b', q_low)
            or re.search(r'\b(?:dataset|spreadsheet|table\b(?! \d)|tabular)\b', q_low)
        )
        if not has_explicit_tabular:
            logger.info("structured_aggregate.ambiguous_without_table — falling back to general retrieval")
            return {
                "executed_path": "structured_aggregate_fallback",
                "reranker_mode": RerankerMode.BYPASSED.value,
                "stage_timings": _merge_timings(existing_timings, svc, latency_ms),
            }
        return {
            "final_answer": f"Clarification needed: {e}",
            "executed_path": "structured_aggregate_ambiguous",
            "status": "clarification_needed",
            "terminal_state": "CLARIFICATION_REQUIRED",
            "error_code": "ambiguous_binding",
            "error": str(e),
            "reranker_mode": RerankerMode.BYPASSED.value,
            "stage_timings": _merge_timings(existing_timings, svc, latency_ms),
        }
    except StorageFailureError as e:
        latency_ms = (time.perf_counter() - t0) * 1000.0
        logger.error("structured_aggregate.storage_failure query='%s' error=%s", query[:60], e)
        return {
            "final_answer": "ERROR",
            "executed_path": "structured_aggregate_storage_failure",
            "status": "error",
            "terminal_state": "FAILED",
            "error_code": "storage_failure",
            "error": str(e),
            "reranker_mode": RerankerMode.BYPASSED.value,
            "stage_timings": _merge_timings(existing_timings, svc, latency_ms),
        }
    except UnresolvedFilterError as e:
        latency_ms = (time.perf_counter() - t0) * 1000.0
        q_low = query.lower()
        has_explicit_tabular = bool(
            re.search(r'\.(?:csv|xlsx?|tsv)\b', q_low)
            or re.search(r'\b(?:dataset|spreadsheet|table\b(?! \d)|tabular)\b', q_low)
        )
        if getattr(e, "was_truncated", False) or not has_explicit_tabular:
            logger.info(
                "structured_aggregate.truncated_filter table=%s filters=%s — falling back to general retrieval",
                e.table_id, e.filter_values
            )
            return {
                "executed_path": "structured_aggregate_fallback",
                "reranker_mode": RerankerMode.BYPASSED.value,
                "stage_timings": _merge_timings(existing_timings, svc, latency_ms),
            }
        logger.warning("structured_aggregate.unresolved_filter query='%s' error=%s", query[:60], e)
        return {
            "final_answer": "NOT_FOUND",
            "citations": [],
            "executed_path": "structured_aggregate_unresolved_filter",
            "status": "error",
            "terminal_state": "FAILED",
            "error_code": "unresolved_filter",
            "error": f"Required filter could not be resolved: {e}",
            "reranker_mode": RerankerMode.BYPASSED.value,
            "stage_timings": _merge_timings(existing_timings, svc, latency_ms),
        }
    except UnsupportedQueryError as e:
        latency_ms = (time.perf_counter() - t0) * 1000.0
        logger.info("structured_aggregate.unsupported query='%s' reason=%s", query[:60], e)
        return {
            "executed_path": "structured_aggregate_fallback",
            "reranker_mode": RerankerMode.BYPASSED.value,
            "stage_timings": _merge_timings(existing_timings, svc, latency_ms),
        }

    if result is None:
        latency_ms = (time.perf_counter() - t0) * 1000.0
        return {
            "executed_path": "structured_aggregate_fallback",
            "reranker_mode": RerankerMode.BYPASSED.value,
            "stage_timings": _merge_timings(existing_timings, svc, latency_ms),
        }

    latency_ms = (time.perf_counter() - t0) * 1000.0
    record_structured_aggregate()

    is_empty_non_count = (result.selection_count == 0 and result.operator != "count")
    is_refusal = (result.selection_count == 0)
    if is_refusal:
        citations = []
        retained_evidence_items = []
    else:
        doc_filename = _resolve_document_filename(
            workspace_id, result.document_id, result.document_version
        )
        citation = build_structured_evidence_ref(
            result, workspace_id, document_filename=doc_filename
        )
        from services.retrieval.evidence_contract import EvidenceItem
        structured_payload = {
            "table_id": result.table_id,
            "document_version": result.document_version,
            "operator": result.operator,
            "target_column": result.target_column,
            "selection_hash": result.selection_hash,
            "selection_count": result.selection_count,
            "result_value": str(result.result_value) if result.result_value is not None else None,
            "secondary_value": str(result.secondary_value) if result.secondary_value is not None else None,
        }
        provenance: dict[str, Any] = {"table_id": result.table_id, "row_indices": result.row_indices}
        if doc_filename:
            structured_payload["document_filename"] = doc_filename
            provenance["document_filename"] = doc_filename
        ev_item = EvidenceItem(
            evidence_id=f"table_{result.table_id}_{result.selection_hash}",
            workspace_id=workspace_id,
            document_id=result.document_id,
            document_version=result.document_version,
            source_type="table_row_set",
            locator={
                "table_id": result.table_id,
                "selection_hash": result.selection_hash,
                "row_ids": result.row_ids,
                "selection_count": result.selection_count,
                "total_rows_in_table": result.total_rows_in_table,
                "location_reference": citation["location_reference"],
            },
            text=result.answer_text,
            structured_payload=structured_payload,
            score=result.overall_confidence,
            strategy="structured_table",
            provenance=provenance,
            citation_payload=citation,
        )
        citations = [citation]
        retained_evidence_items = [ev_item]

    sub_timings = getattr(result, "stage_timings", None) or {}
    return {
        "final_answer": result.answer_text,
        "citations": citations,
        "retained_evidence_items": retained_evidence_items,
        "confidence_score": result.overall_confidence,
        "faithfulness": None,
        "citation_utilization_rate": None,
        "usage": {"input_tokens": 0, "output_tokens": 0},
        "execution_result": result,
        "executed_path": "structured_aggregate",
        "status": "success",
        "terminal_state": "NO_SUPPORT" if is_empty_non_count else "COMPLETE",
        "is_refusal": is_refusal,
        "retrieval_candidates": {"structured_rows": result.row_ids},
        "reranker_mode": RerankerMode.BYPASSED.value,
        "stage_timings": _merge_timings(existing_timings, svc, latency_ms),
    }
