"""Deterministic Markdown and source structure repairs."""

import re
from dataclasses import dataclass, field
from html import unescape
from typing import Any, Literal

from phase1.publication import active_lines
from phase1.repair.structure.prose import source_structure_proposals

_NUMBERED = re.compile(r"^ {0,3}#{1,6}[ \t]+(\d+)\.[ \t]+(\S.*)$")
_CAPTION = re.compile(r"^ {0,3}(#{1,6}|[-*+•])[ \t]+((?:fig(?:ure|\.)|table)\s+\d+\s*[:.].*)$", re.I)
_ENTITY = re.compile(r"&(?:amp|lt|gt|quot|nbsp);")
_LIGATURES = str.maketrans({"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"})
_PROTECTED = re.compile(r"`+[^`]*`+|\$[^$]+\$|!?\[[^\]]*\]\([^)]*\)|<[^>]*>")


@dataclass(frozen=True, slots=True)
class RuleProposal:
    rule_id: str
    target_id: str
    kind: str
    start_line: int
    end_line: int
    replacement: str
    page: int | None = None
    reason: str = ""
    priority: int = 50
    block_updates: dict[str, dict[str, Any]] = field(default_factory=dict)
    retired_ids: tuple[str, ...] = ()
    extra_edits: tuple[tuple[int, int, str], ...] = ()


@dataclass(frozen=True, slots=True)
class RuleOutcome:
    rule_id: str
    target_id: str
    status: Literal["accepted", "rejected", "unresolved"]
    reason: str | None = None
    page: int | None = None


def normalize_glyphs(text):
    return text.translate(_LIGATURES)


def _normalize_prose(text):
    def decode(value):
        decoded = _ENTITY.sub(lambda match: unescape(match[0]), value)
        if re.search(r"<[!?/A-Za-z]|^ {0,3}>", decoded):
            return re.sub(r"&(?:amp|quot|nbsp);", lambda match: unescape(match[0]), value)
        return decoded

    pieces = []
    start = 0
    for match in _PROTECTED.finditer(text):
        pieces.extend((decode(normalize_glyphs(text[start:match.start()])), match[0]))
        start = match.end()
    pieces.append(decode(normalize_glyphs(text[start:])))
    return "".join(pieces)


def apply_r01_to_r14(lines, blocks, *, anchors, page_layout, local_tables, damaged_regions, page_texts):
    proposals = []

    def propose(rule, index, kind, replacement, reason, priority):
        block = anchors.get(index)
        updates = {}
        if block and block.get("type") in {"heading", "paragraph", "caption", "list item"}:
            content = replacement.rstrip("\r\n")
            new_type = kind if kind in {"caption", "list item"} else block["type"]
            if new_type in {"heading", "list item"}:
                content = re.sub(r"^ {0,3}(?:#{1,6}|[-*+])\s+", "", content, count=1)
            updates[str(block["id"])] = {
                "type": new_type, "content": content, "repair_rule": rule,
                "source_block_ids": [block["id"]], "_repair_origin": index,
            }
        proposals.append(RuleProposal(
            rule, f"line-{index + 1}", kind, index, index + 1, replacement,
            page=block.get("page") if block else None, reason=reason,
            priority=priority, block_updates=updates,
        ))

    for region in damaged_regions:
        if table := local_tables.get(region.target_id):
            proposals.append(RuleProposal(
                "R10", region.target_id, "table", region.start_line, region.end_line,
                table.markdown() + "\n", region.page, "source_word_positions_table", 90,
            ))

    if page_layout:
        proposals.extend(source_structure_proposals(lines, blocks, anchors, page_layout, RuleProposal, normalize_glyphs, page_texts))

    numbered = []

    def flush_numbered():
        numbers = [int(match[1]) for _, match in numbered]
        if len(numbers) >= 3 and numbers == list(range(numbers[0], numbers[0] + len(numbers))):
            for index, match in numbered:
                propose("R01", index, "list item", f"- {match[1]}. {_normalize_prose(match[2])}\n",
                        "numbered_heading_to_list", 80)
        numbered.clear()

    previous = ""
    previous_index = -1
    list_ids = {child for block in blocks if block.get("type") == "list" for child in block.get("child_ids", ())}
    table_or_math = False
    for index, raw in active_lines(lines):
        if index > previous_index + 1:
            flush_numbered()
            previous = ""
        previous_index = index
        text = raw.rstrip("\r\n")
        stripped = text.strip()
        if stripped == "$$":
            table_or_math = not table_or_math
            flush_numbered()
            continue
        if stripped.startswith("<table>"):
            table_or_math = True
        if table_or_math:
            if "</table>" in stripped:
                table_or_math = False
            continue
        if not stripped:
            continue
        block = anchors.get(index, {})
        number = _NUMBERED.fullmatch(text)
        if number and (not blocks or block.get("id") in list_ids):
            numbered.append((index, number))
            previous = stripped
            continue
        flush_numbered()
        if stripped.startswith("> **Image description (AI-generated):**"):
            if previous == stripped:
                propose("R14", index, "figure_dedup", "", "duplicate_figure_description", 75)
        elif caption := _CAPTION.fullmatch(text):
            rule = "R02" if caption[1].startswith("#") else "R05"
            propose(rule, index, "caption", _normalize_prose(caption[2]) + "\n", "caption_marker_removed", 75)
        elif not stripped.startswith(("!", "|", "<", "    ")) and not text.startswith(("    ", "\t")):
            updated = _normalize_prose(text)
            if updated != text:
                rule = "R12" if normalize_glyphs(text) != text else "R11"
                propose(rule, index, "normalization", updated + (raw[len(text):] or "\n"), "glyph_normalized", 40)
        previous = stripped
    flush_numbered()
    return proposals
