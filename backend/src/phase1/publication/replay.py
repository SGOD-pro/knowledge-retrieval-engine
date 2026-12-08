"""Recover evidence from the legacy flat Phase 1 artifacts without model calls."""

from bisect import bisect_left
from collections import defaultdict
from functools import cache

from phase1.publication import (
    DESCRIPTION_LABEL,
    FIGURE_TYPES,
    IMAGE_LINK,
    active_lines,
    markdown_headings,
    normalized,
    publication_version,
    reconcile_markdown,
)
from phase1.publication.coverage import annotate_blocks
from phase1.repair.structure.layout import read_page_layout
from phase1.repair.vision.eligibility import (
    FIGURE_4_CAPTION,
    architecture_fragment,
    unreadable,
)


def _contained(parent, child):
    outer, inner = parent.get("bbox"), child.get("bbox")
    if not outer or not inner or parent.get("page") is None or parent.get("page") != child.get("page"):
        return False
    return (
        all(outer[i] - 1 <= inner[i] for i in (0, 1))
        and all(outer[i] + 1 >= inner[i] for i in (2, 3))
    )


def _recover_list_links(blocks):
    """Infer lost links only within a consecutive list run and its source bounds."""
    stack = []
    previous = None
    for block in blocks:
        if (block["type"] == "paragraph" and str(block["id"]).startswith("h-")
                and str(block["id"]).endswith("-body") and previous and previous.get("parent_id") is not None
                and previous["page"] == block["page"]):
            block["source_block_ids"] = [previous["id"]]
            previous = block
            continue
        previous = block
        if block["type"] not in {"list", "list item", "heading"}:
            stack.clear()
            continue
        while stack and not _contained(stack[-1], block):
            stack.pop()
        if stack and (
            stack[-1]["type"] == "list" and block["type"] in {"heading", "list item"}
            or stack[-1]["type"] == "list item" and block["type"] == "list"
        ):
            parent = stack[-1]
            block["parent_id"] = parent["id"]
            block["parent_provenance"] = "legacy_bbox"
            parent.setdefault("child_ids", []).append(block["id"])
        if block["type"] in {"list", "list item"}:
            stack.append(block)


def recover_legacy(markdown, payload, *, source_pdf=None):
    blocks = [dict(block) for block in payload["blocks"]]
    _recover_list_links(blocks)
    descriptions = defaultdict(list)
    lines = markdown.splitlines(keepends=True)
    active = dict(active_lines([line.rstrip("\r\n") for line in lines]))
    preceding = ""
    preceding_line = None
    for index, line in active.items():
        if line.startswith(DESCRIPTION_LABEL):
            if image := IMAGE_LINK.match(preceding.strip()):
                descriptions[line.removeprefix(DESCRIPTION_LABEL).strip()].append((image[1], preceding_line, index))
            # A description is an annotation; consecutive annotations can
            # never set an image reference.
            continue
        if line.strip():
            preceding = line
            preceding_line = index

    issues = list(payload.get("unresolved", []))
    candidates = defaultdict(list)
    figures = dict(payload.get("figures") or {})
    for block in blocks:
        if block["type"] not in FIGURE_TYPES:
            continue
        figure = figures.get(str(block["id"]), {})
        if figure.get("figure_id") == str(block["id"]) and figure.get("page") == block.get("page"):
            description = figure.get("description") or ""
            if description:
                candidates[description].append(block)
        if architecture_fragment(block, source_version=payload.get("source_version")):
            caption = next((
                row for row in blocks if row.get("page") == 20
                and normalized(row.get("content") or "") == FIGURE_4_CAPTION
            ), None)
            if caption is not None:
                block.update(exclusion_reason="grouped_source_fragment", caption_id=caption["id"])
                issues.append({"kind": "figure", "target_id": caption["id"], "page": 20,
                               "reason": "full_figure_description_missing"})

    removed = set()
    for description, rows in candidates.items():
        refs = descriptions.get(description, ())
        if len(rows) != len(refs):
            continue
        if len(rows) > 1 and (not all(row["page"] == rows[0]["page"] for row in rows) or rows[0]["page"] is None):
            continue
        for block, (ref, image_line, description_line) in zip(rows, refs, strict=True):
            block["markdown_line"] = image_line + 1
            block["source"] = ref.partition("?")[0]
            if unreadable(description) or block.get("exclusion_reason"):
                removed.add(description_line)
                figures.pop(str(block["id"]), None)
    removed = sorted(removed)
    if removed:
        for block in blocks:
            if line := block.get("markdown_line"):
                block["markdown_line"] -= bisect_left(removed, line - 1)
        markdown = "".join(line for index, line in enumerate(lines) if index not in removed)

    @cache
    def page_layout(page):
        return read_page_layout(source_pdf, page) if source_pdf is not None and page is not None else None

    markdown, blocks = reconcile_markdown(markdown, blocks, page_layout=page_layout if source_pdf else None)
    source_version = payload.get("source_version")
    annotate_blocks(blocks, figures, source_version)
    version = publication_version(payload.get("document_id"), source_version, markdown, blocks, figures)
    for block in blocks:
        block["published_version"] = version
    previous_status = payload.get("document_status")
    status = previous_status
    if previous_status == "COMPLETE" and (issues or any(block["status"] == "unresolved" for block in blocks)):
        status = "PARTIAL"
    return markdown, {
        **payload, "publication_schema": 2, "blocks": blocks, "figures": figures, "unresolved": issues,
        "headings": markdown_headings(markdown, source_version, version),
        "prior_published_version": payload.get("published_version"), "published_version": version,
        "prior_document_status": previous_status, "document_status": status,
    }
