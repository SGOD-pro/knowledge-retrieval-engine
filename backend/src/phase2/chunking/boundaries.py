"""Budget narrative windows without losing their original character offsets."""

import re
from bisect import bisect_left, bisect_right
from collections.abc import Iterator

from token_count import proven_token_upper_bound

_PARAGRAPH = re.compile(r"\n\s*\n")
_SENTENCE = re.compile(r"""[.!?]["'”’)\]]*\s+""")
_ABBREVIATION = re.compile(r"(?:\b(?:dr|mr|mrs|ms|prof|fig|eq|ref|e\.g|i\.e|et al|vs)|\b[A-Z])\.$", re.I)


def sentence_boundaries(text: str) -> list[int]:
    return [
        match.end() for match in _SENTENCE.finditer(text)
        if not _ABBREVIATION.search(text[max(0, match.start() - 8):match.start() + 1])
    ]


def narrative_windows(text: str, budget: int, overlap: int = 0) -> Iterator[tuple[int, int, int, int]]:
    offsets = [0]
    for char in text:
        offsets.append(offsets[-1] + proven_token_upper_bound(char))
    paragraphs = [match.end() for match in _PARAGRAPH.finditer(text)]
    boundaries = sorted({0, len(text), *paragraphs, *sentence_boundaries(text)})
    words = [match.end() for match in re.finditer(r"\s+", text)]
    start = frontier = 0
    while frontier < len(text):
        limit = bisect_right(offsets, offsets[start] + budget) - 1
        end = limit
        if limit < len(text):
            paragraph = bisect_right(paragraphs, limit) - 1
            sentence = bisect_right(boundaries, limit) - 1
            word = bisect_right(words, limit) - 1
            if paragraph >= 0 and paragraphs[paragraph] > frontier and (
                offsets[paragraphs[paragraph]] - offsets[start] >= budget // 2
            ):
                end = paragraphs[paragraph]
            elif boundaries[sentence] > frontier:
                end = boundaries[sentence]
            elif word >= 0 and words[word] > frontier:
                end = words[word]

            if offsets[-1] - offsets[end] < min(120, budget // 4):
                previous = boundaries[bisect_left(boundaries, end) - 1]
                if previous > frontier and offsets[-1] - offsets[previous] <= budget:
                    end = previous
        if end <= frontier:
            raise ValueError("Narrative budget leaves insufficient room for one Unicode character")
        yield start, end, offsets[end] - offsets[start], offsets[frontier] - offsets[start]
        if end == len(text):
            break

        start = frontier = end
        index = bisect_left(boundaries, end)
        if overlap and boundaries[index] == end:
            next_size = offsets[boundaries[index + 1]] - offsets[end]
            allowance = max(0, min(overlap, budget - next_size))
            earliest = bisect_left(offsets, offsets[end] - allowance)
            start = boundaries[bisect_left(boundaries, earliest)]
