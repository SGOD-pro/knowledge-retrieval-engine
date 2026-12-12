"""Reconstruct source grids bounded by PDF rules or strongly aligned text rows."""

import re
from collections import Counter
from itertools import pairwise
from statistics import median

from phase1.repair.structure.caption_tables import _cells, _row_y
from phase1.repair.structure.layout import (
    _TABLE_LIGATURES,
    SourceTable,
    TableCell,
)


def rule_collector(page_height, *, min_width=40, extra_visitor=None):
    """Collect stroked, horizontal source rules in Poppler's top-down coordinates."""
    rules = []
    segment = []
    pending = []

    def visit(operator, args, matrix, text_matrix):
        if extra_visitor is not None:
            extra_visitor(operator, args, matrix, text_matrix)
        if operator in (b"m", b"l"):
            x, y = args
            a, b, c, d, e, f = matrix
            point = (float(a * x + c * y + e), float(page_height - (b * x + d * y + f)))
            if operator == b"m":
                segment[:] = [point]
            elif segment:
                left, right = sorted((segment[0][0], point[0]))
                if abs(segment[0][1] - point[1]) < .25 and right - left >= min_width:
                    pending.append((left, point[1], right))
                segment[:] = [point]
        elif operator in (b"S", b"s", b"B", b"B*", b"b", b"b*"):
            rules.extend(pending)
            pending.clear()
            segment.clear()
        elif operator in (b"n", b"f", b"f*", b"F", b"re", b"c", b"v", b"y"):
            pending.clear()
            segment.clear()

    return rules, visit


def _caption_rows(layout, bbox):
    left, _, right, top = bbox
    rows = [
        _cells(words) for row in layout.rows
        if _row_y(row) >= layout.height - top - 3
        and (words := tuple(word for word in row if left - 3 <= word.x and word.right <= right + 3))
    ]
    if not rows or not re.match(r"^Table\s+\d+\s*:", rows[0][0].text, re.IGNORECASE):
        return [], []
    caption = [rows[0][0]]
    for index, row in enumerate(rows[1:], 1):
        if len(row) != 1 or row[0].y - caption[-1].y >= 17:
            return caption, rows[index:]
        caption.extend(row)
    return [], []


def _column_distance(cell, reference):
    return min(abs(cell.x - reference.x), abs(cell.right - reference.right),
               abs(cell.center - reference.center))


def _group_rows(rows, columns):
    """Use the stroke-bounded bands to place vertically centered stub cells."""
    placed = []
    baselines = []
    floating = []
    for row in rows:
        cells = {}
        for cell in row:
            distances = [_column_distance(cell, reference) for reference in columns]
            column = distances.index(min(distances))
            if distances[column] > 7 or column in cells or (cells and column <= max(cells)):
                return None
            cells[column] = cell
        if len(columns) - 1 in cells and len(cells) >= 2:
            placed.append(cells)
            baselines.append(median(cell.y for cell in cells.values()))
        else:
            floating.extend(cells.items())
    if not placed:
        return None

    for column, cell in floating:
        if (any(column in row for row in placed) or len(placed) < 2
            or not baselines[0] - 3 <= cell.y <= baselines[-1] + 3):
            return None
        placed[0][column] = cell

    spans = {column for column, _ in floating}
    stub = [(index, row[0]) for index, row in enumerate(placed) if 0 in row]
    if len(placed) >= 2 and len(stub) == 1 and 0 not in spans:
        index, cell = stub[0]
        centered = abs(cell.y - (baselines[0] + baselines[-1]) / 2) <= 3
        if index == 0 or centered:
            del placed[index][0]
            placed[0][0] = cell
            spans.add(0)
    return [
        tuple(TableCell(row[column].text if column in row else "", rowspan=len(placed) if column in spans else 1)
              for column in range(len(columns)) if index == 0 or column not in spans)
        for index, row in enumerate(placed)
    ]


def _header_columns(header):
    """Use header alignment and centered labels to recover multi-tier column heads."""
    widest = max(header, key=len)
    other = [cell for row in header if row is not widest for cell in row]
    columns = sorted([*widest, *(cell for cell in other if cell.right < widest[0].x - 5)], key=lambda cell: cell.x)
    if len(columns) < 2 or any(b.center - a.center < 13 for a, b in pairwise(columns)):
        return None
    if len(header) == 1:
        return columns, tuple(cell.text for cell in columns), ()

    upper = []
    lower = []
    names = []
    pending = None
    for i, cell in enumerate(columns):
        if cell not in widest:
            upper.append(TableCell(cell.text, rowspan=2))
            names.append(cell.text)
            continue
        if pending is not None:
            label, pending = pending, None
        else:
            if i + 1 == len(columns) or columns[i + 1] not in widest:
                return None
            middle = (cell.center + columns[i + 1].center) / 2
            candidates = [entry for entry in other if entry not in columns and abs(entry.center - middle) <= 7]
            if len(candidates) != 1:
                return None
            label = candidates[0].text
            upper.append(TableCell(label, colspan=2))
            pending = label
        lower.append(TableCell(cell.text))
        names.append(f"{label} {cell.text}")
    if len(upper) + sum(cell.colspan - 1 for cell in upper) != len(columns):
        return None
    if sum(map(len, header)) != len(upper) + len(lower):
        return None
    return columns, tuple(names), (tuple(upper), tuple(lower))


