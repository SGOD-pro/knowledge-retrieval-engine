"""Resolve explanatory prose adjacent to a source formula."""

import re

from phase2.chunking.boundaries import sentence_boundaries
from token_count import proven_token_upper_bound

_DEFINITION = re.compile(r"^\s*where\s+(.+?)\s+(?:is|are|denotes?|represents?)\b", re.I)


def adjacent_definition(formula, following, memberships, unavailable):
    for row in following:
        if row.get("exclusion_reason") == "source_display_component":
            continue
        if (row["type"] not in {"paragraph", "text block"} or row["status"] != "evidence"
                or str(row["id"]) in unavailable or row["page"] is None or row["page"] != formula["page"]
                or memberships.get(str(row["id"])) != memberships.get(str(formula["id"]))):
            return None
        a, b = formula.get("bbox"), row.get("bbox")
        if not a or not b or not 0 <= a[1] - b[3] <= 30 or min(a[2], b[2]) <= max(a[0], b[0]):
            return None
        text = row["content"]
        match = _DEFINITION.match(text)
        tokens = set(re.findall(r"\w+", re.sub(r"\\[A-Za-z]+", "", formula["content"])))
        symbols = tokens | {char for token in tokens if token.isalpha() and len(token) <= 2 for char in token}
        if not match or not symbols.intersection(re.findall(r"\w+", match[1])):
            return None
        sentence = text[:next(iter(sentence_boundaries(text)), len(text))].strip()
        if proven_token_upper_bound(sentence) <= 256:
            return row["id"], sentence
        return None
    return None
