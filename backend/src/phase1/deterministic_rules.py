"""Rule families R01-R14 for deterministic-first PDF repair."""

from collections import Counter
from dataclasses import dataclass
from html import unescape
import re
from typing import Any, Literal

__all__ = [
    "RuleOutcome",
    "RuleProposal",
    "apply_r01_to_r14",
]

_ATX_HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
_NUMBERED_HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(\d+)\.[ \t]+(\S.*)$")
_CAPTION_LINE = re.compile(r"^(?:fig(?:ure|\.)|table)\s+\d+\s*[:.]", re.I)
_BULLET_LINE = re.compile(r"^ {0,3}([-*+•])[ \t]+(\S.*)$")
_FOOTNOTE_LINE = re.compile(r"^(?:[*†‡§]\s*\S|Copyright\b|Provided proper attribution\b|©)", re.I)
_TICK_RUN = re.compile(r"^(?:-?\d+(?:\.\d+)?(?:\s+-?\d+(?:\.\d+)?){3,})$")
_ALGO_HEADER = re.compile(r"^Algorithm\s+\d+\b", re.I)
_HTML_ENTITY = re.compile(r"&(?:amp|lt|gt|quot|nbsp);")
_LIGATURES = str.maketrans({
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
})
_TERMINAL_PUNCT = re.compile(r"[.!?:;\"')\]\u201d]$")


@dataclass(frozen=True, slots=True)
class RuleProposal:
    rule_id: str
    target_id: str
    kind: str
    start_line: int
    end_line: int
    replacement: str
    page: int | None = None
    reason: str = ""
    priority: int = 50
    block_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class RuleOutcome:
    rule_id: str
    target_id: str
    status: Literal["accepted", "rejected", "unresolved"]
    reason: str | None = None
    page: int | None = None


def _is_fenced_map(lines: list[str]) -> list[bool]:
    fenced = [False] * len(lines)
    in_fence = False
    for idx, line in enumerate(lines):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            fenced[idx] = True
            continue
        fenced[idx] = in_fence
    return fenced


def _cell_has_text(cell: Any) -> bool:
    if isinstance(cell, dict):
        val = cell.get("text", cell.get("content", ""))
    else:
        val = cell
    return bool(str(val).strip()) if val is not None else False


def _detect_repeated_headers_footers(blocks: list[dict[str, Any]]) -> set[str]:
    """R09: Identify short text lines repeated across >= 3 distinct pages."""
    pages_by_text: dict[str, set[int]] = {}
    for blk in blocks:
        page = blk.get("page")
        content = blk.get("content")
        if not isinstance(page, int) or not isinstance(content, str):
            continue
        norm = " ".join(content.split())
        if 3 <= len(norm) <= 80:
            pages_by_text.setdefault(norm, set()).add(page)
    return {text for text, pages in pages_by_text.items() if len(pages) >= 3}


