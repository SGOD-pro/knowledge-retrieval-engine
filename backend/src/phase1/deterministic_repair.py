"""Deterministic-first repair engine with conflict resolution and audit outcomes."""

from dataclasses import dataclass, field
from typing import Any

from phase1.deterministic_rules import RuleOutcome, RuleProposal, apply_r01_to_r14

__all__ = [
    "DeterministicRepairReport",
    "resolve_proposals",
    "run_deterministic_repair",
]


@dataclass(frozen=True, slots=True)
class DeterministicRepairReport:
    range_edits: list[tuple[int, int, str]] = field(default_factory=list)
    block_updates: dict[str, dict[str, Any]] = field(default_factory=dict)
    retired_block_ids: set[str] = field(default_factory=set)
    resolved_target_ids: set[str] = field(default_factory=set)
    outcomes: tuple[RuleOutcome, ...] = ()


def resolve_proposals(
    proposals: list[RuleProposal],
) -> tuple[list[tuple[int, int, str]], set[str], list[RuleOutcome]]:
    """Resolve overlapping proposals deterministically by priority, line span, and rule ID."""
    ordered = sorted(
        proposals,
        key=lambda p: (-p.priority, p.start_line, p.end_line, p.rule_id, p.target_id),
    )
    accepted_spans: list[tuple[int, int]] = []
    range_edits: list[tuple[int, int, str]] = []
    resolved_targets: set[str] = set()
    conflict_outcomes: list[RuleOutcome] = []

    for prop in ordered:
        overlaps = any(
            not (prop.end_line <= s or prop.start_line >= e)
            for s, e in accepted_spans
        )
        if overlaps:
            conflict_outcomes.append(
                RuleOutcome(prop.rule_id, prop.target_id, "rejected", "conflict_overlap", prop.page)
            )
            continue
        accepted_spans.append((prop.start_line, prop.end_line))
        range_edits.append((prop.start_line, prop.end_line, prop.replacement))
        resolved_targets.add(prop.target_id)

    return range_edits, resolved_targets, conflict_outcomes


def run_deterministic_repair(
    lines: list[str],
    blocks: list[dict[str, Any]],
    *,
    local_tables: dict[str, Any] | None = None,
    damaged_regions: list[Any] | None = None,
) -> DeterministicRepairReport:
    """Execute R01-R14, resolve conflicts, and return verified edits and audit outcomes."""
    proposals, block_updates, retired_ids, outcomes = apply_r01_to_r14(
        lines,
        blocks,
        local_tables=local_tables,
        damaged_regions=damaged_regions,
    )
    range_edits, resolved_targets, conflict_outcomes = resolve_proposals(proposals)
    return DeterministicRepairReport(
        range_edits=range_edits,
        block_updates=block_updates,
        retired_block_ids=retired_ids,
        resolved_target_ids=resolved_targets,
        outcomes=tuple([*outcomes, *conflict_outcomes]),
    )
