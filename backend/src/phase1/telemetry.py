"""Phase One telemetry, stage timings, usage breakdown, and Decimal cost reporting."""

from dataclasses import asdict, dataclass, field
from decimal import Decimal
import json
from typing import Any

from phase1.pricing import (
    RATE_CARD_DATE,
    VISION_PRICING_ASSUMPTION,
    calculate_token_cost_usd,
    lookup_rate,
)

__all__ = [
    "CallRecord",
    "JobTelemetry",
    "StageTimings",
    "UsageBreakdown",
]


@dataclass(frozen=True, slots=True)
class StageTimings:
    upload_ms: float = 0.0
    odl_ms: float = 0.0
    detection_ms: float = 0.0
    rendering_ms: float = 0.0
    model_calls_ms: float = 0.0
    verification_ms: float = 0.0
    publish_ms: float = 0.0
    total_wall_ms: float = 0.0

    @property
    def end_to_end_ms(self) -> float:
        return self.upload_ms + self.odl_ms + self.total_wall_ms


@dataclass(frozen=True, slots=True)
class CallRecord:
    model_id: str
    repair_kind: str
    status: str  # "success" | "failed" | "retried" | "uncertain"
    input_tokens: int | None
    output_tokens: int | None
    rejected_patch: bool = False
    target_ids: tuple[str, ...] = ()
    latency_ms: float | None = None


@dataclass(frozen=True, slots=True)
class UsageBreakdown:
    model_id: str
    repair_kind: str
    calls_attempted: int
    calls_successful: int
    calls_failed: int
    calls_retried: int
    calls_uncertain: int
    rejected_patch_calls: int
    input_tokens: int | None
    output_tokens: int | None
    total_tokens: int | None
    cost_usd: str | None  # Decimal string or None when unknown/uncertain


