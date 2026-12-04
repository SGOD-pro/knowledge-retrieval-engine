"""Strict Converse toolUse and JSON/fence fallback parser for Phase One repair."""

import json
import re
from typing import Any

__all__ = [
    "FRAGMENT_BATCH_TOOL_CONFIG",
    "FRAGMENT_BATCH_TOOL_NAME",
    "HEADING_TOOL_CONFIG",
    "HEADING_TOOL_NAME",
    "REGION_TOOL_CONFIG",
    "REGION_TOOL_NAME",
    "parse_repair_json",
]

FRAGMENT_BATCH_TOOL_NAME = "submit_fragment_batch_repair"
HEADING_TOOL_NAME = "submit_heading_repairs"
REGION_TOOL_NAME = "submit_region_repair"

FRAGMENT_BATCH_TOOL_CONFIG: dict[str, Any] = {
    "tools": [{
        "toolSpec": {
            "name": FRAGMENT_BATCH_TOOL_NAME,
            "description": "Submit repaired figure/layout blocks for all fragment targets on one page.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "patches": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "status": {"type": "string", "enum": ["repaired", "unreadable"]},
                                    "target_id": {"type": "string"},
                                    "replacement": {"type": "string"},
                                },
                                "required": ["status", "target_id", "replacement"],
                            },
                        },
                    },
                    "required": ["patches"],
                },
            },
        },
    }],
    "toolChoice": {"tool": {"name": FRAGMENT_BATCH_TOOL_NAME}},
}

HEADING_TOOL_CONFIG: dict[str, Any] = {
    "tools": [{
        "toolSpec": {
            "name": HEADING_TOOL_NAME,
            "description": "Submit repaired heading levels and titles.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "patches": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "target_id": {"type": "string"},
                                    "level": {"type": "integer", "minimum": 0, "maximum": 6},
                                    "title": {"type": "string"},
                                },
                                "required": ["target_id", "level", "title"],
                            },
                        },
                    },
                    "required": ["patches"],
                },
            },
        },
    }],
    "toolChoice": {"tool": {"name": HEADING_TOOL_NAME}},
}

REGION_TOOL_CONFIG: dict[str, Any] = {
    "tools": [{
        "toolSpec": {
            "name": REGION_TOOL_NAME,
            "description": "Submit a source-backed region repair patch or unreadable status.",
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string", "enum": ["repaired", "unreadable"]},
                        "target_id": {"type": "string"},
                        "workspace_id": {"type": "string"},
                        "source_version": {"type": "string"},
                        "kind": {"type": "string"},
                        "replacement": {"type": "string"},
                        "evidence_text": {"type": "string"},
                    },
                    "required": ["status", "target_id", "workspace_id", "source_version", "kind", "replacement"],
                },
            },
        },
    }],
    "toolChoice": {"tool": {"name": REGION_TOOL_NAME}},
}

_FULL_FENCE = re.compile(r"^```(?:json)?[ \t]*\r?\n(.*?)\r?\n```$", re.DOTALL)


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate_key:{k}")
        obj[k] = v
    return obj


def parse_repair_json(
    reply_text: str,
    *,
    tool_use: dict[str, Any] | None = None,
    expected_tool_name: str | None = None,
) -> tuple[dict[str, Any] | None, str | None]:
    """Parse toolUse.input or strict text JSON (plain or single full-response fence)."""
    if tool_use is not None:
        if expected_tool_name is not None and tool_use.get("name") != expected_tool_name:
            return None, "wrong_tool_name"
        payload = tool_use.get("input")
        if not isinstance(payload, dict):
            return None, "invalid_tool_input"
        return payload, None

    trimmed = reply_text.strip()
    if not trimmed:
        return None, "empty_response"

    for candidate, mode in ((trimmed, "plain"), (None, "fence")):
        if mode == "fence":
            match = _FULL_FENCE.fullmatch(trimmed)
            if not match:
                return None, "non_json_or_trailing_prose"
            candidate = match.group(1).strip()
        try:
            parsed = json.loads(candidate, object_pairs_hook=_reject_duplicate_keys)
        except ValueError as exc:
            msg = str(exc)
            if msg.startswith("duplicate_key:"):
                return None, "duplicate_key"
            if mode == "plain" and _FULL_FENCE.fullmatch(trimmed):
                continue
            return None, "malformed_or_truncated_json"
        if not isinstance(parsed, dict):
            return None, "expected_json_object"
        return parsed, None

    return None, "malformed_or_truncated_json"
