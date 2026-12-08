"""Read source PDF text positions for independent table and formula evidence."""

import re
import subprocess
from dataclasses import dataclass
from html import escape
from pathlib import Path
from statistics import median
from xml.etree import ElementTree


@dataclass(frozen=True, slots=True)
class SourceText:
    text: str
    x: float
    y: float
    width: float
    height: float

    @property
    def center(self) -> float:
        return self.x + self.width / 2

    @property
    def right(self) -> float:
        return self.x + self.width


@dataclass(frozen=True, slots=True)
class PageLayout:
    height: float
    rows: tuple[tuple[SourceText, ...], ...]
    horizontal_rules: tuple[tuple[float, float, float], ...] = ()


@dataclass(frozen=True, slots=True)
class TableCell:
    text: str
    colspan: int = 1
    rowspan: int = 1


@dataclass(frozen=True, slots=True)
class SourceTable:
    headers: tuple[str, ...]
    rows: tuple[tuple[TableCell, ...], ...]

    extraction_text: str | None = None
    header_rows: tuple[tuple[TableCell, ...], ...] = ()
    bbox: tuple[float, float, float, float] | None = None
    caption: str | None = None

    def matches_extraction(self, text: str) -> bool:
        """Require the entire extracted span to agree with the positioned source grid."""
        if self.extraction_text is None:
            return False
        return table_extraction_glyphs(text) == table_extraction_glyphs(self.extraction_text)

    def markdown(self) -> str:
        if not self.header_rows and all(cell.colspan == cell.rowspan == 1 for row in self.rows for cell in row):
            rows = [self.headers, ("---",) * len(self.headers)]
            rows.extend(tuple(cell.text for cell in row) for row in self.rows)
            return "\n".join("| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |" for row in rows)
        def html_rows(rows, tag):
            def render_cell(cell):
                spans = "".join(f' {attr}="{size}"' for attr, size in (
                    ("colspan", cell.colspan), ("rowspan", cell.rowspan),
                ) if size > 1)
                return f"<{tag}{spans}>{escape(cell.text)}</{tag}>"
            return "\n".join("<tr>" + "".join(map(render_cell, row)) + "</tr>" for row in rows)

        header = html_rows(self.header_rows or (tuple(map(TableCell, self.headers)),), "th")
        return f"<table>\n<thead>{header}</thead>\n<tbody>\n" + html_rows(self.rows, "td") + "\n</tbody>\n</table>"


_TABLE_LIGATURES = str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"})


def table_extraction_glyphs(text: str) -> str:
    return re.sub(r"\s+", "", re.sub(r"(?m)^[-*+] +", "", text).translate(_TABLE_LIGATURES))


def read_page_layout(path: Path, page: int) -> PageLayout | None:
    """Use Poppler positions at source scale, independent of ODL and model output."""
    try:
        reply = subprocess.run(
            ["pdftohtml", "-xml", "-noroundcoord", "-i", "-stdout", "-zoom", "1",
             "-f", str(page), "-l", str(page), str(path.resolve())],
            capture_output=True, check=True, timeout=15,
        )
        xml_page = ElementTree.fromstring(reply.stdout).find("page")
        if xml_page is None:
            return None
        spans = [
            SourceText("".join(node.itertext()).strip(), float(node.attrib["left"]),
                       float(node.attrib["top"]), float(node.attrib["width"]), float(node.attrib["height"]))
            for node in xml_page.findall("text")
        ]
        height = float(xml_page.attrib["height"])
    except (OSError, subprocess.SubprocessError, ElementTree.ParseError, KeyError, ValueError):
        return None
    rows: list[list[SourceText]] = []
    last_center = -float("inf")
    for span in sorted((span for span in spans if span.text), key=lambda span: span.y + span.height / 2):
        vertical = span.y + span.height / 2
        if vertical - last_center > 5:
            rows.append([])
        rows[-1].append(span)
        last_center = vertical
    return PageLayout(height, tuple(tuple(sorted(row, key=lambda span: span.x)) for row in rows))


