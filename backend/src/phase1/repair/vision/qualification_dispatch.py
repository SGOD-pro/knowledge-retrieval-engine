"""Bounded, typed dispatcher for the pinned PDF qualification batch."""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from typing import Any

from aws.bedrock import BedrockClient, BedrockError, BedrockImage, BedrockModelName
from aws.payroll import BudgetExceeded, Scope, Usage, UsageLedger
from config import settings
from phase1.audit.pricing import calculate_token_cost_usd, lookup_rate
from phase1.repair.contracts import RepairPatch
from phase1.repair.dispatch import (
    _LedgerAdapter,
    _request_failure,
    estimate_image_tokens,
    reserve_image_tokens,
)
from phase1.repair.provider_responses import parse_repair_json
from phase1.repair.structure.layout import read_page_layout
from phase1.repair.verification import verify_source_patch
from phase1.repair.vision.eligibility import unreadable
from phase1.repair.vision.qualification import (
    BoundedRegion,
    QualificationCrop,
    QualificationPlan,
    QualificationRequest,
    RepairKind,
)
from phase1.repair.vision.rendering import CropRequest, inspect_pdf_pages, render_page_crops

_SCHEMAS: dict[RepairKind, tuple[str, str, str]] = {
    RepairKind.FORMULA: (
        "submit_formula_repair",
        "latex",
        "Transcribe the displayed equation crop into complete LaTeX display math. Return unreadable if illegible.",
    ),
    RepairKind.TABLE: (
        "submit_table_repair",
        "markdown",
        "Transcribe the table crop into GitHub-flavored Markdown preserving all headers, cells, and numbers. Return unreadable if illegible.",
    ),
    RepairKind.FIGURE: (
        "submit_figure_repair",
        "description",
        "Describe the figure in 2-3 plain-text sentences: type, visible labels, and trends. Only state legible values. Return unreadable if illegible.",
    ),
    RepairKind.OCR: (
        "submit_ocr_repair",
        "text",
        "Transcribe all legible text in the crop in reading order. Do not invent words. Return unreadable if illegible.",
    ),
}


def _tool_config(kind: RepairKind) -> tuple[str, str, dict[str, Any]]:
    tool_name, value_key, _ = _SCHEMAS[kind]
    cfg: dict[str, Any] = {
        "tools": [{
            "toolSpec": {
                "name": tool_name,
                "description": f"Submit {kind.value} repair.",
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {
                            "status": {"type": "string", "enum": ["repaired", "unreadable"]},
                            value_key: {"type": "string"},
                        },
                        "required": ["status", value_key],
                    },
                },
            },
        }],
        "toolChoice": {"tool": {"name": tool_name}},
    }
    return tool_name, value_key, cfg


@dataclass(frozen=True, slots=True)
class VerifiedCacheEntry:
    cache_key: str
    kind: str
    replacement: str
    source_version: str
    crop_sha256: str
    model: str
    prompt_version: str


class VerifiedRepairCache:
    """In-memory/JSON cache storing only independently accepted repair results."""

    def __init__(self, entries: dict[str, VerifiedCacheEntry] | None = None) -> None:
        self._entries: dict[str, VerifiedCacheEntry] = dict(entries or {})

    def get(self, cache_key: str) -> VerifiedCacheEntry | None:
        return self._entries.get(cache_key)

    def put_accepted(self, entry: VerifiedCacheEntry) -> None:
        self._entries[entry.cache_key] = entry

    def keys(self) -> frozenset[str]:
        return frozenset(self._entries)

    @classmethod
    def load(cls, path: Path) -> VerifiedRepairCache:
        if not path.exists():
            return cls()
        raw = json.loads(path.read_text(encoding="utf-8"))
        entries = {k: VerifiedCacheEntry(**v) for k, v in raw.items()}
        return cls(entries)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            k: {
                "cache_key": v.cache_key,
                "kind": v.kind,
                "replacement": v.replacement,
                "source_version": v.source_version,
                "crop_sha256": v.crop_sha256,
                "model": v.model,
                "prompt_version": v.prompt_version,
            }
            for k, v in self._entries.items()
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


