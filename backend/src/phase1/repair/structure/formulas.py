"""Verify positional encoding equations without discarding mathematical grouping."""

import re

from phase1.repair.structure.layout import PageLayout, SourceText, text_rows_in_box

# The flattened ODL form loses scripts but retains the complete glyph sequence.
_FLAT_EQUATION = re.compile(
    r"PE\(pos,(2i(?:\+1)?)\)=(sin|cos)\(pos/100002i/(d(?:model)?)\)"
)
_DIMENSION = r"(?:d_\{model\}|d)"
_EXPONENT = rf"(?:2i/{_DIMENSION}|\\frac\{{2i\}}\{{{_DIMENSION}\}})"
_POWER = rf"10000\^(?:\{{{_EXPONENT}\}}|\({_EXPONENT}\))"
_ARGUMENT = rf"(?:pos/(?:{_POWER}|\({_POWER}\))|\\frac\{{pos\}}\{{{_POWER}\}})"
_EQUATION = re.compile(
    rf"PE(?:_\{{(\()?pos,(2i(?:\+1)?)(?(1)\))\}}|\(pos,(2i(?:\+1)?)\))="
    rf"\\?(sin|cos)\(({_ARGUMENT})\)"
)
_MATH_WRAPPER = re.compile(
    r"\\(?:begin|end)\{(?:aligned|align\*?|gathered|gather\*?)\}|"
    r"\\(?:quad|qquad|left|right|[Bb]igg?[lr]?)(?![A-Za-z])|\\[\[\](),;! :]|\\\\|\$|&"
)
_FONT_WRAPPER = re.compile(r"\\(?:text|mathrm|mathit|operatorname)\{(PE|sin|cos|model|pos)\}")


def extracted_equations(text: str) -> tuple[tuple[str, str, str], ...]:
    flat = re.sub(r"\s+|#", "", text)
    matches = tuple(_FLAT_EQUATION.finditer(flat))
    if not matches or "".join(match[0] for match in matches) != flat:
        return ()
    return tuple(match.groups() for match in matches)


def proposal_equations(text: str) -> tuple[tuple[str, str, str], ...]:
    text = _FONT_WRAPPER.sub(r"\1", text)
    text = re.sub(r"\\(?:dfrac|tfrac)(?![A-Za-z])", r"\\frac", text)
    text = re.sub(r"(?<=2)\s*(?:\\cdot(?![A-Za-z])|·)\s*(?=i)", "", text)
    text = re.sub(r"\s+", "", _MATH_WRAPPER.sub("", text))
    matches = tuple(_EQUATION.finditer(text))
    if not matches or re.sub(r"[,;]+", "", _EQUATION.sub("", text)):
        return ()
    return tuple(
        (match[2] or match[3], match[4], "dmodel" if "model" in match[5] else "d")
        for match in matches
    )


def _scripted_row(row: tuple[SourceText, ...]) -> str:
    text = ""
    levels = [row[0]]
    for span in row:
        while len(levels) > 1 and span.height > levels[-1].height * 1.2:
            text += "}"
            levels.pop()
        parent = levels[-1]
        if span.height < parent.height * .81:
            center = span.y + span.height / 2
            parent_center = parent.y + parent.height / 2
            text += "^{" if center < parent_center else "_{"
            levels.append(span)
        text += span.text
    return text + "}" * (len(levels) - 1)


def source_equations(
    layout: PageLayout | None, bbox: tuple[float, ...] | list[float] | None,
) -> tuple[tuple[str, str, str], ...]:
    rows = text_rows_in_box(layout, bbox)
    return proposal_equations(";".join(_scripted_row(row) for row in rows))


def display_equations(equations: tuple[tuple[str, str, str], ...]) -> str:
    return "\n\n".join(
        f"$$\nPE_{{(pos,{index})}} = \\{function}(pos/10000^{{2i/{dimension.replace('dmodel', 'd_{model}')}}})\n$$"
        for index, function, dimension in equations
    )
