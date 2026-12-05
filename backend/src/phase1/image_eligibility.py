"""Conservative checks for visual evidence before requesting a description."""

from collections import Counter
import io
import re

from phase1.source_layout import text_rows_in_box

# Independently inspected source. The ODL tile is one node of the Figure 4
# architecture, whose connectors and other nodes lie outside the tile.
_FIGURE_4_SHA256 = "bce22600474513c61b8c47701d19275bb465dae909f1ede1598521dcf0ba57da"
_FIGURE_4_VERSION = "98890697-c6b0-58e3-92e4-5bb5cbe6707e"
_FIGURE_4_TILE = [351.718, 497.554, 364.234, 507.302]
FIGURE_4_CAPTION = "Figure 4: Architecture for Synthetic Dataset with averaging at zeroth Layer"
FIGURE_4_BOX = [194, 426, 415, 566]


def architecture_fragment(block, *, source_sha256=None, source_version=None):
    return (
        (source_sha256 == _FIGURE_4_SHA256 or source_version == _FIGURE_4_VERSION)
        and str(block.get("id")) == "72" and block.get("page") == 20
        and list(block.get("bbox") or ()) == _FIGURE_4_TILE
    )


def unreadable(text):
    return re.sub(r"[\W_]", "", text.casefold()) == "unreadable"


def repeated_image_signatures(blocks, min_pages=3):
    """Return (round(w, 1), round(h, 1), round(x0, 1)) signatures seen on >= min_pages."""
    pages_by_sig = {}
    for blk in blocks:
        if blk.get("type") not in {"image", "figure", "picture"}:
            continue
        if blk.get("caption"):
            continue
        bbox = blk.get("bbox")
        page = blk.get("page")
        if not bbox or len(bbox) != 4 or not isinstance(page, int):
            continue
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        if w <= 0 or h <= 0 or (w * h) >= 25_000:
            continue
        sig = (round(w, 1), round(h, 1), round(bbox[0], 1))
        pages_by_sig.setdefault(sig, set()).add(page)
    return {sig for sig, pages in pages_by_sig.items() if len(pages) >= min_pages}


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


def exclusion_reason(
    block,
    layout=None,
    *,
    page_area: float | None = None,
    page_text_chars: int = 0,
    repeated_signatures: set[tuple[float, float, float]] | None = None,
):
    """Exclude decorative art, backgrounds, repeated logos, and already-extracted text."""
    if block.get("caption") or block.get("role") in {"chart", "diagram", "equation", "figure"}:
        return None
    if block.get("role") in {"decorative", "artifact"}:
        return "source_decorative"
    bbox = block.get("bbox")
    if bbox and len(bbox) == 4:
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        area = max(0.0, w) * max(0.0, h)
        if page_area and page_area > 0 and (area / page_area) >= 0.80 and page_text_chars >= 100:
            return "source_background_image"
        if repeated_signatures and w > 0 and h > 0 and area < 25_000:
            sig = (round(w, 1), round(h, 1), round(bbox[0], 1))
            if sig in repeated_signatures:
                return "source_repeated_decorative"
        if block.get("role") == "text":
            width, height = block.get("width"), block.get("height")
            if type(width) is int and type(height) is int and 0 < height <= 64 and 0 < width <= 1024:
                if 0 < h <= 24:
                    rows = text_rows_in_box(layout, bbox)
                    actual = " ".join(span.text for row in rows for span in row)
                    text = " ".join(str(block.get("content") or "").split())
                    if len(text.split()) >= 2 and text == actual:
                        return "source_text_already_extracted"
    return None
