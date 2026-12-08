"""Bind grouped raster panels to their physical captions and labels."""

import re
from typing import Any

from phase1.publication import normalized
from phase1.repair.deterministic.rules import RuleProposal
from phase1.repair.structure.figures import _bounds, _caption_matches, _fragment_matches
from phase1.repair.structure.fragments import group_geometric_image_fragments
from phase1.repair.structure.layout import text_rows_in_box


def geometric_figure_proposals(lines, blocks, anchors, page_layout, page_texts):
    """Bind raster panels and positioned labels to one physical figure."""
    groups = group_geometric_image_fragments(blocks)
    for stop, caption in sorted(anchors.items()):
        group = groups.get(str(caption["id"]))
        if group is None:
            continue
        page, box = caption["page"], caption["bbox"]
        layout = page_layout(page)
        text = _caption_matches(normalized(lines[stop]), text_rows_in_box(layout, box), page_texts.get(page, ""))
        if text is None:
            continue
        left, _, right, top = box
        members = []
        for index in range(stop - 1, -1, -1):
            if not lines[index].strip():
                continue
            block = anchors.get(index)
            if block is None or block["page"] != page or len(bounds := block.get("bbox") or ()) != 4:
                break
            image = str(block["id"]) in group["member_ids"]
            label = (
                block["type"] in {"paragraph", "list item", "heading", "caption"}
                and top <= bounds[1] and bounds[3] <= min(group["ceiling"], group["union_bbox"][3] + 50)
                and left - 24 <= bounds[0] <= bounds[2] <= right + 24
                and _fragment_matches(lines[index], block, layout, allow_terminal_period=True)
            )
            if not (image or label):
                break
            members.append((index, block))

        members.reverse()
        ids = [block["id"] for _, block in members]
        raster = [block for _, block in members if str(block["id"]) in group["member_ids"]]
        if len(raster) < 2:
            continue
        labels = [normalized(lines[index]) for index, block in members if block not in raster]
        needs_description = not any(re.match(r"^[A-Za-z]", label) for label in labels)
        start = members[0][0]
        ident = f"figure-{caption['id']}"
        updates: dict[str, dict[str, Any]] = {
            str(block["id"]): {"exclusion_reason": "source_figure_component", "figure_id": ident}
            for _, block in members
        }
        for block in reversed(blocks):
            children = block.get("child_ids", ())
            if children and not block.get("content") and all(child in ids for child in children):
                ids.append(block["id"])
                updates[str(block["id"])] = {"exclusion_reason": "source_figure_component", "figure_id": ident}
        updates[str(caption["id"])] = {"type": "caption", "content": text, "_repair_origin": start}
        updates[ident] = {
            "id": ident, "type": "figure", "page": page, "bbox": _bounds([block for _, block in members]),
            "caption": text, "caption_id": caption["id"], "content": text,
            "source_block_ids": ids, "source_labels": labels, "figure_provenance": "source_layout",
            "source_fragments": [
                {key: block.get(key) for key in ("id", "bbox", "source", "content", "locator")}
                for _, block in members
            ],
            "repair_rule": "R07", "_repair_origin": start,
            **({"figure_description_required": True} if needs_description else {}),
        }
        replacement = text + "\n"
        if labels:
            replacement += "\n> Figure labels: " + "; ".join(labels) + "\n"
        yield RuleProposal("R07", ident, "figure", start, stop + 1, replacement, page,
                           "source_geometric_figure_components_attached", 93, updates)