@dataclass(frozen=True, slots=True)
class QualificationItemResult:
    target_ids: tuple[str, ...]
    kind: str
    page: int
    cache_key: str
    crop_sha256: str
    status: str  # "accepted" | "rejected" | "cached" | "failed" | "planned"
    replacement: str | None = None
    reason: str | None = None
    attempts: int = 0
    retries: int = 0
    latency_ms: float = 0.0
    reserved_input_tokens: int = 0
    reserved_output_tokens: int = 0
    estimated_input_tokens: int = 0
    actual_input_tokens: int | None = None
    actual_output_tokens: int | None = None
    cost_usd: str | None = None


@dataclass(frozen=True, slots=True)
class QualificationDocumentResult:
    pdf_name: str
    source_version: str
    items: tuple[QualificationItemResult, ...]
    accepted_count: int
    rejected_count: int
    cache_hits: int
    failed_count: int
    total_latency_ms: float
    reserved_input_tokens: int
    estimated_input_tokens: int
    actual_input_tokens: int | None
    actual_output_tokens: int | None
    cost_usd: str | None
    coverage_ratio: float


@dataclass(frozen=True, slots=True)
class QualificationBatchResult:
    executed: bool
    documents: dict[str, QualificationDocumentResult]
    total_requests: int
    total_attempts: int
    total_retries: int
    total_latency_ms: float
    reserved_input_tokens: int
    estimated_input_tokens: int
    actual_input_tokens: int | None
    actual_output_tokens: int | None
    total_cost_usd: str | None
    accepted_count: int
    total_targets: int


def load_qualification_manifest(manifest_path: Path) -> dict[str, QualificationPlan]:
    """Parse a pinned qualification batch manifest into typed QualificationPlans."""
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    plans: dict[str, QualificationPlan] = {}
    for pdf_name, entry in raw.get("plans", {}).items():
        reqs: list[QualificationRequest] = []
        for req in entry.get("requests", []):
            crops: list[QualificationCrop] = []
            for rc in req.get("regions", []):
                r = rc["region"]
                region = BoundedRegion(
                    target_id=str(r["target_id"]),
                    page=int(r["page"]),
                    bbox=tuple(float(v) for v in r["bbox"]),  # type: ignore[arg-type]
                    kind=RepairKind(r["kind"]),
                )
                crops.append(QualificationCrop(
                    region=region,
                    crop_sha256=str(rc["crop_sha256"]),
                    cache_key=str(rc["cache_key"]),
                    crop_width=int(rc["crop_width"]),
                    crop_height=int(rc["crop_height"]),
                    dpi=int(rc["dpi"]),
                ))
            reqs.append(QualificationRequest(
                regions=tuple(crops),
                estimated_input_tokens=int(req["estimated_input_tokens"]),
                max_output_tokens=int(req["max_output_tokens"]),
            ))
        plans[pdf_name] = QualificationPlan(
            source_version=str(entry["source_version"]),
            model=str(entry["model"]),
            prompt_version=str(entry["prompt_version"]),
            requests=tuple(reqs),
            duplicates_avoided=int(entry.get("duplicates_avoided", 0)),
            cache_hits=int(entry.get("cache_hits", 0)),
            deferred_ids=tuple(entry.get("deferred_ids", ())),
        )
    return plans


def _verify_crop_result(
    pdf_path: Path,
    crop: QualificationCrop,
    replacement: str,
    source_version: str,
    workspace_id: str,
    original_text: str = "",
    source_table_markdown: str | None = None,
) -> tuple[bool, str | None]:
    text = replacement.strip()
    if not text:
        return False, "empty_replacement"
    if unreadable(text):
        return False, "model_reported_unreadable"

    layout = read_page_layout(pdf_path, crop.region.page)
    independent_text = " ".join(item.text for row in layout.rows for item in row) if layout else ""
    patch_kind = {
        RepairKind.FORMULA: "formula",
        RepairKind.TABLE: "table",
        RepairKind.FIGURE: "paragraph",
        RepairKind.OCR: "missing_page" if not independent_text.strip() else "paragraph",
    }[crop.region.kind]

    patch = RepairPatch(
        target_id=crop.region.target_id,
        workspace_id=workspace_id,
        source_version=source_version,
        kind=patch_kind,
        replacement=text,
    )
    return verify_source_patch(
        patch,
        original_text or independent_text,
        expected_target_id=crop.region.target_id,
        expected_workspace_id=workspace_id,
        expected_source_version=source_version,
        independent_source_text=independent_text,
        source_table_markdown=source_table_markdown,
    )


