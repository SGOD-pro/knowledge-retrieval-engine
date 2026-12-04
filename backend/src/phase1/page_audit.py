"""Per-page physical PDF vs ODL extraction audit and repair scope selection."""

from dataclasses import dataclass
from typing import Literal

__all__ = [
    "PageAuditRecord",
    "RepairScope",
    "select_page_scope",
]

RepairScope = Literal["healthy", "localized_crop", "full_page", "split_regions"]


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
