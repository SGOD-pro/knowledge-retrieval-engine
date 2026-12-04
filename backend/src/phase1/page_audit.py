"""Per-page physical PDF vs ODL extraction audit and repair scope selection."""

from dataclasses import dataclass
import re
from typing import Literal

__all__ = [
    "PageAuditRecord",
    "RepairScope",
    "ShortLineRun",
    "detect_short_line_runs",
    "select_page_scope",
]

RepairScope = Literal["healthy", "localized_crop", "full_page", "split_regions"]
_WORD_OR_OCR_TOKEN = re.compile(r"<[^>]+>|[^\s]+")


@dataclass(frozen=True, slots=True)
class ShortLineRun:
    page: int | None
    start_line: int  # 0-based inclusive
    end_line: int    # 0-based exclusive
    run_length: int


def detect_short_line_runs(
    active_lines: list[tuple[int, str]],
    line_pages: dict[int, int | None],
    *,
    min_run: int = 11,
) -> list[ShortLineRun]:
    """Detect runs of >=11 nonblank 1-2 word lines per page, resetting on page boundaries or prose."""
    runs: list[ShortLineRun] = []
    current_indices: list[int] = []
    current_page: int | None = None

    def flush() -> None:
        if len(current_indices) >= min_run:
            runs.append(ShortLineRun(
                page=current_page,
                start_line=current_indices[0],
                end_line=current_indices[-1] + 1,
                run_length=len(current_indices),
            ))
        current_indices.clear()

    for idx, raw in active_lines:
        stripped = raw.strip()
        if not stripped:
            continue
        pg = line_pages.get(idx)
        if current_indices and pg != current_page:
            flush()
        if stripped.startswith(("#", "!", "|", "`", "~", "-", "*")):
            flush()
            continue
        tokens = _WORD_OR_OCR_TOKEN.findall(stripped)
        if 1 <= len(tokens) <= 2:
            if not current_indices:
                current_page = pg
            current_indices.append(idx)
        else:
            flush()
    flush()
    return runs


@dataclass(frozen=True, slots=True)
class PageAuditRecord:
    page: int
    odl_block_count: int
    source_text_chars: int
    scope: RepairScope
    reasons: tuple[str, ...] = ()
    status: Literal["complete", "repaired", "partial", "unresolved"] = "complete"


def select_page_scope(
    *,
    page: int,
    odl_block_count: int,
    source_text_chars: int,
    has_localized_defects: bool,
    has_missing_page: bool,
    has_unclear_bounds: bool = False,
) -> PageAuditRecord:
    """Derive repair scope for a single physical page from source vs ODL evidence."""
    reasons: list[str] = []
    if has_missing_page or (odl_block_count == 0 and source_text_chars > 0):
        reasons.append("missing_page_in_odl")
        return PageAuditRecord(
            page=page,
            odl_block_count=odl_block_count,
            source_text_chars=source_text_chars,
            scope="full_page",
            reasons=tuple(reasons),
            status="partial",
        )
    if has_unclear_bounds:
        reasons.append("unclear_defect_bounds")
        return PageAuditRecord(
            page=page,
            odl_block_count=odl_block_count,
            source_text_chars=source_text_chars,
            scope="full_page",
            reasons=tuple(reasons),
            status="partial",
        )
    if has_localized_defects:
        reasons.append("localized_defects")
        return PageAuditRecord(
            page=page,
            odl_block_count=odl_block_count,
            source_text_chars=source_text_chars,
            scope="localized_crop",
            reasons=tuple(reasons),
            status="partial",
        )
    return PageAuditRecord(
        page=page,
        odl_block_count=odl_block_count,
        source_text_chars=source_text_chars,
        scope="healthy",
        reasons=(),
        status="complete",
    )