@dataclass(frozen=True, slots=True)
class JobTelemetry:
    job_id: str
    document_id: str
    source_version: str | None
    region: str
    stubbed: bool
    timings: StageTimings
    peak_rss_bytes: int | None
    peak_rss_scope: str
    peak_temp_disk_bytes: int
    pages_rendered: int
    crops_sent: int
    calls_attempted: int
    calls_successful: int
    calls_failed: int
    calls_retried: int
    calls_uncertain: int
    usage_by_model_and_kind: tuple[UsageBreakdown, ...]
    repair_model_cost_usd: str | None
    odl_cost_usd: str | None = None
    storage_cost_usd: str | None = None
    rate_card_date: str = RATE_CARD_DATE
    vision_pricing_assumption: str = VISION_PRICING_ASSUMPTION
    notes: tuple[str, ...] = field(default_factory=tuple)
    call_records: tuple[CallRecord, ...] = ()

    @classmethod
    def from_calls(
        cls,
        *,
        job_id: str,
        document_id: str,
        source_version: str | None,
        region: str,
        stubbed: bool,
        timings: StageTimings,
        peak_rss_bytes: int | None,
        peak_rss_scope: str,
        peak_temp_disk_bytes: int,
        pages_rendered: int,
        crops_sent: int,
        calls: list[CallRecord],
        odl_cost_usd: Decimal | None = None,
        storage_cost_usd: Decimal | None = None,
    ) -> "JobTelemetry":
        grouped: dict[tuple[str, str], list[CallRecord]] = {}
        for rec in calls:
            grouped.setdefault((rec.model_id, rec.repair_kind), []).append(rec)

        breakdowns: list[UsageBreakdown] = []
        total_repair_cost: Decimal | None = Decimal("0")
        any_uncertain_cost = False

        for (model_id, kind), recs in sorted(grouped.items()):
            attempted = len(recs)
            successful = sum(1 for r in recs if r.status == "success")
            failed = sum(1 for r in recs if r.status == "failed")
            retried = sum(1 for r in recs if r.status == "retried")
            uncertain = sum(1 for r in recs if r.status == "uncertain")
            rejected = sum(1 for r in recs if r.rejected_patch)

            # Include billable usage from rejected patches when provider reports it.
            # Never report missing/uncertain usage as zero.
            has_missing_usage = any(
                r.input_tokens is None or r.output_tokens is None
                for r in recs
                if r.status in ("success", "uncertain") or r.rejected_patch
            )
            if has_missing_usage or uncertain > 0:
                in_tok: int | None = None
                out_tok: int | None = None
                tot_tok: int | None = None
                cost_str: str | None = None
                any_uncertain_cost = True
            else:
                in_tok = sum(r.input_tokens for r in recs if r.input_tokens is not None)
                out_tok = sum(r.output_tokens for r in recs if r.output_tokens is not None)
                tot_tok = in_tok + out_tok
                rate = lookup_rate(model_id, region)
                cost = calculate_token_cost_usd(in_tok, out_tok, rate)
                if cost is None:
                    cost_str = None
                    any_uncertain_cost = True
                else:
                    cost_str = f"{cost:.8f}"
                    if total_repair_cost is not None:
                        total_repair_cost += cost

            breakdowns.append(UsageBreakdown(
                model_id=model_id,
                repair_kind=kind,
                calls_attempted=attempted,
                calls_successful=successful,
                calls_failed=failed,
                calls_retried=retried,
                calls_uncertain=uncertain,
                rejected_patch_calls=rejected,
                input_tokens=in_tok,
                output_tokens=out_tok,
                total_tokens=tot_tok,
                cost_usd=cost_str,
            ))

        if not calls:
            repair_cost_str: str | None = "0.00000000"
        elif any_uncertain_cost or total_repair_cost is None:
            repair_cost_str = None
        else:
            repair_cost_str = f"{total_repair_cost:.8f}"

        return cls(
            job_id=job_id,
            document_id=document_id,
            source_version=source_version,
            region=region,
            stubbed=stubbed,
            timings=timings,
            peak_rss_bytes=peak_rss_bytes,
            peak_rss_scope=peak_rss_scope,
            peak_temp_disk_bytes=peak_temp_disk_bytes,
            pages_rendered=pages_rendered,
            crops_sent=crops_sent,
            calls_attempted=len(calls),
            calls_successful=sum(1 for r in calls if r.status == "success"),
            calls_failed=sum(1 for r in calls if r.status == "failed"),
            calls_retried=sum(1 for r in calls if r.status == "retried"),
            calls_uncertain=sum(1 for r in calls if r.status == "uncertain"),
            usage_by_model_and_kind=tuple(breakdowns),
            repair_model_cost_usd=repair_cost_str,
            odl_cost_usd=f"{odl_cost_usd:.8f}" if odl_cost_usd is not None else None,
            storage_cost_usd=f"{storage_cost_usd:.8f}" if storage_cost_usd is not None else None,
            call_records=tuple(calls),
        )

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["timings"]["end_to_end_ms"] = self.timings.end_to_end_ms
        return data

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)

    def format_summary(self) -> str:
        mode = "OFFLINE/STUBBED" if self.stubbed else "LIVE"
        rss_mb = f"{self.peak_rss_bytes / (1024 * 1024):.2f} MiB" if self.peak_rss_bytes is not None else "unknown"
        temp_kb = f"{self.peak_temp_disk_bytes / 1024:.1f} KiB"
        repair_cost = f"${self.repair_model_cost_usd}" if self.repair_model_cost_usd is not None else "unknown"
        odl_cost = f"${self.odl_cost_usd}" if self.odl_cost_usd is not None else "unknown"
        storage_cost = f"${self.storage_cost_usd}" if self.storage_cost_usd is not None else "unknown"
        lines = [
            f"Phase 1 Report [{mode}] job={self.job_id} doc={self.document_id} version={self.source_version or 'n/a'}",
            (
                f"  End to end={self.timings.end_to_end_ms:.2f}ms; repair wall={self.timings.total_wall_ms:.2f}ms "
                f"(upload={self.timings.upload_ms:.2f}, odl={self.timings.odl_ms:.2f}, "
                f"detect={self.timings.detection_ms:.2f}, render={self.timings.rendering_ms:.2f}, "
                f"model={self.timings.model_calls_ms:.2f}, verify={self.timings.verification_ms:.2f}, "
                f"publish={self.timings.publish_ms:.2f})"
            ),
            f"  Memory: peak_rss={rss_mb} ({self.peak_rss_scope}), peak_temp_disk={temp_kb}",
            f"  Rendering: pages_rendered={self.pages_rendered}, crops_sent={self.crops_sent}",
            (
                f"  Calls: attempted={self.calls_attempted}, ok={self.calls_successful}, "
                f"failed={self.calls_failed}, retried={self.calls_retried}, uncertain={self.calls_uncertain}"
            ),
            f"  Cost (rate_card={self.rate_card_date}, region={self.region}): repair={repair_cost}, odl={odl_cost}, storage={storage_cost}",
        ]
        for b in self.usage_by_model_and_kind:
            tok_str = f"in={b.input_tokens}, out={b.output_tokens}, total={b.total_tokens}" if b.total_tokens is not None else "tokens=unknown"
            c_str = f"${b.cost_usd}" if b.cost_usd is not None else "unknown"
            lines.append(
                f"    - {b.model_id} [{b.repair_kind}]: calls={b.calls_attempted} (rejected={b.rejected_patch_calls}), {tok_str}, cost={c_str}"
            )
        if all(b.total_tokens is not None for b in self.usage_by_model_and_kind):
            inputs = sum(b.input_tokens or 0 for b in self.usage_by_model_and_kind)
            outputs = sum(b.output_tokens or 0 for b in self.usage_by_model_and_kind)
            lines.append(f"  Tokens: input={inputs}, output={outputs}, total={inputs + outputs}")
        return "\n".join(lines)
