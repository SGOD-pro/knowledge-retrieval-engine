"""Match native evidence to source Markdown positions."""
import re
import unicodedata
from collections import Counter, defaultdict

from phase1.extraction.odl import element_page

FIGURE_TYPES = {"figure", "image", "picture"}
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(\S.*?)\s*$")
DESCRIPTION_LABEL = "> **Image description (AI-generated):**"
IMAGE_LINK = re.compile(r"!\[[^\]]*\]\(<?([^\s)>]+)")
_MARKER = re.compile(r"^\s*(?:(?:#{1,6}|[-*+•])\s+)")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
_NUMBERED_LIST = re.compile(r"^(\d+)\.[ \t]+[^\d]")
_CAPTION = re.compile(r"^(?:fig(?:ure|\.)|table)\s+\d+\s*[:.]", re.I)


def normalized(text):
    return " ".join(_MARKER.sub("", unicodedata.normalize("NFKC", text)).split())


def active_lines(lines):
    fence = ""
    for index, line in enumerate(lines):
        marker = _FENCE.match(line)
        if marker:
            token = marker[1]
            if not fence:
                fence = token
                continue
            if token[0] == fence[0] and len(token) >= len(fence) and not line[marker.end():].strip():
                fence = ""
                continue
        if not fence:
            yield index, line


def native_blocks(elements):
    """Flatten each ODL element once and retain the original traversal path."""
    result = []
    seen_ids = set()

    def visit(items, page=None, parent_id=None, path=()):
        children = []
        for index, block in enumerate(items):
            if not isinstance(block, dict):
                continue
            ordinal = len(result)
            location = (*path, index)
            block_id = block.get("id")
            if block_id is None:
                block_id = f"blk-{ordinal}"
            elif str(block_id) in seen_ids:
                block_id = f"{block_id}-dup-{ordinal}"
            seen_ids.add(str(block_id))
            block_page = element_page(block) or page
            entry = {key: value for key, value in block.items() if key not in {
                "kids", "list items", "page number", "page", "bounding box", "url",
            }}
            entry.update(id=block_id, page=block_page, bbox=block.get("bounding box"),
                         parent_id=parent_id, locator=list(location), content=block.get("content"))
            result.append(entry)
            child_ids = []
            for key in ("kids", "list items"):
                if isinstance(nested := block.get(key), list):
                    child_ids.extend(visit(nested, block_page, block_id, (*location, key)))
            if child_ids or block.get("type") == "list":
                entry["child_ids"] = child_ids
            children.append(block_id)
        return children

    visit(elements)
    return result


def _heading_level(raw_level):
    if type(raw_level) is int and 1 <= raw_level <= 6:
        return raw_level
    if isinstance(raw_level, str):
        token = raw_level.strip().lower()
        if token == "doctitle":
            return 1
        if token == "subtitle":
            return 2
        if token.startswith("h") and token[1:].isdigit() and 1 <= int(token[1:]) <= 6:
            return int(token[1:])
        if token.isdigit() and 1 <= int(token) <= 6:
            return int(token)
    return None


def align_lines(blocks, lines, active):
    """Align text, known asset references and exact repaired spans to Markdown positions."""
    text_lines = defaultdict(list)
    asset_lines = defaultdict(list)
    for index, line in active.items():
        if not line.startswith(DESCRIPTION_LABEL):
            text_lines[normalized(line)[:48]].append(index)
        if image := IMAGE_LINK.search(line):
            asset_lines[image[1].partition("?")[0]].append(index)
    candidates = {}
    for ordinal, block in enumerate(blocks):
        content = block.get("content")
        source = block.get("source")
        if block.get("type") in FIGURE_TYPES and isinstance(source, str):
            matches = asset_lines.get(source.partition("?")[0], ())
        elif isinstance(content, str) and content.strip():
            first = normalized(content.splitlines()[0])
            matches = [
                i for i in text_lines[first[:48]]
                if normalized(lines[i]) == first
                or (len(first) >= 48 and (
                    normalized(lines[i]).startswith(first) or first.startswith(normalized(lines[i]))
                ))
            ]
            expected_level = _heading_level(block.get("level"))
            if expected_level is not None:
                level_matches = [
                    i for i in matches
                    if (m := HEADING.fullmatch(lines[i])) and len(m[1]) == expected_level
                ]
                if level_matches:
                    matches = level_matches
                elif isinstance(block.get("level"), str):
                    # Semantic ODL levels (e.g. Doctitle/Subtitle) may be promoted/demoted in Markdown.
                    any_heading = [i for i in matches if HEADING.fullmatch(lines[i])]
                    if any_heading:
                        matches = any_heading
                else:
                    matches = []
        else:
            continue
        if matches:
            candidates[ordinal] = tuple(matches)

    result = {}
    occurrences = Counter(candidates.values())
    for ordinal, matches in candidates.items():
        if len(matches) == occurrences[matches] == 1:
            result[ordinal] = matches[0]
    # Bound a repeated label by its individually verified neighbors. If the
    # intervening source order is ambiguous, leave its alignment unresolved.
    before = {}
    previous = -1
    for ordinal in range(len(blocks)):
        before[ordinal] = previous
        previous = result.get(ordinal, previous)
    following = len(lines)
    bounds = {}
    for ordinal in reversed(range(len(blocks))):
        bounds[ordinal] = following
        following = result.get(ordinal, following)
    occupied = set(result.values())
    repeated = defaultdict(list)
    for ordinal, matches in candidates.items():
        if ordinal not in result:
            repeated[matches].append(ordinal)
    for matches, ordinals in repeated.items():
        free = [line for line in matches if line not in occupied]
        if len(free) == len(ordinals) and all(
            before[ordinal] < line < bounds[ordinal] for ordinal, line in zip(ordinals, free)
        ):
            result.update(zip(ordinals, free))
            occupied.update(free)
        else:
            bounded = {
                ordinal: [line for line in free if before[ordinal] < line < bounds[ordinal]]
                for ordinal in ordinals
            }
            unique = Counter(matches[0] for matches in bounded.values() if len(matches) == 1)
            result.update((ordinal, lines[0]) for ordinal, lines in bounded.items()
                          if len(lines) == 1 and unique[lines[0]] == 1)
    return result
