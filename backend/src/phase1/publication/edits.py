"""Apply verified edits and retain original Markdown line locators."""

from dataclasses import dataclass

from phase1.repair.contracts import RepairIssue


@dataclass(frozen=True, slots=True)
class AppliedEdits:
    markdown: str
    line_origins: dict[int, int]
    conflicts: set[int]


def apply_edits(
    lines: list[str], edits: dict[int, str], range_edits: list[tuple[int, int, str]], issues: list[RepairIssue],
) -> AppliedEdits:
    all_edits: list[tuple[int, int, str]] = list(range_edits)
    for index, replacement in edits.items():
        if 0 <= index < len(lines):
            original = lines[index]
            ending = original[len(original.rstrip("\r\n")):]
            all_edits.append((index, index + 1, replacement.replace("\n", ending or "\n") + ending))

    # Validate non-overlapping ranges and apply in descending order so offsets never shift
    origins = list(range(len(lines)))
    region_origins = {}
    occupied: set[int] = set()
    conflicts: set[int] = set()
    for start, end, replacement in sorted(all_edits, key=lambda e: (e[0], e[1]), reverse=True):
        if start < end:
            if occupied.intersection(range(start, end)):
                issues.append(RepairIssue("extraction", line=start + 1, reason="edit_conflict"))
                conflicts.add(start + 1)
                continue
            occupied.update(range(start, end))
            lines[start:end] = [replacement]
            origins[start:end] = [start]
        elif start == end:
            # Insertion (e.g. recovered missing page)
            text_out = replacement if replacement.endswith("\n") else replacement + "\n"
            lines[start:start] = ["\n" + text_out]
            origins[start:start] = [-(start + 1)]

    final_markdown = "".join(lines)
    line_number = 1
    for origin, text in zip(origins, lines, strict=True):
        region_origins[origin] = line_number + int(text.startswith("\n"))
        line_number += len(text.splitlines())

    return AppliedEdits(final_markdown, region_origins, conflicts)