def text_rows_in_box(
    layout: PageLayout | None, bbox: tuple[float, ...] | list[float] | None,
) -> tuple[tuple[SourceText, ...], ...]:
    if layout is None or bbox is None or len(bbox) != 4:
        return ()
    left, bottom, right, top = bbox
    return tuple(
        spans for row in layout.rows
        if (spans := tuple(
            span for span in row
            if left - 2 <= span.x and span.right <= right + 2
            and layout.height - top - 2 <= span.y + span.height / 2 <= layout.height - bottom + 2
        ))
    )


def heading_prefix(layout: PageLayout | None, bbox: tuple[float, ...] | list[float] | None, text: str,
                   *, require_size_change: bool = False) -> str | None:
    rows = text_rows_in_box(layout, bbox)
    if len(rows) < 2:
        return None
    if require_size_change and min(span.height for span in rows[0]) < 1.2 * max(
        span.height for row in rows[1:] for span in row
    ):
        return None
    row_text = [" ".join(span.text for span in row) for row in rows]
    return row_text[0] if " ".join(" ".join(row_text).split()) == " ".join(text.split()) else None


def _row_y(row: tuple[SourceText, ...]) -> float:
    return median(span.y for span in row)


def _cell_text(spans: list[SourceText]) -> str:
    base_height = max(span.height for span in spans)
    base_y = median(span.y for span in spans if span.height >= base_height * .84)
    output = ""
    previous = None
    script = ""
    for span in spans:
        marker = ""
        if span.height < base_height * .81:
            if span.y < base_y - .6:
                marker = "^"
            elif span.y > base_y + .6:
                marker = "_"
        if script != marker:
            if script:
                output += "}"
            if marker:
                output += marker + "{"
        if previous is not None and span.x - previous.right > 1.25 and not marker:
            output += " "
        output += span.text
        script = marker
        previous = span
    if script:
        output += "}"
    return output


def _cells(row: tuple[SourceText, ...]) -> list[SourceText]:
    groups: list[list[SourceText]] = []
    for span in row:
        if not groups or span.x - groups[-1][-1].right > 7.5:
            groups.append([])
        groups[-1].append(span)
    return [
        SourceText(_cell_text(group), group[0].x, group[0].y, group[-1].right - group[0].x, group[0].height)
        for group in groups
    ]