def _validate_and_render_crop(pdf_path: Path, plan: QualificationPlan, crop: QualificationCrop) -> bytes:
    actual_source = sha256(pdf_path.read_bytes()).hexdigest()
    if actual_source != plan.source_version:
        raise ValueError(f"source_version_mismatch:{pdf_path.name}")
    pages = inspect_pdf_pages(pdf_path)
    page_info = pages.get(crop.region.page)
    if page_info is None:
        raise ValueError(f"missing_page:{crop.region.page}")
    images, _ = render_page_crops(
        pdf_path, crop.region.page, page_info,
        [CropRequest(crop.region.target_id, crop.region.bbox)], dpi=crop.dpi,
    )
    rendered = images.get(crop.region.target_id)
    if rendered is None or rendered.used_full_page:
        raise ValueError(f"crop_render_failed:{crop.region.target_id}")
    crop_hash = sha256(rendered.image_bytes).hexdigest()
    if crop_hash != crop.crop_sha256:
        raise ValueError(f"crop_hash_mismatch:{crop.region.target_id}")
    identity = f"{plan.source_version}\0{crop_hash}\0{crop.region.kind}\0{plan.model}\0{plan.prompt_version}"
    expected_key = sha256(identity.encode()).hexdigest()
    if expected_key != crop.cache_key:
        raise ValueError(f"cache_key_mismatch:{crop.region.target_id}")
    return rendered.image_bytes


