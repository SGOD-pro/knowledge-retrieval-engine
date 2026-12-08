"""Select bounded residual repair work in dispatch priority order."""

from dataclasses import dataclass, replace

from phase1.repair.contracts import (
    RepairIssue,
    _DamagedRegion,
    _Heading,
    _ImageAsset,
)
from phase1.repair.plan import FigureTargets, RepairChanges, RepairPlan
from phase1.repair.source import RepairSource


@dataclass(frozen=True, slots=True)
class PendingTargets:
    pending_headings: list[_Heading]
    pending_regions: list[_DamagedRegion]
    pending_source_figures: list[str]
    pending_assets: list[_ImageAsset]
    dispatch_limit: int


def select_pending_targets(
    source: RepairSource, plan: RepairPlan, figures_to_repair: FigureTargets, changes: RepairChanges,
    max_pending_tasks: int, deterministic_only: bool,
) -> PendingTargets:
    pending_headings = plan.headings
    pending_regions = plan.damaged_regions
    pending_source_figures = list(figures_to_repair.source_figures)
    pending_assets = list(figures_to_repair.images)
    dispatch_limit = max(0, max_pending_tasks)
    if not deterministic_only:
        pending_regions = []
        for reg in plan.damaged_regions:
            reason = None
            if source.source_pdf is None:
                reason = "source_pdf_required"
            elif reg.page not in source.physical_pages:
                reason = "ambiguous_or_missing_page"
            elif reg.kind == "table":
                grid = plan.local_table_candidates.get(reg.target_id)
                if grid is None:
                    reason = "insufficient_source_table_grid"
                elif reg.start_line < reg.end_line and not grid.matches_extraction(
                    "".join(source.lines[reg.start_line:reg.end_line])
                ):
                    reason = "table_source_span_unverified"
            if reason:
                changes.issues.append(RepairIssue(reg.kind, reg.start_line + 1 if reg.start_line < len(source.lines) else None,
                                          reg.page, reg.target_id, reason))
            else:
                pending_regions.append(reg)

        pending_regions, deferred_regions = pending_regions[:dispatch_limit], pending_regions[dispatch_limit:]
        remaining = dispatch_limit - len(pending_regions)
        pending_headings, deferred_headings = plan.headings[:remaining], plan.headings[remaining:]
        remaining -= len(pending_headings)
        pending_source_figures, deferred_figures = pending_source_figures[:remaining], pending_source_figures[remaining:]
        remaining -= len(pending_source_figures)
        pending_assets, deferred_assets = pending_assets[:remaining], pending_assets[remaining:]
        changes.issues.extend(RepairIssue(reg.kind, reg.start_line + 1 if reg.start_line < len(source.lines) else None,
                                  reg.page, reg.target_id, "pending_limit_exceeded") for reg in deferred_regions)
        changes.issues.extend(RepairIssue("heading", h.line, h.page, h.target_id, "pending_limit_exceeded")
                      for h in deferred_headings)
        changes.issues.extend(replace(issue, reason="pending_limit_exceeded")
                      for tid in deferred_figures for issue in figures_to_repair.source_figures[tid].issues)
        changes.issues.extend(replace(issue, reason="pending_limit_exceeded")
                      for asset in deferred_assets for issue in figures_to_repair.images[asset])

    return PendingTargets(
        pending_headings=pending_headings,
        pending_regions=pending_regions,
        pending_source_figures=pending_source_figures,
        pending_assets=pending_assets,
        dispatch_limit=dispatch_limit,
    )