def apply_r01_to_r14(
    lines: list[str],
    blocks: list[dict[str, Any]],
    *,
    local_tables: dict[str, Any] | None = None,
    damaged_regions: list[Any] | None = None,
) -> tuple[list[RuleProposal], dict[str, dict[str, Any]], set[str], list[RuleOutcome]]:
    """Run deterministic rules R01-R14 and return proposals, block updates, retired IDs, and outcomes."""
    proposals: list[RuleProposal] = []
    block_updates: dict[str, dict[str, Any]] = {}
    retired_ids: set[str] = set()
    outcomes: list[RuleOutcome] = []
    fenced = _is_fenced_map(lines)

    # R09: Repeated running headers/footers
    repeated_hf = _detect_repeated_headers_footers(blocks)
    for blk in blocks:
        content = blk.get("content")
        if isinstance(content, str) and " ".join(content.split()) in repeated_hf:
            bid = str(blk.get("id"))
            if blk.get("type") in {"paragraph", "heading"} and len(content.strip()) <= 80:
                block_updates.setdefault(bid, {})["running_header_footer"] = True
                outcomes.append(RuleOutcome("R09", bid, "accepted", "repeated_header_footer", blk.get("page")))

    # R07 & R08: Figure grids classified as tables & tick/axis labels
    for idx, blk in enumerate(blocks):
        if blk.get("type") == "table":
            rows = blk.get("rows") or ()
            headers = blk.get("headers") or ()
            has_content = any(_cell_has_text(c) for r in rows if isinstance(r, (list, tuple)) for c in r) or any(
                _cell_has_text(h) for h in headers
            )
            if rows and not has_content:
                bid = str(blk.get("id"))
                block_updates.setdefault(bid, {}).update({
                    "exclusion_reason": "visual_grid_not_table",
                    "visual_classification": "figure_grid",
                })
                outcomes.append(RuleOutcome("R07", bid, "accepted", "empty_visual_grid_reclassified", blk.get("page")))
        content = blk.get("content")
        if isinstance(content, str) and _TICK_RUN.match(" ".join(content.split())):
            bid = str(blk.get("id"))
            if blk.get("type") in {"heading", "paragraph", "caption"}:
                block_updates.setdefault(bid, {})["figure_axis_ticks"] = True
                outcomes.append(RuleOutcome("R08", bid, "accepted", "axis_ticks_attached", blk.get("page")))

    # R10: Source-backed table reconstruction
    if local_tables and damaged_regions:
        for reg in damaged_regions:
            if reg.target_id in local_tables:
                md = local_tables[reg.target_id].markdown()
                proposals.append(RuleProposal(
                    rule_id="R10",
                    target_id=reg.target_id,
                    kind="table",
                    start_line=reg.start_line,
                    end_line=reg.end_line,
                    replacement=md + "\n",
                    page=reg.page,
                    reason="source_word_positions_table",
                    priority=90,
                ))
                outcomes.append(RuleOutcome("R10", reg.target_id, "accepted", "source_table_reconstructed", reg.page))

    # Line-level deterministic rules: R01, R02, R05, R11, R12, R13, R14
    seen_ai_desc: set[str] = set()
    numbered_run: list[tuple[int, int, str]] = []

    def flush_numbered_run() -> None:
        if len(numbered_run) >= 3:
            nums = [n for _, n, _ in numbered_run]
            if nums == list(range(nums[0], nums[0] + len(nums))):
                for line_idx, num, body in numbered_run:
                    proposals.append(RuleProposal(
                        rule_id="R01",
                        target_id=f"line-{line_idx + 1}",
                        kind="list_item",
                        start_line=line_idx,
                        end_line=line_idx + 1,
                        replacement=f"- {num}. {body}\n",
                        reason="broken_numbered_list_heading",
                        priority=80,
                    ))
                    outcomes.append(RuleOutcome("R01", f"line-{line_idx + 1}", "accepted", "numbered_heading_to_list"))
        numbered_run.clear()

    for idx, raw in enumerate(lines):
        if fenced[idx]:
            flush_numbered_run()
            continue
        stripped = raw.rstrip("\r\n")

        # R14: Deduplicate consecutive identical AI-generated figure descriptions
        if stripped.startswith("> **Image description (AI-generated):**"):
            norm_desc = " ".join(stripped.split())
            prev_non_empty = next((lines[j].strip() for j in range(idx - 1, -1, -1) if lines[j].strip()), "")
            if prev_non_empty.startswith("> **Image description (AI-generated):**") and norm_desc in seen_ai_desc:
                proposals.append(RuleProposal(
                    rule_id="R14",
                    target_id=f"line-{idx + 1}",
                    kind="figure_dedup",
                    start_line=idx,
                    end_line=idx + 1,
                    replacement="",
                    reason="duplicate_figure_description",
                    priority=75,
                ))
                outcomes.append(RuleOutcome("R14", f"line-{idx + 1}", "accepted", "dedup_figure_description"))
                continue
            seen_ai_desc.add(norm_desc)
            continue

        # R01: Broken numbered list disguised as headings
        num_match = _NUMBERED_HEADING.match(stripped)
        if num_match:
            numbered_run.append((idx, int(num_match.group(2)), num_match.group(3)))
            continue
        elif stripped.strip():
            flush_numbered_run()

        # R02: Heading misclassified over a Figure/Table caption
        h_match = _ATX_HEADING.match(stripped)
        if h_match and _CAPTION_LINE.match(h_match.group(2)):
            proposals.append(RuleProposal(
                rule_id="R02",
                target_id=f"line-{idx + 1}",
                kind="caption",
                start_line=idx,
                end_line=idx + 1,
                replacement=f"{h_match.group(2).strip()}\n",
                reason="caption_demoted_from_heading",
                priority=75,
            ))
            outcomes.append(RuleOutcome("R02", f"line-{idx + 1}", "accepted", "caption_demoted"))
            continue

        # R05: False bullet on Figure/Table caption
        b_match = _BULLET_LINE.match(stripped)
        if b_match and _CAPTION_LINE.match(b_match.group(2)):
            proposals.append(RuleProposal(
                rule_id="R05",
                target_id=f"line-{idx + 1}",
                kind="caption",
                start_line=idx,
                end_line=idx + 1,
                replacement=f"{b_match.group(2).strip()}\n",
                reason="false_bullet_on_caption",
                priority=70,
            ))
            outcomes.append(RuleOutcome("R05", f"line-{idx + 1}", "accepted", "false_bullet_removed"))
            continue

        # R13: Algorithm header normalization (ensure clean spacing, no merge)
        if _ALGO_HEADER.match(stripped.strip()):
            outcomes.append(RuleOutcome("R13", f"line-{idx + 1}", "accepted", "algorithm_boundary_preserved"))

        # R12 & R11: Safe ligature & HTML entity normalization (outside fences)
        updated = stripped.translate(_LIGATURES)
        if _HTML_ENTITY.search(updated) and not updated.lstrip().startswith("<"):
            updated = unescape(updated)
        if updated != stripped:
            rule = "R12" if stripped.translate(_LIGATURES) != stripped else "R11"
            proposals.append(RuleProposal(
                rule_id=rule,
                target_id=f"line-{idx + 1}",
                kind="normalization",
                start_line=idx,
                end_line=idx + 1,
                replacement=updated + "\n",
                reason="safe_glyph_or_entity_normalization",
                priority=40,
            ))
            outcomes.append(RuleOutcome(rule, f"line-{idx + 1}", "accepted", "normalized"))

    flush_numbered_run()

    # R03, R04, R06: Paragraph continuity (same-page & cross-page) with footnote/boundary guards
    for idx in range(len(blocks) - 1):
        curr = blocks[idx]
        nxt = blocks[idx + 1]
        if curr.get("type") != "paragraph" or nxt.get("type") != "paragraph":
            continue
        c_text = (curr.get("content") or "").strip()
        n_text = (nxt.get("content") or "").strip()
        if not c_text or not n_text:
            continue
        if _FOOTNOTE_LINE.match(c_text) or _FOOTNOTE_LINE.match(n_text):
            outcomes.append(RuleOutcome("R06", str(curr.get("id")), "accepted", "footnote_kept_separate", curr.get("page")))
            continue
        if _TERMINAL_PUNCT.search(c_text):
            continue
        c_page = curr.get("page")
        n_page = nxt.get("page")
        if c_page == n_page and isinstance(c_page, int):
            # R03: Only record continuity candidate when x-origin indicates same column
            c_box = curr.get("bbox") or ()
            n_box = nxt.get("bbox") or ()
            if len(c_box) == 4 and len(n_box) == 4 and abs(c_box[0] - n_box[0]) <= 25 and n_text[0].islower():
                outcomes.append(RuleOutcome("R03", str(curr.get("id")), "accepted", "same_column_continuation_verified", c_page))
        elif isinstance(c_page, int) and n_page == c_page + 1 and n_text[0].islower():
            outcomes.append(RuleOutcome("R04", str(curr.get("id")), "accepted", "cross_page_continuation_verified", c_page))

    return proposals, block_updates, retired_ids, outcomes
