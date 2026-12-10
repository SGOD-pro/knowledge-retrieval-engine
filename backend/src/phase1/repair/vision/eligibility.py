"""Conservative checks for visual evidence before requesting a description."""

import io
import re
from math import isfinite

from phase1.repair.structure.layout import text_rows_in_box

def fragment_sized_image(box):
    """Identify a raster tile no larger than a quarter inch per side in ODL PDF points."""
    if not isinstance(box, (tuple, list)) or len(box) != 4 or any(
        type(value) not in (int, float) or not isfinite(value) for value in box
    ):
        return False
    left, bottom, right, top = box
    return 0 < right - left <= 18 and 0 < top - bottom <= 18


def unreadable(text):
    return re.sub(r"[\W_]", "", text.casefold()) == "unreadable"


def is_blank_or_uniform_image(raw: bytes) -> bool:
    """Return True when decoded image pixels are a blank white spacer."""
    try:
        from PIL import Image

        with Image.open(io.BytesIO(raw)) as img:
            gray = img.convert("L")
            lo, hi = gray.getextrema()
            return lo >= 250 and (hi - lo) <= 5
    except Exception:
        return False


def exclusion_reason(block, layout=None):
    """Use explicit source roles or independently verified duplicate text."""
    if block.get("caption") or block.get("role") in {"chart", "diagram", "equation", "figure"}:
        return None
    if block.get("role") in {"decorative", "artifact"}:
        return "source_decorative"
    bbox = block.get("bbox")
    if block.get("role") == "text" and bbox and len(bbox) == 4:
        width, height = block.get("width"), block.get("height")
        if type(width) is int and type(height) is int and 0 < height <= 64 and 0 < width <= 1024:
            if 0 < bbox[3] - bbox[1] <= 24:
                rows = text_rows_in_box(layout, bbox)
                actual = " ".join(span.text for row in rows for span in row)
                text = " ".join(str(block.get("content") or "").split())
                if len(text.split()) >= 2 and text == actual:
                    return "source_text_already_extracted"
    return None