def execute_qualification_batch(
    plans: dict[str, QualificationPlan],
    pdf_paths: dict[str, Path],
    *,
    execute: bool = False,
    cache: VerifiedRepairCache | None = None,
    bedrock_factory: Callable[[], BedrockClient] | None = None,
    ledger: UsageLedger | None = None,
    batch_budget: Usage | None = None,
    doc_budget: Usage | None = None,
    region: str = settings.AWS_REGION,
    workspace_id: str = "qualification",
    original_texts: dict[str, str] | None = None,
    source_tables: dict[str, str] | None = None,
) -> QualificationBatchResult:
    """Validate and optionally execute pinned qualification plans with bounded budgets."""
    active_cache = cache if cache is not None else VerifiedRepairCache()
    active_ledger = ledger if ledger is not None else UsageLedger()
    if batch_budget is not None:
        active_ledger.configure_global(batch_budget)

    rate_cache: dict[str, Any] = {}
    client = bedrock_factory() if (execute and bedrock_factory is not None) else (BedrockClient() if execute else None)

    doc_results: dict[str, QualificationDocumentResult] = {}
    total_attempts = 0
    total_retries = 0
    total_requests = 0

    for pdf_name, plan in plans.items():
        pdf_path = pdf_paths[pdf_name]
        effective_doc_budget = doc_budget or batch_budget
        if effective_doc_budget is not None:
            active_ledger.configure(Scope(workspace_id, pdf_name), effective_doc_budget)

        adapter = (
            _LedgerAdapter(
                client,
                region=region,
                workspace_id=workspace_id,
                job_id=pdf_name,
                ledger=active_ledger if effective_doc_budget is not None else None,
                dispatch_limit=max(1, sum(len(r.regions) for r in plan.requests) * 2),
                deadline=time.perf_counter() + 300.0,
            )
            if execute and client is not None
            else None
        )

        items: list[QualificationItemResult] = []
        for req in plan.requests:
            for crop in req.regions:
                total_requests += 1
                image_bytes = _validate_and_render_crop(pdf_path, plan, crop)
                tool_name, value_key, tool_cfg = _tool_config(crop.region.kind)
                _, _, system_prompt = _SCHEMAS[crop.region.kind]
                user_prompt = f"target:{crop.region.target_id}"
                schema_chars = len(json.dumps(tool_cfg))
                est_input = (
                    estimate_image_tokens(crop.crop_width, crop.crop_height)
                    + (len(user_prompt) + len(system_prompt) + schema_chars) // 4
                    + 32
                )
                res_input = (
                    reserve_image_tokens(crop.crop_width, crop.crop_height)
                    + len(user_prompt) + len(system_prompt) + schema_chars + 128
                )

                cached_entry = active_cache.get(crop.cache_key)
                if cached_entry is not None:
                    items.append(QualificationItemResult(
                        target_ids=crop.target_ids, kind=crop.region.kind.value, page=crop.region.page,
                        cache_key=crop.cache_key, crop_sha256=crop.crop_sha256, status="cached",
                        replacement=cached_entry.replacement, reserved_input_tokens=res_input,
                        reserved_output_tokens=req.max_output_tokens, estimated_input_tokens=est_input,
                    ))
                    continue

                if not execute or adapter is None:
                    items.append(QualificationItemResult(
                        target_ids=crop.target_ids, kind=crop.region.kind.value, page=crop.region.page,
                        cache_key=crop.cache_key, crop_sha256=crop.crop_sha256, status="planned",
                        reserved_input_tokens=res_input, reserved_output_tokens=req.max_output_tokens,
                        estimated_input_tokens=est_input,
                    ))
                    continue

                before_calls = len(adapter.calls)
                t0 = time.perf_counter()
                try:
                    reply = adapter.invoke(
                        model=BedrockModelName(plan.model),
                        repair_kind=crop.region.kind.value,
                        prompt=user_prompt,
                        system=system_prompt,
                        max_output_tokens=req.max_output_tokens,
                        image=BedrockImage.from_bytes(image_bytes),
                        tool_config=tool_cfg,
                        target_ids=crop.target_ids,
                    )
                    call_slice = adapter.calls[before_calls:]
                    attempts = len(call_slice)
                    retries = sum(1 for c in call_slice if c.retry)
                    total_attempts += attempts
                    total_retries += retries
                    latency_ms = (time.perf_counter() - t0) * 1000
                    in_tok = sum(c.input_tokens for c in call_slice) if all(c.input_tokens is not None for c in call_slice) else None
                    out_tok = sum(c.output_tokens for c in call_slice) if all(c.output_tokens is not None for c in call_slice) else None
                    rate = rate_cache.setdefault(plan.model, lookup_rate(plan.model, region))
                    cost = calculate_token_cost_usd(in_tok, out_tok, rate)

                    data, reason = parse_repair_json(reply.text, tool_use=reply.tool_use, expected_tool_name=tool_name)
                    if data is None:
                        items.append(QualificationItemResult(
                            target_ids=crop.target_ids, kind=crop.region.kind.value, page=crop.region.page,
                            cache_key=crop.cache_key, crop_sha256=crop.crop_sha256, status="rejected",
                            reason=reason or "malformed_response", attempts=attempts, retries=retries,
                            latency_ms=latency_ms, reserved_input_tokens=res_input,
                            reserved_output_tokens=req.max_output_tokens, estimated_input_tokens=est_input,
                            actual_input_tokens=in_tok, actual_output_tokens=out_tok,
                            cost_usd=str(cost) if cost is not None else None,
                        ))
                        continue

                    if data.get("status") == "unreadable":
                        items.append(QualificationItemResult(
                            target_ids=crop.target_ids, kind=crop.region.kind.value, page=crop.region.page,
                            cache_key=crop.cache_key, crop_sha256=crop.crop_sha256, status="rejected",
                            reason="model_reported_unreadable", attempts=attempts, retries=retries,
                            latency_ms=latency_ms, reserved_input_tokens=res_input,
                            reserved_output_tokens=req.max_output_tokens, estimated_input_tokens=est_input,
                            actual_input_tokens=in_tok, actual_output_tokens=out_tok,
                            cost_usd=str(cost) if cost is not None else None,
                        ))
                        continue

                    replacement = str(data.get(value_key, ""))
                    ok, verify_reason = _verify_crop_result(
                        pdf_path, crop, replacement, plan.source_version, workspace_id,
                        original_text=(original_texts or {}).get(crop.region.target_id, ""),
                        source_table_markdown=(source_tables or {}).get(crop.region.target_id),
                    )
                    if not ok:
                        adapter.mark_last_rejected(plan.model, crop.region.kind.value, crop.region.target_id)
                        items.append(QualificationItemResult(
                            target_ids=crop.target_ids, kind=crop.region.kind.value, page=crop.region.page,
                            cache_key=crop.cache_key, crop_sha256=crop.crop_sha256, status="rejected",
                            replacement=replacement, reason=verify_reason, attempts=attempts, retries=retries,
                            latency_ms=latency_ms, reserved_input_tokens=res_input,
                            reserved_output_tokens=req.max_output_tokens, estimated_input_tokens=est_input,
                            actual_input_tokens=in_tok, actual_output_tokens=out_tok,
                            cost_usd=str(cost) if cost is not None else None,
                        ))
                        continue

                    active_cache.put_accepted(VerifiedCacheEntry(
                        cache_key=crop.cache_key, kind=crop.region.kind.value, replacement=replacement,
                        source_version=plan.source_version, crop_sha256=crop.crop_sha256,
                        model=plan.model, prompt_version=plan.prompt_version,
                    ))
                    items.append(QualificationItemResult(
                        target_ids=crop.target_ids, kind=crop.region.kind.value, page=crop.region.page,
                        cache_key=crop.cache_key, crop_sha256=crop.crop_sha256, status="accepted",
                        replacement=replacement, attempts=attempts, retries=retries, latency_ms=latency_ms,
                        reserved_input_tokens=res_input, reserved_output_tokens=req.max_output_tokens,
                        estimated_input_tokens=est_input, actual_input_tokens=in_tok,
                        actual_output_tokens=out_tok, cost_usd=str(cost) if cost is not None else None,
                    ))
                except (BedrockError, BudgetExceeded, ValueError) as exc:
                    call_slice = adapter.calls[before_calls:]
                    total_attempts += len(call_slice)
                    total_retries += sum(1 for c in call_slice if c.retry)
                    items.append(QualificationItemResult(
                        target_ids=crop.target_ids, kind=crop.region.kind.value, page=crop.region.page,
                        cache_key=crop.cache_key, crop_sha256=crop.crop_sha256, status="failed",
                        reason=_request_failure(exc, "dispatch_failed"),
                        attempts=len(call_slice), retries=sum(1 for c in call_slice if c.retry),
                        latency_ms=(time.perf_counter() - t0) * 1000,
                        reserved_input_tokens=res_input, reserved_output_tokens=req.max_output_tokens,
                        estimated_input_tokens=est_input,
                    ))

        acc = sum(len(i.target_ids) for i in items if i.status in ("accepted", "cached"))
        tot = sum(len(i.target_ids) for i in items)
        doc_in = sum(i.actual_input_tokens for i in items if i.actual_input_tokens is not None) if items and any(i.actual_input_tokens is not None for i in items) else None
        doc_out = sum(i.actual_output_tokens for i in items if i.actual_output_tokens is not None) if items and any(i.actual_output_tokens is not None for i in items) else None
        doc_cost = sum((Decimal(i.cost_usd) for i in items if i.cost_usd is not None), Decimal(0))
        doc_results[pdf_name] = QualificationDocumentResult(
            pdf_name=pdf_name,
            source_version=plan.source_version,
            items=tuple(items),
            accepted_count=sum(1 for i in items if i.status == "accepted"),
            rejected_count=sum(1 for i in items if i.status == "rejected"),
            cache_hits=sum(1 for i in items if i.status == "cached"),
            failed_count=sum(1 for i in items if i.status == "failed"),
            total_latency_ms=sum(i.latency_ms for i in items),
            reserved_input_tokens=sum(i.reserved_input_tokens for i in items),
            estimated_input_tokens=sum(i.estimated_input_tokens for i in items),
            actual_input_tokens=doc_in,
            actual_output_tokens=doc_out,
            cost_usd=str(doc_cost) if any(i.cost_usd is not None for i in items) else None,
            coverage_ratio=(acc / tot) if tot else 0.0,
        )

    batch_in = sum(d.actual_input_tokens for d in doc_results.values() if d.actual_input_tokens is not None) if any(d.actual_input_tokens is not None for d in doc_results.values()) else None
    batch_out = sum(d.actual_output_tokens for d in doc_results.values() if d.actual_output_tokens is not None) if any(d.actual_output_tokens is not None for d in doc_results.values()) else None
    batch_cost = sum((Decimal(d.cost_usd) for d in doc_results.values() if d.cost_usd is not None), Decimal(0))
    return QualificationBatchResult(
        executed=execute,
        documents=doc_results,
        total_requests=total_requests,
        total_attempts=total_attempts,
        total_retries=total_retries,
        total_latency_ms=sum(d.total_latency_ms for d in doc_results.values()),
        reserved_input_tokens=sum(d.reserved_input_tokens for d in doc_results.values()),
        estimated_input_tokens=sum(d.estimated_input_tokens for d in doc_results.values()),
        actual_input_tokens=batch_in,
        actual_output_tokens=batch_out,
        total_cost_usd=str(batch_cost) if any(d.cost_usd is not None for d in doc_results.values()) else None,
        accepted_count=sum(
            len(i.target_ids) for d in doc_results.values() for i in d.items if i.status in ("accepted", "cached")
        ),
        total_targets=sum(len(i.target_ids) for d in doc_results.values() for i in d.items),
    )
