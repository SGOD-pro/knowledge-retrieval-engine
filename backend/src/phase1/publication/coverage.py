"""Shared publication states for structured source evidence."""

import re
from unicodedata import category

from phase1.publication import DESCRIPTION_LABEL, FIGURE_TYPES
from phase1.repair.vision.eligibility import unreadable


def _cell_text(cell):
    if isinstance(cell, dict):
        val = cell.get("text", cell.get("content", ""))
    else:
        val = cell
    return str(val).strip() if val is not None else ""


def _has_meaningful_table_content(block):
    for row in block.get("rows") or ():
        if isinstance(row, dict):
            if any(_cell_text(cell) or (
                isinstance(cell, dict) and any(_cell_text(child) for child in cell.get("kids", ()))
            ) for cell in row.get("cells", ())):
                return True
        elif isinstance(row, (list, tuple)) and any(_cell_text(cell) for cell in row):
            return True
    for cell in block.get("headers") or ():
        if _cell_text(cell):
            return True
    return False


def verified_visual_description(record, block, source_version, source_sha256):
    verification = record.get("verification")
    return (source_sha256 is not None and isinstance(verification, dict)
            and verification.get("kind") == "source_transcription"
            and all(isinstance(verification.get(key), str) and re.fullmatch(r"[0-9a-f]{64}", verification[key])
                    for key in ("pdf_sha256", "crop_sha256"))
            and verification["pdf_sha256"] == source_sha256
            and record.get("source_version") == source_version
            and record.get("crop_sha256") == verification["crop_sha256"]
            and bool(block.get("bbox")) and list(block["bbox"]) == verification.get("bbox"))


def source_text_issue(block):
    if block.get("formula_provenance") == "source_positioned_glyphs":
        return "formula_structure_unverified"
    content = block.get("content")
    if isinstance(content, str) and any(char == "\ufffd" or category(char) == "Co" for char in content):
        return "undecodable_source_glyphs"
    return None


def classify_block(block, figures, source_version, *, attach_description=False, source_sha256=None):
    kind = block.get("type")
    content = block.get("content")
    has_text = isinstance(content, str) and bool(content.strip())
    if block.get("exclusion_reason"):
        return "excluded", block["exclusion_reason"]
    if reason := block.get("structural_unresolved_reason"):
        return "unresolved", reason
    if reason := source_text_issue(block):
        return "unresolved", reason
    if block.get("figure_axis_ticks"):
        return "excluded", "figure_axis_ticks"
    if block.get("running_header_footer"):
        return "excluded", "running_header_footer"
    if kind == "list":
        return ("container", None) if block.get("child_ids") else ("unresolved", "list_children_unavailable")
    if kind in FIGURE_TYPES:
        if attach_description:
            block.pop("description", None)
            if has_text and content.startswith(DESCRIPTION_LABEL):
                block.pop("content")
        if block.get("unverified_tick_glyphs"):
            return "unresolved", "axis_tick_glyphs_need_visual_verification"
        if (
            block.get("figure_provenance") == "source_layout" and block.get("page")
            and block.get("bbox") and block.get("caption") and block.get("source_fragments")
            and block.get("source_labels") and not block.get("figure_description_required")
            and block.get("source_version", source_version) == source_version
        ):
            return "evidence", None
        figure_id = str(block.get("figure_id", block["id"]))
        accepted = figures.get(figure_id)
        unverified_description = False
        if accepted:
            description = accepted.get("description")
            if (
                accepted.get("figure_id") == figure_id and block["page"] is not None
                and block["page"] == accepted.get("page")
                and source_version == accepted.get("source_version", source_version)
                and isinstance(description, str) and description.strip() and not unreadable(description)
            ):
                if attach_description:
                    if verified_visual_description(accepted, block, source_version, source_sha256):
                        block["description"] = description
                        block["description_provenance"] = "source_transcription"
                        block["description_verification"] = accepted["verification"]
                        return "evidence", None
                    block["description_provenance"] = "generated_unverified"
                    unverified_description = True
                else:
                    return "evidence", None
        if isinstance(block.get("alt_text"), str) and block["alt_text"].strip() and not unreadable(block["alt_text"]):
            return "evidence", None
        return "unresolved", "visual_description_unverified" if unverified_description else "figure_description_missing_or_unbound"
    if kind == "table":
        if (
            block.get("header_source") == "empty"
            and not block.get("headers")
            and not block.get("rows")
            and block.get("row_count") == 0
        ):
            return "excluded", "empty_workbook_sheet"
        if not block.get("rows") and not (block.get("headers") and block.get("row_count") == 0):
            return "unresolved", "table_grid_missing"
        if block.get("rows") and not _has_meaningful_table_content(block):
            rows = block.get("rows") or ()
            bbox = block.get("bbox")
            if (
                len(rows) == 1
                and isinstance(rows[0], dict)
                and len(rows[0].get("cells") or ()) == 1
                and isinstance(bbox, (list, tuple))
                and len(bbox) == 4
                and 0 < (bbox[2] - bbox[0]) <= 14.0
                and 0 < (bbox[3] - bbox[1]) <= 14.0
                and bbox[0] >= 400.0
            ):
                return "excluded", "proof_end_symbol"
            return "unresolved", "table_cells_empty"
        if block.get("table_provenance") == "markdown" and not block.get("grid_verified"):
            return "unresolved", "native_table_structure_unverified"
        return "evidence", None
    if kind in {"sheet", "chart"} and (block.get("rows") or block.get("title")):
        return "evidence", None
    if not has_text:
        if block.get("child_ids"):
            return "container", None
        return "unresolved", "content_missing"
    if kind == "heading" and (type(block.get("level")) is not int or not 1 <= block["level"] <= 6):
        return "unresolved", "heading_alignment_missing"
    return "evidence", None



def annotate_blocks(blocks, figures, source_version):
    for block in blocks:
        status, reason = classify_block(block, figures, source_version)
        block["status"] = status
        if reason:
            block["reason"] = reason
