"""Partition payloads at bounded narrative and typed boundaries."""
import re
from collections.abc import Iterator

from phase2.contracts import SourceSpan
from token_count import proven_token_upper_bound as byte_count

_WORD_BOUNDARY = re.compile(r"\s+")
_SENTENCE_BOUNDARY = re.compile(r"\n\n|(?<=[.!?])\s+")


def _narrative_parts(
    spans: list[SourceSpan], blocks, available: int,
) -> Iterator[tuple[str, list[SourceSpan]]]:
    texts = [blocks[str(span["block_id"])]["content"][span["start"]:span["end"]] for span in spans]
    text = "\n\n".join(texts)
    positions: list[tuple[int, int, SourceSpan]] = []
    start = 0
    for span, value in zip(spans, texts, strict=True):
        positions.append((start, start + len(value), span))
        start += len(value) + 2
    start = 0
    while start < len(text):
        end = start
        size = 0
        for index in range(start, len(text)):
            size += byte_count(text[index])
            if size > available:
                break
            end = index + 1
        if end == start:
            raise ValueError("Narrative context leaves insufficient room for one Unicode character")
        if end < len(text):
            sample = text[start:end]
            for pattern in (_SENTENCE_BOUNDARY, _WORD_BOUNDARY):
                last = max((match.end() for match in pattern.finditer(sample)), default=0)
                if last >= max(1, len(sample) // 2):
                    end = start + last
                    break
        part_spans: list[SourceSpan] = [
            {**span, "start": span["start"] + max(start - left, 0),
             "end": span["start"] + min(end, right) - left}
            for left, right, span in positions if left < end and start < right
        ]
        if part_spans:
            yield text[start:end], part_spans
        start = end


def _typed_parts(units, available, separator):
    batch = []
    size = 0
    for unit in units:
        cost = byte_count(unit)
        if batch and size + byte_count(separator) + cost > available:
            yield separator.join(batch), None
            batch, size = [], 0
        if cost > available:
            yield None, "atomic_source_unit_exceeds_budget"
        else:
            size += cost + (byte_count(separator) if batch else 0)
            batch.append(unit)
    if batch:
        yield separator.join(batch), None
