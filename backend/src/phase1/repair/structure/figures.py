"""Reconstruct native figure components around a source-confirmed caption."""

import re
import subprocess
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

from phase1.publication import FIGURE_TYPES, IMAGE_LINK, normalized
from phase1.publication.tables import markdown_tables
from phase1.repair.deterministic.rules import RuleProposal, normalize_glyphs
from phase1.repair.structure.layout import SourceText, text_rows_in_box
from phase1.repair.vision.eligibility import FIGURE_4_BOX

_CAPTION = re.compile(r"^Figure\s+\d+\s*[:.]", re.I)
_TABLE_CAPTION = re.compile(r"^Table\s+\d+\s*[:.]", re.I)
_AXIS = re.compile(r"[XY]\d?", re.I)
_NUMBER = re.compile(r"[+−-]?\d+(?:\.\d+)?")
_TICKS = re.compile(rf"{_NUMBER.pattern}(?:\s+{_NUMBER.pattern})+")
_TICKS_WITH_AXIS = re.compile(rf"{_TICKS.pattern}\s+({_AXIS.pattern})", re.I)


def _glyphs(value):
    return re.sub(r"\s+", "", normalize_glyphs(value))


def _above(box, caption):
    return (
        box and len(box) == 4 and 0 <= box[1] - caption[3]
        and box[3] - caption[3] <= 210 and caption[0] - 12 <= box[0] < box[2] <= caption[2] + 12
    )


def _bounds(blocks):
    left, bottom, right, top = zip(*(block["bbox"] for block in blocks))
    return [min(left), min(bottom), max(right), max(top)]


def _source_text(rows):
    return "\n".join(" ".join(span.text for span in row) for row in rows)


def _grid_assets(rows):
    for row in rows:
        if isinstance(row, dict):
            for cell in row.get("cells", ()):
                for child in cell.get("kids", ()):
                    if child.get("type") in FIGURE_TYPES and child.get("source"):
                        yield child["source"].partition("?")[0]


def _grid_matches(table, grid, layout):
    if grid.get("number of columns", len(table.headers)) != len(table.headers):
        return False
    source = normalize_glyphs(_source_text(text_rows_in_box(layout, grid["bbox"])))
    native_rows = grid.get("rows", ())
    assets = set(_grid_assets(native_rows))
    # A real data grid may share the same bounds as a figure. Its populated
    # cells are independent source content.
    for row in native_rows:
        occupied = ([cell for cell in row.get("cells", ()) if cell.get("kids")]
                    if isinstance(row, dict) else [cell for cell in row if cell])
        if len(occupied) > 1:
            return False
    for row in [table.headers, *table.rows]:
        cells = [text for cell in row if (text := (cell if isinstance(cell, str) else cell["text"]).strip())]
        if len(cells) > 1:
            return False
        for text in cells:
            if match := IMAGE_LINK.fullmatch(text.removesuffix(")")):
                if match[1].partition("?")[0] not in assets:
                    return False
            else:
                label = normalize_glyphs(re.sub(r"<br\s*/?>", " ", text))
                if not Counter(label.split()) <= Counter(source.split()):
                    return False
    return True


def _fragment_matches(line, block, layout, *, allow_terminal_period=False):
    value = normalized(line)
    if (
        len(value.split()) > 12 or value.endswith(("!", "?")) or (value.endswith(".") and not allow_terminal_period)
        or _CAPTION.match(value) or _TABLE_CAPTION.match(value)
        or value != normalized(block.get("content") or "")
    ):
        return False
    left, bottom, right, top = block["bbox"]
    rows = text_rows_in_box(layout, (left - 1, bottom, right + 1, top))
    if _TICKS.fullmatch(value):
        rows = [tuple(span for span in row if _NUMBER.fullmatch(span.text) or _TICKS.fullmatch(span.text))
                for row in rows]
    source = normalize_glyphs(_source_text(rows))
    return _glyphs(value) == _glyphs(source) or Counter(normalize_glyphs(value).split()) == Counter(source.split())


