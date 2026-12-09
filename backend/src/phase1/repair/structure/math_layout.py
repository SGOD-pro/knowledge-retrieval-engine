"""Recover a single source-ruled fraction when every glyph has a clear role."""

import re


def _center(span):
    return span.y + span.height / 2


def _term(spans, baseline_height):
    full = [span for span in spans if span.height >= .84 * baseline_height]
    scripts = [span for span in spans if span not in full]
    if len(full) != 1 or len(scripts) > 1 or not re.fullmatch(r"[A-Za-z0-9]+", full[0].text):
        return None
    base = full[0]
    if not scripts:
        return base.text
    script = scripts[0]
    if not re.fullmatch(r"[A-Za-z0-9]+", script.text) or abs(script.x - base.right) > 2:
        return None
    offset = _center(script) - _center(base)
    if abs(offset) < 2:
        return None
    marker = "^" if offset < 0 else "_"
    return f"{base.text}{marker}{{{script.text}}}"


def recover_fraction(layout, label, spans):
    rules = [(left, y, right) for left, y, right in layout.math_rules
             if abs(y - _center(label)) <= 1]
    for left, y, right in rules:
        # The PDF vector bar must span both terms. There may be a second,
        # shorter stroke over a radical inside the denominator.
        inner = [span for span in spans if left - .4 <= span.x and span.right <= right + .4]
        outer = [span for span in spans if span not in inner]
        prefix = [span for span in outer if span.right < left]
        suffix = [span for span in outer if span.x > right]
        if len(prefix) + len(suffix) != len(outer) or not prefix or not suffix:
            continue
        if any(abs(_center(span) - _center(label)) > 1 for span in outer):
            continue
        before = "".join(span.text for span in sorted(prefix, key=lambda span: span.x))
        after = "".join(span.text for span in sorted(suffix, key=lambda span: span.x))
        if "=" not in before or not before.endswith("(") or not after.startswith(")"):
            continue
        numerator = [span for span in inner if _center(span) < y and span.text != "√"]
        denominator = [span for span in inner if _center(span) > y and span.text != "√"]
        radicals = [span for span in inner if span.text == "√"]
        if len(numerator) + len(denominator) + len(radicals) != len(inner):
            continue
        top = _term(numerator, label.height)
        bottom = _term(denominator, label.height)
        if not top or not bottom or len(radicals) > 1:
            continue
        if radicals:
            radical = radicals[0]
            if not any(
                abs(start - radical.right) <= 1 and y < bar_y < min(span.y for span in denominator)
                and end >= max(span.right for span in denominator)
                for start, bar_y, end in layout.math_rules
            ):
                continue
            bottom = rf"\sqrt{{{bottom}}}"
        return rf"$${before}\frac{{{top}}}{{{bottom}}}{after}$$"
    return None