def table_below_caption(layout: PageLayout | None, bbox: tuple[float, ...] | list[float] | None) -> SourceTable | None:
    if layout is None or bbox is None or len(bbox) != 4:
        return None
    left, bottom, right, _ = bbox
    top = layout.height - bottom
    rows: list[list[SourceText]] = []
    previous_y = top
    for line in layout.rows:
        y = _row_y(line)
        if y < top - 2:
            continue
        if y - previous_y > (34 if not rows else 21):
            break
        words = tuple(span for span in line if left - 3 <= span.x and span.right <= right + 3)
        if words:
            rows.append(_cells(words))
            previous_y = y
    measurement = re.compile(r"[+−-]?\d+(?:[.,]\d+)*%?\*?")
    data_start = next((i for i, row in enumerate(rows) if len(row) > 1 and any(
        re.search(r"\d", cell.text) for cell in row[1:]
    )), 0)
    if data_start == 0 and len(rows) >= 3:
        # A numeric-only row can label the measures when its stub is absent
        # and the following rows introduce a separate, aligned stub column.
        body_rows = [row for row in rows[1:] if len(row) > 1]
        if (len(body_rows) >= 2 and len(rows[0]) >= 2
            and all(measurement.fullmatch(cell.text) for cell in rows[0])
            and all(len(row) == len(rows[0]) + 1 and row[0].right < rows[0][0].x for row in body_rows)):
            data_start = 1
    if not data_start or len(rows) - data_start < 2:
        return None
    body = rows[data_start:]
    sample = max(body, key=len)
    if len(sample) < 2:
        return None
    centers = [cell.center for cell in sample]
    if any(b - a < 15 for a, b in zip(centers, centers[1:])):
        return None
    headings: list[list[str]] = [[] for _ in centers]
    grouped = [(i, (a + b) / 2) for i, (a, b) in enumerate(zip(centers, centers[1:])) if i > 0]
    for row in rows[:data_start]:
        for cell in row:
            if abs(cell.x - sample[0].x) < 4:
                headings[0].append(cell.text)
                continue
            group = next((i for i, center in grouped if abs(center - cell.center) < 5), None)
            if group is not None:
                headings[group].append(cell.text)
                headings[group + 1].append(cell.text)
            else:
                nearest = min(range(1, len(centers)), key=lambda i: abs(centers[i] - cell.center))
                headings[nearest].append(cell.text)
    if any(not parts for parts in headings[1:]):
        return None
    if not headings[0]:
        headings[0] = [""]
    result_rows: list[tuple[TableCell, ...]] = []
    for row in body:
        if len(row) == 1 and row[0].text.strip():
            result_rows.append((TableCell(row[0].text, len(centers)),))
            continue
        if len(row) < 2 or abs(row[0].x - sample[0].x) > 4:
            return None
        placed: dict[int, TableCell] = {0: TableCell(row[0].text)}
        next_column = 1
        for cell in row[1:]:
            group = next((i for i, center in grouped if abs(center - cell.center) < 5), None)
            column = group if group is not None else min(range(1, len(centers)), key=lambda i: abs(centers[i] - cell.center))
            width = 2 if group is not None else 1
            if column < next_column or (width == 1 and abs(centers[column] - cell.center) > 12):
                return None
            placed[column] = TableCell(cell.text, width)
            next_column = column + width
        result_rows.append(tuple(
            placed.get(i, TableCell("")) for i in range(len(centers))
            if i == 0 or placed.get(i - 1, TableCell("")).colspan == 1
        ))
    extraction_text = " ".join(re.sub(r"[_^]\{([^{}]*)\}", r"\1", cell.text) for row in rows for cell in row)
    return SourceTable(tuple(" ".join(parts) for parts in headings), tuple(result_rows), extraction_text)


def table_above_caption(layout: PageLayout | None, bbox) -> SourceTable | None:
    """Read a grid bounded by its following caption and a gap above the header."""
    if not text_rows_in_box(layout, bbox):
        return None
    caption_y = layout.height - bbox[3]
    preceding = []
    next_y = caption_y
    for row in reversed(layout.rows):
        y = _row_y(row)
        if y >= caption_y - 2:
            continue
        if next_y - y > (45 if not preceding else 23):
            break
        preceding.append(_cells(row))
        next_y = y
    grid = list(reversed(preceding))
    if len(grid) < 3 or len(grid[0]) < 2:
        return None
    extraction_text = " ".join(re.sub(r"[_^]\{([^{}]*)\}", r"\1", cell.text) for row in grid for cell in row)
    header = list(grid[0])
    alignments = []
    body = []
    for row in grid[1:]:
        if len(row) == len(header):
            if not any(char.isdecimal() for cell in row for char in cell.text):
                return None
            if not alignments:
                alignments = [{
                    side for side in ("x", "right") if abs(getattr(h, side) - getattr(cell, side)) <= 3
                } for h, cell in zip(header, row, strict=True)]
            for sides, h, cell in zip(alignments, header, row, strict=True):
                sides.intersection_update(side for side in ("x", "right") if abs(getattr(h, side) - getattr(cell, side)) <= 3)
            if not all(alignments):
                return None
            body.append([cell.text for cell in row])
        elif not body:
            for cell in row:
                matches = [i for i, h in enumerate(header) if abs(cell.right - h.right) <= 3]
                if len(matches) != 1:
                    return None
                i = matches[0]
                h = header[i]
                header[i] = SourceText(h.text + " " + cell.text, h.x, h.y, h.width, h.height)
        elif len(row) == 1 and abs(row[0].x - header[-1].x) <= 3 and "x" in alignments[-1]:
            body[-1][-1] += " " + row[0].text
        else:
            return None
    if len(body) < 2:
        return None
    return SourceTable(
        tuple(cell.text for cell in header), tuple(tuple(TableCell(cell) for cell in row) for row in body),
        extraction_text=extraction_text,
    )
