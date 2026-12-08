"""Chunk contiguous prose with bounded context and offsets into canonical blocks."""

import json
import re
from bisect import bisect_left, bisect_right
from hashlib import sha256

from token_count import proven_token_upper_bound

_BOUNDARY = re.compile(r"\n\n|(?<=[.!?])\s+|\s+")


def build_narrative_chunks(run, *, identity, heading_ids, heading_path, max_tokens, overlap_tokens):
    text = "\n\n".join(block["content"] for block in run)
    byte_offsets = [0]
    for char in text:
        byte_offsets.append(byte_offsets[-1] + proven_token_upper_bound(char))
    preferred = [match.end() for match in re.finditer(r"\n\n|(?<=[.!?])\s+", text)]
    boundaries = [match.end() for match in _BOUNDARY.finditer(text)]
    starts = []
    offset = 0
    for block in run:
        starts.append(offset)
        offset += len(block["content"]) + 2

    start = new_start = 0
    while start < len(text):
        cap = bisect_right(byte_offsets, byte_offsets[start] + max_tokens) - 1
        end = cap
        if cap < len(text):
            for choices in (preferred, boundaries):
                i = bisect_right(choices, cap) - 1
                if i >= 0 and choices[i] > new_start and byte_offsets[choices[i]] >= byte_offsets[start] + max_tokens // 2:
                    end = choices[i]
                    break
        spans = []
        pages = set()
        for i in range(max(0, bisect_right(starts, start) - 1), bisect_left(starts, end)):
            block = run[i]
            left = max(0, start - starts[i])
            right = min(len(block["content"]), end - starts[i])
            if left < right:
                spans.append({"block_id": block["id"], "start": left, "end": right})
                source_spans = block.get("source_spans")
                if source_spans:
                    pages.update(source["page"] for source in source_spans
                                 if source["start"] < right and left < source["end"])
                elif block["page"] is not None:
                    pages.add(block["page"])
        if spans:
            coordinates = json.dumps([identity, spans], ensure_ascii=False, sort_keys=True)
            yield {
                "id": "chunk-" + sha256(coordinates.encode()).hexdigest()[:24],
                "type": "narrative",
                "source_version": identity[1], "published_version": identity[2],
                "heading_ids": heading_ids, "heading_path": heading_path,
                "page_refs": sorted(pages), "source_block_ids": [span["block_id"] for span in spans],
                "spans": spans, "token_upper_bound": byte_offsets[end] - byte_offsets[start],
                "overlap_token_upper_bound": byte_offsets[new_start] - byte_offsets[start],
            }
        if end == len(text):
            break
        # Keep at least one new character per chunk, even when a long word has
        # no usable whitespace boundary. Offsets always land on Unicode characters.
        start = bisect_left(byte_offsets, byte_offsets[end] - overlap_tokens, lo=start + 1, hi=end + 1)
        i = bisect_left(boundaries, start)
        if i < len(boundaries) and boundaries[i] < end:
            start = boundaries[i]
        new_start = end


def chunk_text(chunk, blocks):
    """Read one narrative chunk from its canonical content spans."""
    return "\n\n".join(
        blocks[str(span["block_id"])]["content"][span["start"]:span["end"]]
        for span in chunk["spans"]
    )
