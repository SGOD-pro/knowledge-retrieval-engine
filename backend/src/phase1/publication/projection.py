"""Reconcile accepted Markdown edits with published source evidence."""
from bisect import bisect_left
from collections import Counter, defaultdict
from copy import deepcopy

from phase1.publication.alignment import (
    _CAPTION,
    _NUMBERED_LIST,
    HEADING,
    active_lines,
    align_lines,
    normalized,
)
from phase1.publication.tables import markdown_tables, native_table_markdown
from phase1.repair.structure.table_alignment import recover_table_grid


def reconcile_markdown(markdown, blocks, *, page_layout=None):
    """Bind legacy and native blocks to the accepted Markdown, preserving uncertainty."""
    blocks = deepcopy(list(blocks))
    lines = markdown.splitlines()
    active = dict(active_lines(lines))
    anchors = align_lines(blocks, lines, active)
    tables = markdown_tables(lines, active)
    claimed = set()
    for ordinal, block in enumerate(blocks):
        if block.get("type") != "table":
            continue
        line = anchors.get(ordinal)
        exact = [table for table in tables if table.content == block.get("content")]
        if len(exact) == 1:
            if block.get("rows") and "table_provenance" not in block:
                block.update(table_provenance="source_layout", grid_verified=True)
            anchors[ordinal] = exact[0].start
            claimed.add(exact[0].start)
        elif line is not None:
            claimed.add(line)
    # Use table order only within a window delimited by independently matched
    # source elements, and only when cardinality makes the pairing unambiguous.
    pending = [i for i, b in enumerate(blocks) if b.get("type") == "table" and i not in anchors]
    remaining = [t for t in tables if t.start not in claimed]
    forward = sorted(anchors)
    windows = defaultdict(list)
    for ordinal in pending:
        pos = bisect_left(forward, ordinal)
        left = anchors[forward[pos - 1]] if pos else -1
        right = anchors[forward[pos]] if pos < len(forward) else len(lines)
        windows[left, right].append(ordinal)
    matches = {}
    for (left, right), ordinals in windows.items():
        possible = [t for t in remaining if left < t.start < right]
        if len(possible) == len(ordinals):
            matches.update(zip(ordinals, possible))
    shared = Counter(table.start for table in matches.values())
    for ordinal, table in matches.items():
        if shared[table.start] != 1:
            continue
        block = blocks[ordinal]
        anchors[ordinal] = table.start
        if not block.get("rows"):
            verified = recover_table_grid(page_layout(block.get("page")), block.get("bbox"), table) if page_layout else None
            block.update(verified or {
                "content": table.content, "headers": table.headers, "rows": table.rows,
                "table_provenance": "markdown", "grid_verified": table.grid_verified,
            })

    replacements = []
    by_id = {block["id"]: block for block in blocks}
    ordered_list_items = set()
    for block in blocks:
        if block.get("type") != "list":
            continue
        children = [by_id[ident] for ident in block.get("child_ids", ()) if ident in by_id]
        run_items = []
        run_nums = []
        for child in children:
            ctype = child.get("type")
            match = _NUMBERED_LIST.match(child.get("content") or "") if ctype in {"list item", "heading", "paragraph"} else None
            if match:
                num = int(match[1])
                if not run_nums or num == run_nums[-1] + 1:
                    run_items.append(child["id"])
                    run_nums.append(num)
                else:
                    if len(run_items) >= 3:
                        ordered_list_items.update(run_items)
                    run_items = [child["id"]]
                    run_nums = [num]
            elif ctype in {"paragraph", "list"}:
                # Allow continuation paragraphs and nested sub-lists inside a numbered list.
                continue
            else:
                if len(run_items) >= 3:
                    ordered_list_items.update(run_items)
                run_items = []
                run_nums = []
        if len(run_items) >= 3:
            ordered_list_items.update(run_items)
    tables_by_line = {t.start: t for t in tables}
    for ordinal, block in enumerate(blocks):
        if ordinal not in anchors:
            continue
        line = anchors[ordinal]
        block["markdown_line"] = line + 1
        raw = lines[line]
        heading = HEADING.fullmatch(raw)
        if heading and normalized(heading[2]) == normalized(block.get("content") or "") and block.get("type") in {
            "heading", "list item", "paragraph", "caption",
        }:
            if block["id"] in ordered_list_items:
                block["type"] = "list item"
                block.pop("level", None)
                replacements.append((line, line + 1, [f"- {heading[2]}"]))
            elif _CAPTION.match(heading[2]):
                block["type"] = "caption"
                block.pop("level", None)
                replacements.append((line, line + 1, [heading[2]]))
            else:
                block.update(type="heading", level=len(heading[1]), content=heading[2])
        elif block.get("type") == "heading" and not heading:
            if block["id"] in ordered_list_items:
                block["type"] = "list item"
                block.pop("level", None)
                replacements.append((line, line + 1, [f"- {raw.lstrip()}"]))
            else:
                block["type"] = "caption" if _CAPTION.match(normalized(raw)) else "paragraph"
                block.pop("level", None)
        sources = block.get("source_block_ids", ())
        if block.get("type") == "paragraph" and len(sources) == 1 and sources[0] in ordered_list_items:
            block["continues_block_id"] = sources[0]
            replacements.append((line, line + 1, ["  " + lines[line].lstrip()]))
        if block.get("type") == "table" and block.get("table_provenance") != "markdown" and line in tables_by_line:
            table = tables_by_line[line]
            rendered = block.get("content") if block.get("table_provenance") == "source_layout" else native_table_markdown(block)
            if rendered and table.content != rendered:
                replacements.append((line, table.end, rendered.splitlines()))
                block["content"] = rendered

    if replacements:
        for start, end, replacement in sorted(replacements, reverse=True):
            delta = len(replacement) - (end - start)
            lines[start:end] = replacement
            for block in blocks:
                if (block.get("markdown_line") or 0) > end:
                    block["markdown_line"] += delta
        markdown = "\n".join(lines) + ("\n" if markdown.endswith("\n") else "")
    return markdown, source_order(blocks)


