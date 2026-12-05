"""Deterministic repair planning and atomic conflict resolution."""

from dataclasses import dataclass, field
from typing import Any

from phase1.deterministic_rules import RuleOutcome, RuleProposal, apply_r01_to_r14


@dataclass(frozen=True, slots=True)
class DeterministicRepairReport:
    range_edits: list[tuple[int, int, str]] = field(default_factory=list)
    block_updates: dict[str, dict[str, Any]] = field(default_factory=dict)
    retired_block_ids: set[str] = field(default_factory=set)
    resolved_target_ids: set[str] = field(default_factory=set)
    outcomes: tuple[RuleOutcome, ...] = ()


def resolve_proposals(proposals, *, reserved=()):
    """Commit a proposal only when all of its edits and block claims can be applied."""
    report = _resolve(proposals, reserved)
    return report.range_edits, report.resolved_target_ids, [
        outcome for outcome in report.outcomes if outcome.status == "rejected"
    ]


def _resolve(proposals, reserved):
    ordered = sorted(proposals, key=lambda p: (-p.priority, p.start_line, p.end_line, p.rule_id, p.target_id))
    occupied = set()
    claimed = set()
    range_edits = []
    block_updates = {}
    retired_ids = set()
    resolved = set()
    outcomes = []
    for proposal in ordered:
        edits = (*proposal.extra_edits, (proposal.start_line, proposal.end_line, proposal.replacement))
        positions = {line for start, end, _ in edits for line in range(start, end)}
        ids = proposal.block_updates.keys() | set(proposal.retired_ids)
        conflict = occupied.intersection(positions) or claimed.intersection(ids) or any(
            positions.intersection(lines) and target != proposal.target_id and (
                target is None or proposal.kind != "figure" or not lines <= positions
            )
            for target, lines in reserved
        )
        if conflict:
            outcomes.append(RuleOutcome(proposal.rule_id, proposal.target_id, "rejected", "conflict_overlap", proposal.page))
            continue
        occupied.update(positions)
        claimed.update(ids)
        range_edits.extend(edits)
        block_updates.update(proposal.block_updates)
        retired_ids.update(proposal.retired_ids)
        resolved.add(proposal.target_id)
        outcomes.append(RuleOutcome(proposal.rule_id, proposal.target_id, "accepted", proposal.reason, proposal.page))
    return DeterministicRepairReport(range_edits, block_updates, retired_ids, resolved, tuple(outcomes))


def run_deterministic_repair(lines, blocks, *, anchors=None, page_layout=None, local_tables=None,
                             damaged_regions=(), reserved=(), structural_proposals=(), page_texts=None):
    proposals = apply_r01_to_r14(
        lines, blocks, anchors=anchors or {}, page_layout=page_layout,
        local_tables=local_tables or {}, damaged_regions=damaged_regions, page_texts=page_texts or {},
    )
    return _resolve([*structural_proposals, *proposals], reserved)