def _figure_region(lines, active, blocks, anchors, tables, stop, caption, layout):
    page, box = caption["page"], caption["bbox"]
    grids = [
        block for block in blocks if (block["type"] == "table" or (
            block["type"] == "text block" and block.get("child_ids") and not block.get("content")
        )) and block.get("page") == page
        and _above(block.get("bbox"), box)
    ]
    members = []
    index = stop - 1
    while index >= max(0, stop - 80):
        if not lines[index].strip():
            index -= 1
            continue
        table = tables.get(index + 1)
        block = anchors.get(index)
        if table and grids and _grid_matches(table, grids[-1], layout):
            block = grids.pop()
            start = table.start
        elif (
            not block or block.get("page") != page or not _above(block.get("bbox"), box)
            or index not in active
        ):
            break
        elif (block["type"] in FIGURE_TYPES and IMAGE_LINK.match(lines[index])) or (
            block["type"] in {"caption", "list item", "paragraph", "heading"}
            and block["bbox"][0] > box[0] + 4
            and _fragment_matches(lines[index], block, layout)
        ):
            start = index
        else:
            break
        members.append((start, block))
        index = start - 1
    return list(reversed(members))


def _caption_matches(text, rows, page_text):
    # Poppler can report a TeX accent as an overlapping glyph. Require
    # the independent extraction to identify the accent before restoring it.
    accents = [
        b for row in rows for a, b in zip(row, row[1:])
        if a.text == "x" and b.text == "e" and abs(a.x - b.x) < .5 and b.height < a.height * .6
    ]
    has_tilde = len(accents) == 1 and "~x" in page_text and len(re.findall(r"\bx\b", text)) == 1
    source = _source_text([tuple(span for span in row if not has_tilde or span != accents[0]) for row in rows])
    source = re.sub(r"(?<=\w)-\n(?=\w)", "", source)
    if source and _glyphs(source) == _glyphs(text):
        return re.sub(r"\bx\b", "x̃", text) if has_tilde else text
    return None


def read_positioned_words(path: Path, page: int) -> tuple[SourceText, ...]:
    """Read whole PDF tokens and positions through Poppler's separate text path."""
    try:
        reply = subprocess.run(
            ["pdftotext", "-bbox", "-f", str(page), "-l", str(page), str(path.resolve()), "-"],
            capture_output=True, check=True, timeout=15,
        )
        root = ElementTree.fromstring(reply.stdout)
        words = []
        for node in root.findall(".//{*}word"):
            left, top, right, bottom = (float(node.attrib[key]) for key in ("xMin", "yMin", "xMax", "yMax"))
            words.append(SourceText(node.text or "", left, top, right - left, bottom - top))
        return tuple(words)
    except (OSError, subprocess.SubprocessError, ElementTree.ParseError, KeyError, ValueError):
        return ()


def _tick_evidence(spans, height, words):
    verified, unverified = [], []
    for span in spans:
        tick = {"text": span.text, "bbox": [span.x, height - span.y - span.height, span.right, height - span.y]}
        local = [
            word for word in words
            if word.x < span.right + 2 and word.right > span.x - 6
            and abs(word.y + word.height / 2 - span.y - span.height / 2) <= 2
        ]
        exact = (
            len(local) == 1 and local[0].text == span.text
            and abs(local[0].x - span.x) <= 2 and abs(local[0].right - span.right) <= 2
        )
        # A vector-drawn minus can be absent from both text layers. Allow an
        # explicit sign, or zero (whose value is independent of its sign).
        sign_known = span.text.startswith(("+", "-", "−")) or re.fullmatch(r"0+(?:\.0+)?", span.text)
        (verified if exact and sign_known else unverified).append(tick)
    return verified, unverified


