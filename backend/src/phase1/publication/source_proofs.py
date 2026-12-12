"""Distinguish stroked proof-end marks from extracted one-cell tables."""

import re
from collections import defaultdict
from itertools import pairwise
from statistics import median

from phase1.publication.coverage import _has_meaningful_table_content
from phase1.repair.structure.layout import text_rows_in_box

_PROOF_OPEN = re.compile(r"^proof(?:\s+sketch)?\s*[.:]", re.I)
_PROOF_END = re.compile(r"\b(?:complet(?:es?|ing|ed)|conclud(?:es?|ing|ed))\s+(?:the|this)\s+proof\b", re.I)


def proof_square_candidate(block):
    bbox = block.get("bbox")
    rows = block.get("rows") or ()
    if (block.get("type") != "table" or block.get("caption") or not bbox or len(bbox) != 4
            or len(rows) != 1 or not isinstance(rows[0], dict)
            or len(rows[0].get("cells") or ()) != 1 or _has_meaningful_table_content(block)):
        return False
    width, height = bbox[2] - bbox[0], bbox[3] - bbox[1]
    return width > 0 and height > 0 and .8 <= width / height <= 1.25


def proof_square_boxes(blocks):
    pages = defaultdict(list)
    for block in blocks:
        if proof_square_candidate(block):
            pages[block.get("page")].append(block["bbox"])
    return pages


def proof_stroke_collector(boxes):
    """Read visible, unfilled path edges in bottom-up PDF coordinates."""
    edges = []
    pending = []
    start = current = None

    def add(first, second):
        if any(all(box[0] - 1.5 <= x <= box[2] + 1.5 and box[1] - 1.5 <= y <= box[3] + 1.5
                   for x, y in (first, second)) for box in boxes):
            pending.append((*first, *second))

    def visit(operator, args, matrix, _text_matrix):
        nonlocal start, current
        a, b, c, d, e, f = matrix

        def point(x, y):
            return float(a * x + c * y + e), float(b * x + d * y + f)

        if operator == b"m":
            start = current = point(*args)
        elif operator == b"l" and current is not None:
            end = point(*args)
            add(current, end)
            current = end
        elif operator == b"re":
            x, y, width, height = args
            corners = (point(x, y), point(x + width, y), point(x + width, y + height), point(x, y + height))
            for first, end in pairwise((*corners, corners[0])):
                add(first, end)
            start = current = corners[0]
        elif operator in (b"c", b"v", b"y"):
            current = point(*args[-2:])
        elif operator in (b"h", b"s") and start is not None and current is not None:
            add(current, start)
            current = start
        if operator in (b"S", b"s", b"B", b"B*", b"b", b"b*", b"f", b"f*", b"F", b"n"):
            if operator in (b"S", b"s"):
                edges.extend(pending)
            pending.clear()
            start = current = None

    return edges, visit


def _square_outline(box, strokes):
    left, bottom, right, top = box
    corners = ((left, bottom), (right, bottom), (right, top), (left, top))
    tolerance = min(1.5, (right - left) / 4, (top - bottom) / 4)
    edges = (*strokes, *((x1, y1, x0, y0) for x0, y0, x1, y1 in strokes))
    return all(
        any(all(abs(actual - expected) <= tolerance for actual, expected in zip(edge, first + second, strict=True))
            for edge in edges)
        for first, second in pairwise((*corners, corners[0]))
    )


def _column_runs(rows):
    for row in rows:
        run = [row[0]]
        for span in row[1:]:
            if span.x - run[-1].right > 3 * max(span.height, run[-1].height):
                yield run
                run = []
            run.append(span)
        yield run


def _proof_context(layout, box):
    if text_rows_in_box(layout, box):
        return False
    left, bottom, right, top = box
    mid = layout.height - (bottom + top) / 2
    runs = list(_column_runs(layout.rows))
    terminal = min((
        run for run in reversed(runs)
        if 0 < left - run[-1].right
        and abs(mid - (run[-1].y + run[-1].height / 2)) <= .55 * run[-1].height
        and run[-1].text.endswith((".", "!", "?", ")", "]"))
    ), key=lambda run: (abs(mid - (run[-1].y + run[-1].height / 2)), left - run[-1].right), default=None)
    if terminal is None:
        return False
    height = median(span.height for span in terminal)
    if max(right - left, top - bottom) > 1.4 * height:
        return False
    column = [run for run in runs if abs(run[0].x - terminal[0].x) <= height]
    end = column.index(terminal)
    opener = next((
        i for i in reversed(range(end))
        if _PROOF_OPEN.match(" ".join(span.text for span in column[i]))
    ), None)
    if opener is None:
        return False
    proof = column[opener:end]
    if any(_PROOF_END.search(" ".join(span.text for span in run)) for run in proof):
        return False
    return abs(right - max(run[-1].right for run in proof)) <= 2 * height


def exclude_proof_end_symbols(blocks, page_layout):
    for block in blocks:
        if not proof_square_candidate(block) or block.get("exclusion_reason"):
            continue
        layout = page_layout(block.get("page"))
        if layout is not None and _square_outline(block["bbox"], layout.proof_strokes) and _proof_context(
            layout, block["bbox"]
        ):
            block["exclusion_reason"] = "proof_end_symbol"
    return blocks