def _source_grid(layout, caption, header, bands, edges):
    aligned = _header_columns(header)
    if aligned is None:
        return None
    columns, names, header_rows = aligned
    body = []
    for band in bands:
        rows = _group_rows(band, columns)
        if rows is None:
            return None
        body.extend(rows)
    if len(body) < 2:
        return None
    extraction = " ".join(
        re.sub(r"[_^]\{([^{}]*)\}", r"\1", cell.text)
        for row in [*header, *(row for band in bands for row in band)] for cell in row
    )
    left, top, right, bottom = edges
    caption_text = re.sub(r"(?<=\w)-\n(?=\w)", "", "\n".join(cell.text for cell in caption))
    return SourceTable(names, tuple(body), extraction, header_rows,
                       (left, layout.height - bottom, right, layout.height - top),
                       " ".join(caption_text.split()))


def table_from_caption(layout, bbox):
    caption, rows = _caption_rows(layout, bbox)
    if not rows or len(rows[0]) < 2 or rows[0][0].y - caption[-1].y > 35:
        return None
    left, _, right, _ = bbox
    first_y = rows[0][0].y
    possible = sorted((rule for rule in layout.horizontal_rules
                       if left - 3 <= rule[0] < rule[2] <= right + 3), key=lambda rule: rule[1])
    starts = [rule for rule in possible if 0 < first_y - rule[1] < 9]
    if len(starts) == 1:
        start = starts[0]
        rules = [rule for rule in possible if rule[1] >= start[1]
                 and abs(rule[0] - start[0]) < 1 and abs(rule[2] - start[2]) < 1]
        bands = []
        last = start
        for rule in rules[1:]:
            band = [row for row in rows if last[1] < median(cell.y for cell in row) < rule[1]]
            if not band or band[0][0].y - last[1] > 13 or rule[1] - band[-1][0].y > 16:
                break
            if any(cell.x < start[0] - 1 or cell.right > start[2] + 1 for row in band for cell in row):
                break
            bands.append(band)
            last = rule
        if len(bands) >= 2:
            return _source_grid(layout, caption, bands[0], bands[1:], (start[0], start[1], start[2], last[1]))
        return None

    # An unruled grid needs a textual header and a repeated data baseline
    # anchored by both the header positions and numeric data.
    header = rows[0]
    if any(not re.search(r"[A-Za-z]", cell.text) for cell in header):
        return None
    body = []
    previous = header
    for row in rows[1:]:
        if len(row) != len(header) or row[0].y - previous[0].y > 22:
            break
        if not any(cell.text.strip() for cell in row[1:]):
            break
        body.append(row)
        previous = row
    if len(body) < 2 or not any(
        re.search(r"\d", cell.text) or len(cell.text.split()) >= 2
        for row in body for cell in row[1:]
    ):
        return None
    return _source_grid(layout, caption, [header], [[row] for row in body], (
        min(cell.x for row in [header, *body] for cell in row) - 1, first_y - 2,
        max(cell.right for row in [header, *body] for cell in row) + 1,
        max(cell.y + cell.height for cell in body[-1]),
    ))


def extraction_table_end(lines, index, table):
    """Reconcile the complete source grid against a bounded extraction span."""
    from phase1.publication import normalized

    def tokens(text):
        # ODL sometimes flattens a vertical label after its rows or combines
        # several rows into one paragraph. The PDF determines cell positions.
        return Counter(re.findall(r"[\w]+(?:\.\d+)?|[^\w\s]", text.translate(_TABLE_LIGATURES)))

    caption = normalized(lines[index])
    if not caption.startswith(table.caption):
        return None
    target = tokens(table.extraction_text)
    observed = tokens(caption[len(table.caption):])
    for end in range(index + 1, min(len(lines), index + 160) + 1):
        if observed == target:
            return end
        if observed - target or end == len(lines):
            break
        observed.update(tokens(normalized(lines[end])))
    return None
