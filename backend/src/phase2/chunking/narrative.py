"""Chunk contiguous prose with bounded context and offsets into canonical blocks."""

import json
from bisect import bisect_left, bisect_right
from hashlib import sha256

from phase2.chunking.boundaries import narrative_windows


def build_narrative_chunks(run, *, identity, heading_ids, heading_path, max_tokens, overlap_tokens):
    text = "\n\n".join(block["content"] for block in run)
    starts = []
    offset = 0
    for block in run:
        starts.append(offset)
        offset += len(block["content"]) + 2

    for start, end, tokens, overlap in narrative_windows(text, max_tokens, overlap_tokens):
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
                "spans": spans, "token_upper_bound": tokens,
                "overlap_token_upper_bound": overlap,
            }


def chunk_text(chunk, blocks):
    """Read one narrative chunk from its canonical content spans."""
    return "\n\n".join(
        blocks[str(span["block_id"])]["content"][span["start"]:span["end"]]
        for span in chunk["spans"]
    )
