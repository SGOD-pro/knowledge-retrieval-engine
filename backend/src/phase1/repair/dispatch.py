"""Bedrock dispatch, per-attempt accounting, and job limits."""
import json
import logging
import math
import time
from collections.abc import Callable, Sequence
from dataclasses import replace
from functools import partial
from threading import Lock
from typing import Any

from aws.bedrock import (
    BedrockClient,
    BedrockError,
    BedrockImage,
    BedrockModelName,
    BedrockResponse,
    BedrockThrottled,
    BedrockToolUseError,
    reported_tokens,
)
from aws.payroll import BudgetExceeded, Pricing, Scope, UsageLedger
from phase1.audit.pricing import lookup_rate
from phase1.audit.telemetry import CallRecord

logger = logging.getLogger("phase1.pdf_repair")

_DEFAULT_IMAGE_ESTIMATE_TOKENS = 1500
_DEFAULT_IMAGE_RESERVE_TOKENS = 3000


def estimate_image_tokens(width: int | None, height: int | None) -> int:
    """Heuristic vision token estimate from crop pixels; not a guaranteed upper bound."""
    if width is None or height is None or width <= 0 or height <= 0:
        return _DEFAULT_IMAGE_ESTIMATE_TOKENS
    return max(128, math.ceil((width * height) / 768) + 64)


def reserve_image_tokens(width: int | None, height: int | None) -> int:
    """Conservative upper-bound image token reservation until provider usage qualifies heuristics."""
    return _DEFAULT_IMAGE_RESERVE_TOKENS


class _DispatchDeferred(BedrockError):
    pass


def _request_failure(error: Exception, fallback: str) -> str:
    if isinstance(error, _DispatchDeferred):
        return str(error)
    if isinstance(error, BedrockThrottled):
        return "bedrock_throttled"
    return "budget_exceeded" if isinstance(error, BudgetExceeded) else fallback


class _LedgerAdapter:
    """Thread-safe wrapper around BedrockClient + optional UsageLedger + CallRecord collection."""

    def __init__(
        self,
        bedrock: BedrockClient,
        *,
        region: str,
        workspace_id: str,
        job_id: str,
        ledger: UsageLedger | None,
        dispatch_limit: int,
        deadline: float,
    ) -> None:
        self._bedrock = bedrock
        self._region = region
        self._scope = Scope(workspace_id, job_id)
        self._ledger = ledger
        self._lock = Lock()
        self._remaining_attempts = dispatch_limit
        self._deadline = deadline
        self.calls: list[CallRecord] = []
        self.target_reasons: dict[str, str] = {}

    def record_reason(self, target_ids: tuple[str, ...], reason: str) -> None:
        with self._lock:
            self.target_reasons.update(dict.fromkeys(target_ids, reason))

    def invoke(
        self,
        *,
        model: BedrockModelName,
        repair_kind: str,
        prompt: str,
        system: str,
        max_output_tokens: int,
        image: BedrockImage | None = None,
        images: Sequence[BedrockImage] | None = None,
        tool_config: dict[str, Any] | None = None,
        target_ids: tuple[str, ...] = (),
    ) -> BedrockResponse:
        attempt = partial(
            self._invoke_once, model=model, repair_kind=repair_kind, prompt=prompt, system=system,
            max_output_tokens=max_output_tokens, image=image, images=images, target_ids=target_ids,
        )
        try:
            return attempt(tool_config=tool_config)
        except BedrockToolUseError:
            if tool_config is None:
                raise
            logger.warning("pdf_repair.retry_text_json model=%s kind=%s targets=%d", model.value, repair_kind, len(target_ids))
            # Each attempt needs its own reservation and usage record, including failed tool calls.
            return attempt(tool_config=None, fallback=True)

    def _invoke_once(
        self,
        *,
        model: BedrockModelName,
        repair_kind: str,
        prompt: str,
        system: str,
        max_output_tokens: int,
        image: BedrockImage | None,
        images: Sequence[BedrockImage] | None = None,
        tool_config: dict[str, Any] | None,
        target_ids: tuple[str, ...],
        fallback: bool = False,
    ) -> BedrockResponse:
        resolved_images = [image] if image is not None else list(images or ())

        def before_attempt(index: int) -> Callable[[object, bool], None]:
            ticket = None
            pricing = None
            image_requests = len(resolved_images)
            with self._lock:
                if time.perf_counter() >= self._deadline:
                    raise _DispatchDeferred("job_deadline_exceeded")
                if self._remaining_attempts == 0:
                    raise _DispatchDeferred("pending_limit_exceeded")
                if self._ledger is not None:
                    rate = lookup_rate(model.value, self._region)
                    if rate is None:
                        raise BudgetExceeded(f"Unknown rate for model={model.value} region={self._region}")
                    pricing = Pricing(rate.input_per_million, rate.output_per_million)
                    schema_chars = len(json.dumps(tool_config)) if tool_config is not None else 0
                    image_reserve = sum(reserve_image_tokens(img.width, img.height) for img in resolved_images)
                    bound = len(prompt) + len(system) + schema_chars + 128 + image_reserve
                    ticket = self._ledger._reserve(self._scope, pricing.usage(
                        bound, max_output_tokens, image_requests=image_requests,
                    ))
                self._remaining_attempts -= 1
            started = time.perf_counter()

            def finish(response: object, failed: bool) -> None:
                latency_ms = (time.perf_counter() - started) * 1000
                in_tok, out_tok = reported_tokens(response)
                metered = in_tok is not None and out_tok is not None
                if self._ledger is not None and ticket is not None and pricing is not None:
                    actual = pricing.usage(in_tok, out_tok, image_requests=image_requests) if (
                        in_tok is not None and out_tok is not None
                    ) else None
                    self._ledger._settle(self._scope, ticket, actual)
                with self._lock:
                    self.calls.append(CallRecord(
                        model_id=model.value, repair_kind=repair_kind,
                        status="failed" if failed else "success" if metered else "uncertain",
                        input_tokens=in_tok, output_tokens=out_tok, target_ids=target_ids,
                        latency_ms=latency_ms, retry=fallback or index > 0,
                    ))

            return finish

        invoke_image_kwargs: dict[str, Any] = (
            {"images": resolved_images} if len(resolved_images) > 1
            else {"image": resolved_images[0]} if len(resolved_images) == 1
            else {}
        )
        reply = self._bedrock.invoke(
            model, prompt, system=system, max_output_tokens=max_output_tokens,
            tool_config=tool_config, before_attempt=before_attempt, **invoke_image_kwargs,
        )
        if tool_config is not None and reply.stop_reason == "malformed_tool_use":
            raise BedrockToolUseError("Bedrock returned a malformed tool use stop reason")
        return reply

    def mark_last_rejected(self, model_id: str, repair_kind: str, target_id: str) -> None:
        with self._lock:
            for idx in range(len(self.calls) - 1, -1, -1):
                rec = self.calls[idx]
                if rec.model_id == model_id and rec.repair_kind == repair_kind and target_id in rec.target_ids:
                    self.calls[idx] = replace(rec, rejected_patch=True)
                    break
