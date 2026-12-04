"""Project source locators and accepted repairs into the published document."""

from bisect import bisect_left
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
import json
import re

from phase1.pdf_extractor import element_page
from phase1.publication_tables import markdown_tables, native_table_markdown
from phase1.table_alignment import recover_table_grid

FIGURE_TYPES = {"figure", "image", "picture"}
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(\S.*?)\s*$")
DESCRIPTION_LABEL = "> **Image description (AI-generated):**"
IMAGE_LINK = re.compile(r"!\[[^\]]*\]\(<?([^\s)>]+)")
_MARKER = re.compile(r"^\s*(?:(?:#{1,6}|[-*+•])\s+)")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_NUMBERED_LIST = re.compile(r"^(\d+)\.[ \t]+[^\d]")
_CAPTION = re.compile(r"^(?:fig(?:ure|\.)|table)\s+\d+\s*[:.]", re.I)


def normalized(text):
    return " ".join(_MARKER.sub("", text).split())


def active_lines(lines):
    fence = ""
    for index, line in enumerate(lines):
        marker = _FENCE.match(line)
        if marker:
            token = marker[1]
            if not fence:
                fence = token
                continue
            if token[0] == fence[0] and len(token) >= len(fence) and not line[marker.end():].strip():
                fence = ""
                continue
        if not fence:
            yield index, line


def native_blocks(elements):
    """Flatten each ODL element once and retain the original traversal path."""
    result = []

    def visit(items, page=None, parent_id=None, path=()):
        children = []
        for index, block in enumerate(items):
            if not isinstance(block, dict):
                continue
            ordinal = len(result)
            location = (*path, index)
            block_id = block.get("id")
            if block_id is None:
                block_id = f"blk-{ordinal}"
            block_page = element_page(block) or page
            entry = {key: value for key, value in block.items() if key not in {
                "kids", "list items", "page number", "page", "bounding box", "url",
            }}
            entry.update(id=block_id, page=block_page, bbox=block.get("bounding box"),
                         parent_id=parent_id, locator=list(location), content=block.get("content"))
            result.append(entry)
            child_ids = []
            for key in ("kids", "list items"):
                if isinstance(nested := block.get(key), list):
                    child_ids.extend(visit(nested, block_page, block_id, (*location, key)))
            if child_ids or block.get("type") == "list":
                entry["child_ids"] = child_ids
            children.append(block_id)
        return children

    visit(elements)
    return result


def align_lines(blocks, lines, active):
    """Align text, known asset references and exact repaired spans to Markdown positions."""
    text_lines = defaultdict(list)
    asset_lines = defaultdict(list)
    for index, line in active.items():
        if not line.startswith(DESCRIPTION_LABEL):
            text_lines[normalized(line)[:48]].append(index)
        if image := IMAGE_LINK.search(line):
            asset_lines[image[1].partition("?")[0]].append(index)
    candidates = {}
    for ordinal, block in enumerate(blocks):
        content = block.get("content")
        source = block.get("source")
        if block.get("type") in FIGURE_TYPES and isinstance(source, str):
            matches = asset_lines.get(source.partition("?")[0], ())
        elif isinstance(content, str) and content.strip():
            first = normalized(content.splitlines()[0])
            matches = [
                i for i in text_lines[first[:48]]
                if normalized(lines[i]) == first
                or (len(first) >= 48 and (
                    normalized(lines[i]).startswith(first) or first.startswith(normalized(lines[i]))
                ))
            ]
            if block.get("level") is not None:
                matches = [i for i in matches if HEADING.fullmatch(lines[i]) and len(HEADING.fullmatch(lines[i])[1]) == block["level"]]
        else:
            continue
        if matches:
            candidates[ordinal] = tuple(matches)

    result = {}
    occurrences = Counter(candidates.values())
    for ordinal, matches in candidates.items():
        if len(matches) == occurrences[matches] == 1:
            result[ordinal] = matches[0]
    # Bound a repeated label by its individually verified neighbors. If the
    # intervening source order is ambiguous, leave its alignment unresolved.
    before = {}
    previous = -1
    for ordinal in range(len(blocks)):
        before[ordinal] = previous
        previous = result.get(ordinal, previous)
    following = len(lines)
    bounds = {}
    for ordinal in reversed(range(len(blocks))):
        bounds[ordinal] = following
        following = result.get(ordinal, following)
    occupied = set(result.values())
    repeated = defaultdict(list)
    for ordinal, matches in candidates.items():
        if ordinal not in result:
            repeated[matches].append(ordinal)
    for matches, ordinals in repeated.items():
        free = [line for line in matches if line not in occupied]
        if len(free) == len(ordinals) and all(
            before[ordinal] < line < bounds[ordinal] for ordinal, line in zip(ordinals, free)
        ):
            result.update(zip(ordinals, free))
            occupied.update(free)
        else:
            bounded = {
                ordinal: [line for line in free if before[ordinal] < line < bounds[ordinal]]
                for ordinal in ordinals
            }
            unique = Counter(matches[0] for matches in bounded.values() if len(matches) == 1)
            result.update((ordinal, lines[0]) for ordinal, lines in bounded.items()
                          if len(lines) == 1 and unique[lines[0]] == 1)
    return result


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
        numbers = [_NUMBERED_LIST.match(child.get("content") or "") for child in children]
        if len(numbers) >= 3 and all(numbers):
            sequence = [int(match[1]) for match in numbers]
            if sequence == list(range(sequence[0], sequence[0] + len(sequence))):
                ordered_list_items.update(child["id"] for child in children)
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
                if block.get("markdown_line", 0) > end:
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
    for block in result:
        if "child_ids" in block:
            block["child_ids"] = [target for child in block["child_ids"] for target in successor.get(child, [child])]
    return result


def publication_version(document_id, source_version, markdown, blocks, figures):
    records = [{key: value for key, value in block.items() if key != "published_version"} for block in blocks]
    bound = {str(block["id"]): block.get("page") for block in blocks if block.get("type") in FIGURE_TYPES}
    source_figures = {key: figure for key, figure in figures.items()
                      if key in bound and bound[key] is not None and bound[key] == figure.get("page")}
    data = json.dumps([document_id, source_version, markdown, records, source_figures],
                      sort_keys=True, ensure_ascii=False)
    return sha256(data.encode("utf-8")).hexdigest()[:16]


def markdown_headings(markdown, source_version, version):
    return [
        {"id": f"heading-{index + 1}", "level": len(match[1]), "text": match[2].strip(),
         "line": index + 1, "source_version": source_version, "published_version": version}
        for index, line in active_lines(markdown.splitlines())
        if (match := HEADING.fullmatch(line))
    ]
