"""Associate broken figure labels with captions on the same physical page."""

import re
from collections import defaultdict
from dataclasses import dataclass

from phase1.audit.pages import ShortLineRun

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


def group_geometric_image_fragments(blocks, max_vertical_gap: float = 240.0):
    """Group multiple image fragments above a shared Figure caption on the same page."""
    captions = [
        block for block in blocks
        if block.get("page") is not None and len(block.get("bbox") or ()) == 4
        and re.match(r"^Figure\s+\d+\s*[:.]", (block.get("content") or "").strip(), re.IGNORECASE)
    ]
    groups = {}
    claimed = set()
    for caption in sorted(captions, key=lambda block: -block["bbox"][3]):
        page = caption["page"]
        left, _, right, top = caption["bbox"]
        ceiling = min(
            (other["bbox"][1] for other in captions if other["page"] == page and other["bbox"][1] > top
             and left < other["bbox"][2] and other["bbox"][0] < right),
            default=top + max_vertical_gap,
        )
        members = [
            block for block in blocks
            if block.get("type") in {"image", "figure", "picture"} and block.get("page") == page
            and block["id"] not in claimed and not block.get("exclusion_reason")
            and len(box := block.get("bbox") or ()) == 4
            and top <= box[1] <= box[3] <= min(ceiling, top + max_vertical_gap)
            and left - 24 <= box[0] <= box[2] <= right + 24
        ]
        if len(members) < 2:
            continue
        claimed.update(block["id"] for block in members)
        xs, ys, x2s, y2s = zip(*(block["bbox"] for block in members))
        groups[str(caption["id"])] = {
            "page": page, "caption": caption["content"].strip(),
            "union_bbox": [min(xs), min(ys), max(x2s), max(y2s)],
            "member_ids": [str(block["id"]) for block in members],
            "ceiling": ceiling,
        }
    return groups