def figure_proposals(lines, active, blocks, anchors, page_layout, page_texts, *, tick_words=None):
    tables = {table.end: table for table in markdown_tables(lines, active)}
    for stop, caption in sorted(anchors.items()):
        text = normalized(lines[stop])
        box = caption.get("bbox")
        page = caption.get("page")
        if not _CAPTION.match(text) or not box or len(box) != 4:
            continue
        layout = page_layout(page)
        caption_rows = text_rows_in_box(layout, box)
        text = _caption_matches(text, caption_rows, page_texts.get(page, ""))
        if not text:
            continue

        region = _figure_region(lines, active, blocks, anchors, tables, stop, caption, layout)
        if not region:
            continue
        members = [block for _, block in region]
        start, first = region[0]
        bbox = _bounds(members)
        if bbox[1] - box[3] > 45:
            continue
        occupied = {span for member in members for row in text_rows_in_box(layout, member["bbox"]) for span in row}
        spans = [span for row in layout.rows for span in row if span in occupied]
        numbers = [
            span for span in spans
            if _NUMBER.fullmatch(span.text) or _TICKS.fullmatch(span.text) or _TICKS_WITH_AXIS.fullmatch(span.text)
        ]
        labels = [span.text for span in spans if span not in numbers]
        labels.extend(axis[1] for span in numbers if (axis := _TICKS_WITH_AXIS.fullmatch(span.text)))
        axes = [label for label in labels if _AXIS.fullmatch(label)]
        architecture = any(block.get("exclusion_reason") == "grouped_source_fragment" for block in members)
        if architecture:
            labels, numbers = [span.text for span in spans], []
        # A vector plot can have no native image or grid. Require a
        # rotated axis label as well as positioned ticks before treating its
        # otherwise prose-shaped blocks as figure components.
        rotated = [span.text for span in spans if span.width < 1 and span not in numbers]
        grid = any(block["type"] == "table" for block in members)
        if not labels or not (grid or len(numbers) >= 3 and rotated):
            continue
        # The figure should start at the first verified source component,
        # including artifacts ODL emitted as grids or ordinary text.
        ident = str(first["id"])
        ids = [member["id"] for member in members]
        updates = {
            str(member["id"]): {"exclusion_reason": "source_figure_component", "figure_id": ident}
            for member in members
        }
        # A diagram label can be emitted as a Markdown cell even when its
        # native source is a container with separate glyph blocks.
        containers = {member["id"] for member in members if member["type"] == "text block"}
        for member in blocks:
            if member.get("parent_id") in containers:
                containers.add(member["id"])
                if member["id"] not in ids:
                    updates[str(member["id"])] = {"exclusion_reason": "source_figure_component", "figure_id": ident}
                    ids.append(member["id"])
        for parent in reversed(blocks):
            children = parent.get("child_ids", ())
            if not parent.get("content") and children and parent["id"] not in ids and all(child in ids for child in children):
                updates[str(parent["id"])] = {"exclusion_reason": "source_figure_component", "figure_id": ident}
                ids.append(parent["id"])

        if architecture:
            left, bottom, right, top = FIGURE_4_BOX
            if any(
                block["id"] not in ids and block.get("page") == page
                and (bounds := block.get("bbox")) and len(bounds) == 4
                and left <= bounds[0] <= bounds[2] <= right and bottom <= bounds[1] <= bounds[3] <= top
                for block in blocks
            ):
                continue

        end = stop + 1
        # A hanging caption continuation may have been extracted as a separate paragraph.
        next_line = next((i for i in range(end, min(end + 4, len(lines))) if lines[i].strip()), None)
        continuation = anchors.get(next_line)
        if continuation and continuation.get("page") == page and continuation["type"] == "paragraph":
            following = continuation.get("bbox")
            if (following and 0 <= box[1] - following[3] <= 5 and following[0] > box[0] + 10
                and not re.search(r"[.!?]$", text) and normalized(lines[next_line])[:1].islower()
                and (tail := _caption_matches(normalized(lines[next_line]), text_rows_in_box(layout, following),
                                              page_texts.get(page, "")))):
                text += " " + tail
                end = next_line + 1
                ids.append(continuation["id"])
                updates[str(continuation["id"])] = {"exclusion_reason": "source_figure_component", "figure_id": ident}
                box = _bounds((caption, continuation))

        updates[str(caption["id"])] = {"type": "caption", "content": text, "bbox": box, "_repair_origin": start}
        verified, unverified = _tick_evidence(numbers, layout.height, tick_words(page) if numbers and tick_words else ())
        rule = "R08" if numbers or axes else "R07"
        updates[ident] = {
            "type": "figure", "source_fragments": [
                {"id": member["id"], "bbox": member["bbox"], "source": member.get("source"),
                 "content": member.get("content"), **({"rows": member["rows"]} if "rows" in member else {})}
                for member in members
            ],
            "bbox": bbox, "caption": text, "caption_id": caption["id"], "content": text,
            "source_block_ids": ids, "source_labels": labels, "axis_labels": axes,
            **({"verified_tick_glyphs": verified} if verified else {}),
            **({"unverified_tick_glyphs": unverified} if unverified else {}),
            "figure_provenance": "source_layout", "repair_rule": rule, "_repair_origin": start,
        }
        yield RuleProposal(
            rule, ident, "figure", start, end, text + "\n\n> Figure labels: " + "; ".join(labels) + "\n",
            page, "source_figure_components_attached", 92, updates,
        )


