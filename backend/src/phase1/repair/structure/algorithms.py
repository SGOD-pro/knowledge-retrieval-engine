"""Read algorithm regions from independently positioned page text."""

import re

from phase1.repair.structure.layout import text_rows_in_box

_INPUT = re.compile(r"^(?:Input|Require|Given)\s*:", re.I)
_RETURN = re.compile(r"^(?:Return\b|Output\s*:)", re.I)


def algorithm_rows(layout, box, heading, independent_text):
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
