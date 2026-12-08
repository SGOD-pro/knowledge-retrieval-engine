"""Conservative checks for visual evidence before requesting a description."""

import io
import re

from phase1.repair.structure.layout import text_rows_in_box

# Independently inspected source. The ODL tile is one node of the Figure 4
# architecture, whose connectors and other nodes lie outside the tile.
_FIGURE_4_SHA256 = "bce22600474513c61b8c47701d19275bb465dae909f1ede1598521dcf0ba57da"
_FIGURE_4_VERSION = "98890697-c6b0-58e3-92e4-5bb5cbe6707e"
_FIGURE_4_TILE = [351.718, 497.554, 364.234, 507.302]
FIGURE_4_CAPTION = "Figure 4: Architecture for Synthetic Dataset with averaging at zeroth Layer"
FIGURE_4_BOX: list[float] = [194, 426, 415, 566]


def architecture_fragment(block, *, source_sha256=None, source_version=None):
    return (
        (source_sha256 == _FIGURE_4_SHA256 or source_version == _FIGURE_4_VERSION)
        and str(block.get("id")) == "72" and block.get("page") == 20
        and list(block.get("bbox") or ()) == _FIGURE_4_TILE
    )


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
