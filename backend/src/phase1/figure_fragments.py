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


def group_geometric_image_fragments(blocks, max_vertical_gap: float = 240.0):
    """Group multiple image fragments above a shared Figure caption on the same page."""
    captions = [
        b for b in blocks
        if b.get("type") == "caption" and b.get("page") is not None
        and b.get("bbox") and len(b["bbox"]) == 4
        and re.match(r"^Figure\s+\d+\s*[:.]", (b.get("content") or "").strip(), re.I)
    ]
    groups = {}
    for cap in captions:
        pg = cap["page"]
        cbox = cap["bbox"]
        members = [
            b for b in blocks
            if b.get("type") in {"image", "figure", "picture"} and b.get("page") == pg
            and not b.get("exclusion_reason")
            and b.get("bbox") and len(b["bbox"]) == 4
            and 0 <= b["bbox"][1] - cbox[3] <= max_vertical_gap
            and b["bbox"][2] >= cbox[0] - 24 and b["bbox"][0] <= cbox[2] + 24
        ]
        if len(members) >= 2:
            xs = [m["bbox"][0] for m in members]
            ys = [m["bbox"][1] for m in members]
            x2s = [m["bbox"][2] for m in members]
            y2s = [m["bbox"][3] for m in members]
            groups[str(cap["id"])] = {
                "page": pg,
                "caption": (cap.get("content") or "").strip(),
                "union_bbox": [min(xs), min(ys), max(x2s), max(y2s)],
                "member_ids": [str(m["id"]) for m in members],
            }
    return groups
