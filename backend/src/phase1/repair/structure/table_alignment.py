"""Verify rectangular table rows using native PDF text positions and saved cells."""

import re
import unicodedata
from collections import Counter
from html import unescape

from phase1.repair.structure.caption_tables import _cells
from phase1.repair.structure.layout import text_rows_in_box


def _glyphs(text):
    text = re.sub(r"<br\s*/?>", " ", unescape(text), flags=re.I)
    return "".join(unicodedata.normalize("NFKC", text).split())


def _rectangular_grid(grid, table):
    """Require an aligned source grid and exact agreement in each saved column."""
    width = len(table.headers)
    if width < 2 or len(grid) < 2 or any(len(row) != width for row in grid):
        return None
    if any(len(row) != width for row in table.rows):
        return None

    source_columns = list(zip(*grid, strict=True))
    observed_columns = list(zip(*table.rows, strict=True)) if table.rows else []
    if not observed_columns:
        return None
    for index, column in enumerate(source_columns):
        centers = [cell.center for cell in column]
        if max(centers) - min(centers) > 7:
            return None
        if _glyphs(column[0].text) != _glyphs(table.headers[index]):
            return None
        expected = _glyphs(" ".join(cell.text for cell in column[1:]))
        observed = _glyphs(" ".join(cell["text"] for cell in observed_columns[index]))
        if expected != observed:
            return None

    return {
        "headers": [cell.text for cell in grid[0]],
        "rows": [[{"text": cell.text} for cell in row] for row in grid[1:]],
        "table_provenance": "source_positions",
        "grid_verified": True,
    }


def _sparse_grouped_grid(grid, table):
    """Recover centered variant labels and wide cells in a consistently aligned grid."""
    def words(text):
        text = re.sub(r"<br\s*/?>", " ", unescape(text), flags=re.I)
        text = re.sub(r"[_{}^]", "", unicodedata.normalize("NFKC", text))
        return Counter(re.findall(r"[\w.]+", text))

    saved = " ".join(table.headers + [cell["text"] for row in table.rows for cell in row])
    if words(saved) != words(" ".join(cell.text for row in grid for cell in row)):
        return None
    base = max(range(len(grid)), key=lambda row: len(grid[row]))
    if not 1 <= base <= 2 or len(grid[base]) < 6:
        return None
    centers = [cell.center for cell in grid[base]]
    if any(b - a < 12 for a, b in zip(centers, centers[1:])):
        return None

    def column(cell):
        idx = min(range(len(centers)), key=lambda i: abs(cell.center - centers[i]))
        return idx if abs(cell.center - centers[idx]) <= 5 else None

    headers = [[] for _ in centers]
    for row in grid[:base]:
        for cell in row:
            idx = column(cell)
            if idx is None:
                return None
            headers[idx].append(cell.text)
    if any(not header for header in headers[1:]):
        return None

    labels = []
    rows = []
    baselines = []
    for row in grid[base:]:
        cells = [None] * len(centers)
        wide = []
        for cell in row:
            idx = column(cell)
            if idx == 0 and re.fullmatch(r"\([A-Z]\)", cell.text):
                labels.append(cell)
            elif sum(cell.x < center < cell.right for center in centers) >= 3:
                wide.append(cell)
            elif idx is None or cells[idx] is not None:
                return None
            else:
                cells[idx] = {"text": cell.text}
        if not any(cells):
            if len(row) != 1 or not labels or labels[-1] != row[0]:
                return None
            continue
        # The two consistently populated trailing measures identify data rows.
        if not all(cells[i] and re.fullmatch(r"\d+(?:\.\d+)?", cells[i]["text"]) for i in (-2, -3)):
            return None
        for cell in wide:
            covered = [i for i, center in enumerate(centers) if cell.x < center < cell.right]
            first, last = covered[0], covered[-1]
            while first > 1 and cells[first - 1] is None:
                first -= 1
            while last < len(cells) - 2 and cells[last + 1] is None:
                last += 1
            if first == 0 or any(cells[first:last + 1]):
                return None
            left = (centers[first - 1] + centers[first]) / 2
            right = (centers[last] + centers[last + 1]) / 2
            if cell.x < left or cell.right > right or abs(cell.center - (left + right) / 2) > 8:
                return None
            cells[first:last + 1] = [{"text": cell.text, "colspan": last - first + 1}] + [False] * (last - first)
        baselines.append(row[-1].y)
        rows.append(cells)

    start = 1
    for label in labels:
        ends = [i for i in range(start, len(rows)) if abs((baselines[start] + baselines[i]) / 2 - label.y) <= 1]
        if len(ends) != 1:
            return None
        stop = ends[0] + 1
        if any(row[0] for row in rows[start:stop]):
            return None
        rows[start][0] = {"text": label.text, **({"rowspan": stop - start} if stop - start > 1 else {})}
        for row in rows[start + 1:stop]:
            row[0] = False
        start = stop
    if not labels or any(row[0] is None for row in rows[start:]):
        return None

    return {
        "headers": [" ".join(parts) for parts in headers],
        "rows": [[cell or {"text": ""} for cell in row if cell is not False] for row in rows],
        "table_provenance": "source_positions",
        "grid_verified": True,
    }


def recover_table_grid(layout, bbox, table):
    grid = [_cells(row) for row in text_rows_in_box(layout, bbox)]
    if len(grid) < 2:
        return None
    return _rectangular_grid(grid, table) or _sparse_grouped_grid(grid, table)
