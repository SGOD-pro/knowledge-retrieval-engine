"""Reconstruct native figure components around a source-confirmed caption."""

import re

from phase1.deterministic_rules import RuleProposal, normalize_glyphs
from phase1.publication import FIGURE_TYPES, normalized
from phase1.publication_tables import markdown_tables
from phase1.source_layout import text_rows_in_box

_CAPTION = re.compile(r"^Figure\s+\d+\s*[:.]", re.I)
_IMAGE = re.compile(r"^!\[")
_TICKS = re.compile(r"-?\d+(?:\.\d+)?(?:\s+-?\d+(?:\.\d+)?){2,}(?:\s+[XY]\d)?", re.I)
_AXIS = re.compile(r"[XY]\d", re.I)
_NUMBER = re.compile(r"[-−]?\d+(?:\.\d+)?")


def _glyphs(value):
    return re.sub(r"\s+", "", normalize_glyphs(value))


def _above(box, caption):
    return (
        box and len(box) == 4 and 0 <= box[1] - caption[3]
        and box[3] - caption[3] <= 185 and caption[0] - 12 <= box[0] < box[2] <= caption[2] + 12
    )


def figure_proposals(lines, active, blocks, anchors, page_layout, page_texts):
    tables = markdown_tables(lines, active)
    for stop, caption in sorted(anchors.items()):
        text = normalized(lines[stop])
        box = caption.get("bbox")
        page = caption.get("page")
        if not _CAPTION.match(text) or not box or len(box) != 4:
            continue
        candidates = [
            (index, block) for index, block in anchors.items()
            if index < stop and stop - index <= 80 and block.get("page") == page
            and block["type"] in (FIGURE_TYPES | {"table"}) and _above(block.get("bbox"), box)
        ]
        if not candidates:
            continue
        # Walk backwards from the nearest plot component to find the contiguous plot start.
        ordered = sorted(candidates, key=lambda item: item[0])
        start, first = ordered[0]
        for idx, blk in reversed(ordered):
            if idx < start:
                break
            start, first = idx, blk
        grids = [b for b in blocks if b["type"] == "table" and b.get("page") == page and _above(b.get("bbox"), box)]
        visible_tables = [table for table in tables if start <= table.start < table.end <= stop]
        if not grids or len(visible_tables) > len(grids):
            continue
        layout = page_layout(page)
        caption_rows = text_rows_in_box(layout, box)
        source_caption = "\n".join(" ".join(span.text for span in row) for row in caption_rows)
        # A TeX accent can be drawn over its operand. Only treat the
        # Poppler overlay as a tilde when the other PDF extraction agrees.
        has_tilde = any(a.text == "x" and b.text == "e" and abs(a.x - b.x) < .5 and b.height < a.height * .6
                        for row in caption_rows for a, b in zip(row, row[1:]))
        if has_tilde and "~x." in page_texts.get(page, ""):
            source_caption = re.sub(r"\bx e (?=\.)", "x", source_caption)
        source_caption = re.sub(r"(?<=\w)-\n(?=\w)", "", source_caption)
        if not source_caption or _glyphs(source_caption) != _glyphs(text):
            continue
        if has_tilde and "~x." in page_texts.get(page, "") and text.endswith(" x."):
            text = text[:-2] + "x̃."
        members = [first, *grids]
        accepted_lines = {i for table in visible_tables for i in range(table.start, table.end)}
        allowed_types = FIGURE_TYPES | {"caption", "list item", "paragraph", "heading"}
        for i in range(start + 1, stop):
            if not lines[i].strip() or i in accepted_lines:
                continue
            block = anchors.get(i)
            if (
                not block or block.get("page") != page or block["type"] not in allowed_types
                or not _above(block.get("bbox"), box)
            ):
                break
            if block["type"] not in FIGURE_TYPES and normalized(lines[i]) != normalized(block.get("content") or ""):
                break
            if block["type"] in FIGURE_TYPES and not _IMAGE.match(lines[i]):
                break
            members.append(block)
        else:
            boxes = [b["bbox"] for b in members]
            left, bottom, right, top = zip(*boxes)
            bbox = [min(left), min(bottom), max(right), max(top)]
            rows = text_rows_in_box(layout, bbox)
            tick_rows = [row for row in rows if any(_NUMBER.fullmatch(span.text) for span in row)]
            labels = [" ".join(span.text for span in row) for row in rows if row not in tick_rows]
            if not labels:
                continue
            # Every displayed grid cell must be explained by text drawn in the
            # diagram. Numeric/data tables remain independent evidence.
            if any(
                sum(bool((cell if isinstance(cell, str) else cell.get("text", "")).strip()) for cell in row) > 1
                for table in visible_tables for row in [table.headers, *table.rows]
            ):
                continue
            all_row_texts = labels + [" ".join(span.text for span in row) for row in tick_rows]
            if any(
                _glyphs(label) not in _glyphs(" ".join(all_row_texts))
                for table in visible_tables
                for row in [table.headers, *table.rows]
                for cell in row
                if (label := re.sub(r"<br\s*/?>", " ", cell if isinstance(cell, str) else cell.get("text", "")).strip())
            ):
                continue
            ident = str(first["id"])
            figure_id = ident
            ids = [member["id"] for member in members]
            updates = {
                str(member["id"]): {"exclusion_reason": "source_figure_component", "figure_id": figure_id}
                for member in members
            }
            parents = {member.get("parent_id") for member in members} - {None}
            for parent in blocks:
                if parent["id"] in parents and set(parent.get("child_ids", ())) <= set(ids):
                    updates[str(parent["id"])] = {"exclusion_reason": "source_figure_component", "figure_id": figure_id}
                    ids.append(parent["id"])
            updates[str(caption["id"])] = {"type": "caption", "content": text, "_repair_origin": start}
            ticks = [label for label in labels if _TICKS.fullmatch(label) or _AXIS.fullmatch(label)]
            independent_text = _glyphs(page_texts.get(page, ""))
            unverified_ticks = [
                {"text": span.text, "bbox": [span.x, layout.height - span.y - span.height,
                                            span.right, layout.height - span.y]}
                for row in tick_rows for span in row
                if _NUMBER.fullmatch(span.text) and _glyphs(span.text) not in independent_text
            ]
            updates[ident] = { "type": "figure", "source_fragments": [
                    {"id": member["id"], "bbox": member["bbox"], "source": member.get("source"),
                     "content": member.get("content"),
                     **({"rows": member["rows"]} if "rows" in member else {})}
                    for member in members
                ],
                "bbox": bbox, "caption": text, "caption_id": caption["id"], "content": text,
                "source_block_ids": ids, "source_labels": labels, "axis_labels": ticks,
                **({"unverified_tick_glyphs": unverified_ticks} if unverified_ticks else {}),
                "figure_provenance": "source_layout", "repair_rule": "R08" if ticks else "R07",
                "_repair_origin": start,
            }
            yield RuleProposal(
                "R08" if ticks else "R07", figure_id, "figure", start, stop + 1,
                text + "\n\n> Figure labels: " + "; ".join(labels) + "\n",
                page, "source_figure_components_attached", 92, updates,
            )