def geometric_figure_proposals(lines, blocks, anchors, page_layout, page_texts):
    """Bind raster panels and positioned labels to one physical figure."""
    from phase1.figure_fragments import group_geometric_image_fragments

    groups = group_geometric_image_fragments(blocks)
    for stop, caption in sorted(anchors.items()):
        group = groups.get(str(caption["id"]))
        if group is None:
            continue
        page, box = caption["page"], caption["bbox"]
        layout = page_layout(page)
        text = _caption_matches(normalized(lines[stop]), text_rows_in_box(layout, box), page_texts.get(page, ""))
        if text is None:
            continue
        left, _, right, top = box
        members = []
        for index in range(stop - 1, -1, -1):
            if not lines[index].strip():
                continue
            block = anchors.get(index)
            if block is None or block["page"] != page or len(bounds := block.get("bbox") or ()) != 4:
                break
            image = str(block["id"]) in group["member_ids"]
            label = (
                block["type"] in {"paragraph", "list item", "heading", "caption"}
                and top <= bounds[1] and bounds[3] <= min(group["ceiling"], group["union_bbox"][3] + 50)
                and left - 24 <= bounds[0] <= bounds[2] <= right + 24
                and _fragment_matches(lines[index], block, layout, allow_terminal_period=True)
            )
            if not (image or label):
                break
            members.append((index, block))

        members.reverse()
        ids = [block["id"] for _, block in members]
        raster = [block for _, block in members if str(block["id"]) in group["member_ids"]]
        if len(raster) < 2:
            continue
        labels = [normalized(lines[index]) for index, block in members if block not in raster]
        needs_description = not any(re.match(r"^[A-Za-z]", label) for label in labels)
        start = members[0][0]
        ident = f"figure-{caption['id']}"
        updates = {
            str(block["id"]): {"exclusion_reason": "source_figure_component", "figure_id": ident}
            for _, block in members
        }
        for block in reversed(blocks):
            children = block.get("child_ids", ())
            if children and not block.get("content") and all(child in ids for child in children):
                ids.append(block["id"])
                updates[str(block["id"])] = {"exclusion_reason": "source_figure_component", "figure_id": ident}
        updates[str(caption["id"])] = {"type": "caption", "content": text, "_repair_origin": start}
        updates[ident] = {
            "id": ident, "type": "figure", "page": page, "bbox": _bounds([block for _, block in members]),
            "caption": text, "caption_id": caption["id"], "content": text,
            "source_block_ids": ids, "source_labels": labels, "figure_provenance": "source_layout",
            "source_fragments": [
                {key: block.get(key) for key in ("id", "bbox", "source", "content", "locator")}
                for _, block in members
            ],
            "repair_rule": "R07", "_repair_origin": start,
            **({"figure_description_required": True} if needs_description else {}),
        }
        replacement = text + "\n"
        if labels:
            replacement += "\n> Figure labels: " + "; ".join(labels) + "\n"
        yield RuleProposal("R07", ident, "figure", start, stop + 1, replacement, page,
                           "source_geometric_figure_components_attached", 93, updates)