def source_order(blocks):
    """Use verified reading positions and keep unaligned records in source order."""
    positions = {}
    next_line = float("inf")
    for index in reversed(range(len(blocks))):
        line = blocks[index].get("markdown_line")
        if line is not None:
            next_line = line
        positions[index] = (next_line, index)
    return [blocks[index] for index in sorted(positions, key=positions.get)]


def repair_projection(blocks, updates, retired, insertions):
    """Rebind list links when a verified replacement changes its source elements."""
    result = []
    successor = {}
    nonempty_lists = {block["id"] for block in blocks if block["type"] == "list" and block.get("child_ids")}
    for index, block in enumerate(blocks):
        if index in updates:
            rows = updates[index]
            result.extend(rows)
            successor[block["id"]] = [row["id"] for row in rows if row.get("parent_id") == block.get("parent_id")]
        elif index in retired:
            successor[block["id"]] = []
        else:
            result.append(block)
    result.extend(insertions)
    # A repaired grid can consume every child of several native list fragments.
    # Preserve empty wrappers as excluded source locators and reparent the
    # replacement to the nearest surviving ancestor.
    removed_parents = {}
    kept = []
    for block in reversed(result):
        if "child_ids" in block:
            block["child_ids"] = [target for child in block["child_ids"] for target in successor.get(child, [child])]
            if not block["child_ids"] and block["id"] in nonempty_lists:
                removed_parents[block["id"]] = block.get("parent_id")
                successor[block["id"]] = []
                block["exclusion_reason"] = "source_list_consumed_by_repair"
        kept.append(block)
    result = list(reversed(kept))
    for block in result:
        parent = block.get("parent_id")
        while parent in removed_parents:
            parent = removed_parents[parent]
        if parent != block.get("parent_id"):
            block["parent_id"] = parent
    return result
