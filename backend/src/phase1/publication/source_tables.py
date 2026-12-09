"""Attach reconstructed physical grids to a unique extraction span."""

import re
from collections import Counter

from phase1.repair.structure.caption_tables import table_above_caption
from phase1.repair.structure.positioned_tables import table_from_caption

_CAPTION = re.compile(r"^table\s+[A-Z]?\d+(?:\.\d+)*\s*[:.]", re.IGNORECASE)
_TEXT = {"paragraph", "text block"}


def _tokens(text):
    return Counter(re.findall(r"[\w]+(?:\.\d+)?|[^\w\s]", text))


def _native_text(block):
    return " ".join(
        child.get("content") or ""
        for row in block["rows"] for cell in row.get("cells", ()) for child in cell.get("kids", ())
    )


def _grid(table):
    def cell_dict(cell):
        return {"text": cell.text, "rowspan": cell.rowspan, "colspan": cell.colspan}

    return {
        "type": "table", "headers": list(table.headers),
        "rows": [[cell_dict(cell) for cell in row] for row in table.rows],
        "header_rows": [[cell_dict(cell) for cell in row] for row in table.header_rows],
        "grid_verified": True, "table_provenance": "source_positions",
    }


def recover_source_tables(blocks, page_layout):
    indexed = {str(block["id"]) for block in blocks}
    inserts = {}
    for i, caption in enumerate(blocks):
        page, bbox = caption.get("page"), caption.get("bbox")
        if not page or not bbox or not _CAPTION.match(caption.get("content") or ""):
            continue
        if caption["type"] not in _TEXT | {"caption"} or caption.get("exclusion_reason"):
            continue
        current = blocks[i + 1] if i + 1 < len(blocks) else {}
        if (
            current.get("type") == "table" and current.get("page") == page
            and not current.get("grid_verified") and current.get("rows")
            and all(isinstance(row, dict) for row in current["rows"])
        ):
            table = table_from_caption(page_layout(page), bbox)
            if table and len(table.rows) > len(current["rows"]) and _tokens(
                table.extraction_text
            ) == _tokens(_native_text(current)):
                current.update(_grid(table), caption_id=caption["id"], bbox=list(table.bbox))
            continue

        ident = f"source-table-{caption['id']}"
        if ident in indexed or caption["type"] not in _TEXT:
            continue
        preceding = []
        bottom = bbox[3]
        for block in reversed(blocks[max(0, i - 8):i]):
            box = block.get("bbox")
            if (block.get("page") != page or block["type"] not in _TEXT or block.get("exclusion_reason")
                    or not box or not 0 <= box[1] - bottom <= 30):
                break
            preceding.insert(0, block)
            bottom = box[3]
        if not preceding:
            continue
        table = table_above_caption(page_layout(page), bbox)
        if table is None or _tokens(table.extraction_text) != _tokens(
            " ".join(block.get("content") or "" for block in preceding)
        ):
            continue
        boxes = [block["bbox"] for block in preceding]
        region = [min(box[0] for box in boxes), min(box[1] for box in boxes),
                  max(box[2] for box in boxes), max(box[3] for box in boxes)]
        for block in preceding:
            block["exclusion_reason"] = "source_table_component"
        caption["type"] = "caption"
        inserts[i - len(preceding)] = {
            **_grid(table), "id": ident, "page": page, "bbox": region, "caption_id": caption["id"],
            "source_block_ids": [block["id"] for block in preceding],
            "locator": {"page": page, "bbox": region},
        }
    return [row for i, block in enumerate(blocks) for row in ([inserts[i], block] if i in inserts else [block])]
