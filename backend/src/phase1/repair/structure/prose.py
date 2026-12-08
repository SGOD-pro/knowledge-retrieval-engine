"""Source-position checks for prose, algorithms, and page furniture."""

import re
from itertools import pairwise

from phase1.publication import active_lines, normalized
from phase1.repair.structure.layout import text_rows_in_box

_FOOTNOTE = re.compile(r"^(?:[*†‡§]|\[\d+\]\s+\S|\d+\s+[A-Z]|Copyright\b|Provided proper attribution\b|©)", re.I)
_ALGORITHM = re.compile(r"^Algorithm\s+\d+\b", re.I)
_INPUT = re.compile(r"^(?:Input|Require|Given)\s*:", re.I)
_RETURN = re.compile(r"^(?:Return\b|Output\s*:)", re.I)
_PROSE_MARKER = re.compile(r"^(?:#|[>*+\-`~!|<]|\d+[.)]\s)")
_TERMINAL = re.compile(r"[.!?:;\"')\]”]$")


def _plain_rows(layout, box):
    rows = []
    for row in text_rows_in_box(layout, box):
        line = row[0].text
        for previous, span in zip(row, row[1:]):
            joins_hyphen = span.x - previous.right <= 2 and (
                line.endswith("-") or span.text.startswith("-")
            )
            line += ("" if joins_hyphen else " ") + span.text
        rows.append(line)
    return rows


def _union(boxes):
    left, bottom, right, top = zip(*boxes)
    return [min(left), min(bottom), max(right), max(top)]


def _continuation(previous, following, layouts):
    first, second = (block["bbox"] for block in (previous, following))
    p, q = previous["page"], following["page"]
    if p not in layouts or q not in layouts or abs(first[0] - second[0]) > 3:
        return False
    old_rows = text_rows_in_box(layouts[p], first)
    new_rows = text_rows_in_box(layouts[q], second)
    if not old_rows or not new_rows:
        return False
    prior_line = old_rows[-1]
    next_line = new_rows[0]
    if abs(prior_line[0].x - next_line[0].x) > 3 or first[2] - prior_line[-1].right > 12:
        return False
    leading = max(span.height for span in prior_line)
    if p == q:
        gap = next_line[0].y - prior_line[0].y
        return leading * .6 <= gap <= leading * 1.65
    if q != p + 1 or first[1] > layouts[p].height * .16 or second[3] < layouts[q].height * .78:
        return False
    # Running text near the sheet margins does not delimit a paragraph.
    tail = (first[0], layouts[p].height * .08, first[2], first[1] - 5)
    head = (second[0], second[3] + 5, second[2], layouts[q].height * .91)
    return not text_rows_in_box(layouts[p], tail) and not text_rows_in_box(layouts[q], head)


def _algorithm_rows(layout, box, heading, independent_text):
    if layout is None or not box:
        return ()
    header = text_rows_in_box(layout, box)
    if not header or heading != " ".join(" ".join(span.text for span in row) for row in header):
        return ()
    after = layout.rows[layout.rows.index(next(row for row in layout.rows if header[-1][0] in row)) + 1:]
    if not after:
        return ()
    start_x = after[0][0].x
    prev_y = header[-1][0].y
    output = []
    for row in after[:60]:
        x, y = row[0].x, row[0].y
        pieces = []
        previous = None
        for span in row:
            if (
                previous and previous.text == "6" and span.text == "="
                and abs(previous.x - span.x) < .1 and "⁄=" in independent_text
            ):
                pieces[-1] = "≠"
            else:
                if previous and span.x - previous.right > .8:
                    pieces.append(" ")
                pieces.append(span.text)
            previous = span
        text = "".join(pieces)
        if y - prev_y > 1.8 * max(span.height for span in row) or x < start_x - 2:
            break
        if not output and not _INPUT.match(text):
            return ()
        indent = max(0, round((x - start_x) / 6))
        output.append(" " * indent + text)
        if _RETURN.match(text) and indent == 0:
            return output
        prev_y = y
    return ()


