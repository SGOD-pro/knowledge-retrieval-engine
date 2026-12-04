"""Table projections for native grids and existing Markdown artifacts."""

from dataclasses import dataclass
from html import escape
from html.parser import HTMLParser
import re


@dataclass(frozen=True)
class MarkdownTable:
    start: int
    end: int
    content: str
    headers: list
    rows: list
    grid_verified: bool


class _HTMLTable(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.headers = []
        self.row = []
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        if tag in {"th", "td"}:
            spans = dict(attrs)
            self.cell = {"text": "", "colspan": _span(spans, "colspan"), "rowspan": _span(spans, "rowspan")}
        elif tag == "br" and self.cell is not None:
            self.cell["text"] += "\n"

    def handle_data(self, data):
        if self.cell is not None:
            self.cell["text"] += data

    def handle_endtag(self, tag):
        if tag in {"th", "td"} and self.cell is not None:
            self.row.append(self.cell)
            self.cell = None
        elif tag == "tr" and self.row:
            self.rows.append(self.row)
        elif tag == "thead":
            self.headers, self.rows = self.rows, []


def _span(cell, name):
    value = cell.get(name, 1)
    return int(value) if str(value).isascii() and str(value).isdigit() and len(str(value)) < 5 and int(value) > 0 else 1


def markdown_tables(lines, active_lines):
    """Read existing table rows, including empty cells and literal escaped pipes."""
    tables = []
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        if index not in active_lines or not line.startswith(("|", "<table>")):
            index += 1
            continue
        start = index
        if line.startswith("<table>"):
            while index < len(lines) and "</table>" not in lines[index]:
                index += 1
            if index == len(lines):
                break
            index += 1
            content = "\n".join(lines[start:index]).strip()
            table = _HTMLTable()
            table.feed(content)
            tables.append(MarkdownTable(start, index, content, table.headers, table.rows, bool(table.rows)))
            continue
        cells = []
        while index < len(lines) and index in active_lines and lines[index].strip().startswith("|"):
            row = lines[index].strip()[1:]
            row = re.sub(r"(?<!\\)\|$", "", row)
            cells.append([cell.strip() for cell in re.split(r"(?<!\\)\|", row)])
            index += 1
        if len(cells) < 2 or not all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells[1]):
            continue
        headers = cells[0]
        rows = [[{"text": value.replace(r"\|", "|")} for value in row] for row in cells[2:]]
        # Markdown cannot identify original merged cells or split composite OCR cells.
        tables.append(MarkdownTable(start, index, "\n".join(lines[start:index]), headers, rows, False))
    return tables


def native_table_markdown(block):
    """Render the supplied native grid without introducing a header or expanding merged cells."""
    def render_cell(cell, tag):
        data = cell if isinstance(cell, dict) else {"text": cell}
        spans = "".join(f' {name}="{_span(data, name)}"' for name in ("rowspan", "colspan") if _span(data, name) > 1)
        text = data.get("text", data.get("content"))
        text = "" if text is None else escape(str(text)).replace("\n", "<br>")
        return f"<{tag}{spans}>{text}</{tag}>"

    def render_rows(rows, tag):
        return "\n".join("<tr>" + "".join(render_cell(cell, tag) for cell in row) + "</tr>" for row in rows)

    headers = block.get("headers") or []
    rows = block.get("rows")
    if not isinstance(rows, (list, tuple)) or not rows or any(not isinstance(row, (list, tuple)) for row in rows):
        return None
    if headers and not isinstance(headers[0], (list, tuple)):
        headers = [headers]
    header = f"<thead>\n{render_rows(headers, 'th')}\n</thead>\n" if headers else ""
    return f"<table>\n{header}<tbody>\n{render_rows(rows, 'td')}\n</tbody>\n</table>"
