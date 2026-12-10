"""Heading sanitization helpers for admitted embedding payloads."""

from __future__ import annotations

import re
from hashlib import sha256
from typing import Any

_GARBLED_KRUTIDEV_RE = re.compile(r"(?:fjiksVZ|rFkk|Hkkjr\s+ljdkj|¶yksj|fgUnqLrku)")
_MATH_ONLY_HEADING_RE = re.compile(r"^[\W\d_ℎ𝑡𝑥𝑦𝑧𝑖𝑗𝑘𝑛𝑚𝛼𝛽𝛾𝜆𝜎=~]+$")
_VALID_NUMERIC_HEADING_RE = re.compile(r"^(?:\d{4}[-–]\d{2,4}|\(\d{3}\)\s*\d{3}[-–]\d{4}|\d+(?:\.\d+)*)$")


def is_corrupted_heading(heading: str) -> bool:
    """Return True when an inherited heading string is empty, garbled, or math-only noise."""
    s = heading.strip()
    if not s:
        return True
    if _GARBLED_KRUTIDEV_RE.search(s):
        return True
    if _VALID_NUMERIC_HEADING_RE.fullmatch(s):
        return False
    return bool(_MATH_ONLY_HEADING_RE.fullmatch(s))


def body_without_heading_prefix(rec: dict[str, Any]) -> str:
    """Strip inherited heading_path prefix so clean descendants are not rejected for ancestor defects."""
    text = str(rec.get("text", ""))
    hpath = rec.get("source", {}).get("heading_path") or []
    if hpath:
        prefix = "\n".join(str(h) for h in hpath)
        if text.startswith(prefix):
            return text[len(prefix):].lstrip("\n ")
    return text


def sanitize_admitted_record(rec: dict[str, Any]) -> tuple[str, str, list[str], bool]:
    """Strip leading corrupted inherited heading lines without touching body evidence."""
    text = str(rec.get("text", ""))
    orig_sha = str(rec["content_sha256"])
    hpath = [str(h) for h in (rec.get("source", {}).get("heading_path") or [])]
    if not hpath or not any(is_corrupted_heading(h) for h in hpath):
        return text, orig_sha, hpath, False

    clean_hp = [h for h in hpath if not is_corrupted_heading(h)]
    prefix = "\n".join(hpath)
    if text.startswith(prefix):
        body = text[len(prefix):].lstrip("\n ")
        new_text = ("\n".join(clean_hp) + "\n\n" + body).strip() if clean_hp else body
    else:
        corrupted_set = {h.strip() for h in hpath if is_corrupted_heading(h)}
        lines = text.splitlines()
        idx = 0
        while idx < len(lines) and (not lines[idx].strip() or lines[idx].strip() in corrupted_set or lines[idx].strip() in hpath):
            if lines[idx].strip() in corrupted_set:
                idx += 1
                continue
            break
        new_text = "\n".join(lines[idx:]).strip() if idx > 0 else text
    if not new_text:
        return text, orig_sha, hpath, False
    new_sha = sha256(new_text.encode("utf-8")).hexdigest()
    return new_text, new_sha, clean_hp, (new_sha != orig_sha)
