"""Associate broken figure labels with captions on the same physical page."""

from collections import defaultdict
from dataclasses import dataclass
import re

from phase1.page_audit import ShortLineRun

_ATTENTION_PANEL_LABEL = re.compile(r"(?:Attention)?Input-Input(?:Visualizations)?Layer(\d+)", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class FragmentFigure:
    caption_line: int
    caption: str
    runs: tuple[ShortLineRun, ...]
    labels: tuple[int, ...]

    @property
    def covered_ranges(self) -> tuple[tuple[int, int], ...]:
        return tuple((run.start_line, run.end_line) for run in self.runs) + tuple(
            (line, line + 1) for line in self.labels
        )


def group_figure_fragments(
    runs: list[ShortLineRun],
    captions: dict[int, list[tuple[int, str]]],
    page_text: dict[int, str],
    lines: list[str],
) -> dict[int, FragmentFigure]:
    """Coalesce panels only when their following caption is confirmed in the PDF text."""
    confirmed = {
        page: {line for line, caption in entries if " ".join(caption.split()) in " ".join(page_text.get(page, "").split())}
        for page, entries in captions.items()
    }
    groups: dict[tuple[int, str], list[ShortLineRun]] = defaultdict(list)
    for run in runs:
        if run.page is None:
            continue
        following = next((row for row in captions.get(run.page, ()) if row[0] >= run.end_line), None)
        if following and following[0] in confirmed.get(run.page, ()):
            groups[following].append(run)

    figures = {}
    for (line, caption), panels in groups.items():
        labels = []
        for panel in panels:
            before = panel.start_line - 1
            while before >= 0 and not lines[before].strip():
                before -= 1
            if before < 0 or not lines[before].startswith("#"):
                continue
            label = _ATTENTION_PANEL_LABEL.fullmatch("".join(lines[before].lstrip("#").split()))
            if label and re.search(rf"Input-Input\s+Layer\s*{label[1]}\b", page_text.get(panel.page or 0, "")):
                labels.append(before)
        figures[panels[0].start_line] = FragmentFigure(line, caption, tuple(panels), tuple(labels))
    return figures