def source_structure_proposals(lines, blocks, anchors, page_layout, proposal, glyphs, page_texts):
    active = dict(active_lines(lines))
    entries = sorted(anchors.items())

    def text(value):
        return " ".join(glyphs(value).split())

    def same(block, line):
        return text(block.get("content") or "") == text(line)

    def coords(block):
        return block.get("bbox") if len(block.get("bbox") or ()) == 4 else None

    def layout(page):
        if page not in layouts:
            layouts[page] = page_layout(page)
        return layouts[page]

    layouts = {}
    first_page_headings = [
        (index, block) for index, block in entries if block.get("page") == 1
        and block["type"] == "heading" and coords(block) and index in active
    ]
    for left, right in pairwise(first_page_headings):
        side_line, side = left
        title_line, title = right
        page = layout(1)
        if (page is None or side.get("level") != "Doctitle" or title.get("level") != "Subtitle"
            or side["bbox"][2] > title["bbox"][0] or title["bbox"][1] < page.height * .72):
            continue
        side_text, title_text = normalized(lines[side_line]), normalized(lines[title_line])
        side_spans = [span for row in text_rows_in_box(page, side["bbox"]) for span in row]
        title_spans = [span for row in text_rows_in_box(page, title["bbox"]) for span in row]

        def letters(value):
            return re.sub(r"[\s-]", "", text(value))

        if (len(side_spans) != 1 or side_spans[0].width > 1 or text(side_spans[0].text) != text(side_text)
            or letters("".join(span.text for span in title_spans)) != letters(title_text)):
            continue
        for index, block, kind, value in (
            (side_line, side, "sidenote", side_text), (title_line, title, "heading", title_text),
        ):
            ident = str(block["id"])
            replacement = f"# {value}" if kind == "heading" else value
            yield proposal(
                "R09", ident, kind, index, index + 1, replacement + "\n", 1,
                "source_title_and_margin_label", 89,
                {ident: {"type": kind, "content": value, "source_block_ids": [block["id"]],
                         "repair_rule": "R09", "_repair_origin": index, **({"level": 1} if kind == "heading" else {})}},
            )
        break

    claimed_algorithm = set()
    for start, block in entries:
        if start not in active or not _ALGORITHM.match(normalized(lines[start])):
            continue
        heading = text(normalized(lines[start]))
        rows = _algorithm_rows(layout(block.get("page")), coords(block), heading, page_texts.get(block.get("page"), ""))
        if not rows:
            continue
        expected = re.sub(r"\s+", "", glyphs("".join(rows)))
        for end in range(start + 1, min(start + 60, len(lines))):
            if end not in active:
                break
            body = "".join(lines[start + 1:end + 1])
            observed = re.sub(r"\s+", "", glyphs(body))
            # ODL can omit the slash from a source overprint. The positioned
            # overlay and the independent text must both identify that operator.
            allowed = expected.replace("≠", "=") if "⁄=" in page_texts.get(block.get("page"), "") else expected
            if observed in (expected, allowed):
                source = [item for index, item in entries if start <= index <= end]
                if any(item.get("parent_id") != block.get("parent_id") for item in source):
                    break
                ident = str(block["id"])
                code = "\n".join(glyphs(row) for row in rows)
                yield proposal(
                    "R13", ident, "algorithm", start, end + 1, f"{heading}\n\n```text\n{code}\n```\n",
                    block.get("page"), "source_pseudocode_preserved", 88,
                    {ident: {"type": "algorithm", "content": heading, "pseudocode": code,
                             "source_block_ids": [item["id"] for item in source],
                             "repair_rule": "R13", "_repair_origin": start}},
                    tuple(str(item["id"]) for item in source[1:]),
                )
                claimed_algorithm.update(range(start, end + 1))
                break
            if not expected.startswith(observed) and not allowed.startswith(observed):
                break

    # A continuation needs exact anchors, independent glyph agreement, and a
    # matching baseline and column. Footnotes and captions are hard boundaries.
    positions = {str(block["id"]): i for i, block in enumerate(blocks)}
    chain = []

    def merge():
        if len(chain) < 2:
            return None
        start, first = chain[0]
        end, _ = chain[-1]
        ident = str(first["id"])
        source_ids = [item["id"] for _, item in chain]
        pages = list(dict.fromkeys(item["page"] for _, item in chain))
        cross_page = len(pages) > 1
        rule = "R04" if cross_page else "R03"
        parts = []
        spans = []
        offset = 0
        for index, item in chain:
            part = text(lines[index])
            parts.append(part)
            spans.append({"id": item["id"], "page": item["page"], "bbox": item["bbox"],
                          "start": offset, "end": offset + len(part)})
            offset += len(part) + 1
        content = " ".join(parts)
        has_intervening = any(
            line.strip()
            for idx_c in range(len(chain) - 1)
            for line in lines[chain[idx_c][0] + 1:chain[idx_c + 1][0]]
        )
        tails = tuple((index, index + 1, "") for index, _ in chain[1:]) if has_intervening else ()
        return proposal(
            rule, ident, "paragraph", start, start + 1 if tails else end + 1, content + "\n",
            first["page"], "source_paragraph_join", 85,
            {ident: {"content": content, "source_block_ids": source_ids, "source_pages": pages,
                     "source_spans": spans,
                     "bbox": first["bbox"] if cross_page else _union([item["bbox"] for _, item in chain]),
                     "repair_rule": rule, "_repair_origin": start}},
            tuple(str(source_id) for source_id in source_ids[1:]), extra_edits=tails,
        )

    _FLOATING_INTERVENING = {"figure", "image", "picture", "table", "caption", "algorithm"}

    def can_merge(a, b):
        i, first = a
        j, second = b
        if (
            i not in active or j not in active or i in claimed_algorithm or j in claimed_algorithm
            or first.get("parent_id") != second.get("parent_id")
        ):
            return False
        pos_a = positions[str(first["id"])]
        pos_b = positions[str(second["id"])]
        if pos_b <= pos_a:
            return False
        if pos_b > pos_a + 1:
            intervening = blocks[pos_a + 1:pos_b]
            for mid in intervening:
                mtype = mid.get("type")
                mcontent = (mid.get("content") or "").strip()
                is_footnote = mtype == "paragraph" and bool(_FOOTNOTE.match(mcontent))
                if mtype not in _FLOATING_INTERVENING and not mid.get("exclusion_reason") and not is_footnote:
                    return False
        for index, item in (a, b):
            value = lines[index].strip()
            if (
                item["type"] != "paragraph" or not coords(item) or not value
                or _FOOTNOTE.match(value) or _PROSE_MARKER.match(value) or _ALGORITHM.match(value)
                or not same(item, value)
            ):
                return False
        if _TERMINAL.search(lines[i].strip()) or not lines[j].strip()[0].islower():
            return False
        for index, item in (a, b):
            source = _plain_rows(layout(item["page"]), item["bbox"])
            if text(" ".join(source)) != text(lines[index]):
                return False
        return _continuation(first, second, layouts)

    for entry in entries:
        e_idx, e_blk = entry
        e_type = e_blk.get("type")
        e_val = lines[e_idx].strip() if e_idx < len(lines) else ""
        is_floating = (
            e_type in _FLOATING_INTERVENING
            or bool(e_blk.get("exclusion_reason"))
            or (e_type == "paragraph" and bool(_FOOTNOTE.match(e_val)))
        )
        if chain and is_floating:
            continue
        if chain and not can_merge(chain[-1], entry):
            if changes := merge():
                yield changes
            chain.clear()
        if not is_floating:
            chain.append(entry)
    if changes := merge():
        yield changes

    # Repetition alone is insufficient. The source text must occupy the
    # same running margin on three separate physical pages.
    repetitions = {}
    for index, block in entries:
        if not coords(block) or block["type"] not in {"heading", "paragraph"}:
            continue
        value = lines[index].strip()
        if not 3 <= len(value) <= 80 or not same(block, normalized(value)):
            continue
        repetitions.setdefault(text(normalized(value)), []).append((index, block))
    for value, candidates in repetitions.items():
        if len({block.get("page") for _, block in candidates}) < 3:
            continue
        margins = {"top": [], "bottom": []}
        for index, block in candidates:
            page = layout(block.get("page"))
            if page is None or text(" ".join(_plain_rows(page, block["bbox"]))) != value:
                continue
            _, bottom, _, top = block["bbox"]
            if bottom >= page.height * .9:
                margins["top"].append((index, block))
            elif top <= page.height * .08:
                margins["bottom"].append((index, block))
        for matches in margins.values():
            if len({block["page"] for _, block in matches}) < 3:
                continue
            for index, block in matches:
                ident = str(block["id"])
                yield proposal(
                    "R09", ident, "page_furniture", index, index + 1, "", block["page"],
                    "source_running_header_footer", 82,
                    {ident: {"running_header_footer": True, "exclusion_reason": "source_running_header_footer",
                             "repair_rule": "R09", "source_block_ids": [block["id"]]}},
                )
