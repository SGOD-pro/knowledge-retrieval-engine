"""Atomic persistence for embedding caches, sanitized payloads, and readiness manifests."""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

from aws.payroll import Scope, Usage, UsageLedger, _Account
from phase2.embedding.cache import EmbeddingCache
from phase2.embedding.contracts import DocumentEmbeddingResult


def atomic_write_json(path: Path, payload: Any) -> None:
    """Write JSON atomically using a same-directory temp file, fsync, and os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(payload, indent=2)
    tmp_path: Path | None = None
    try:
        with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", delete=False) as tmp:
            tmp_path = Path(tmp.name)
            tmp.write(serialized)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp_path, path)
    finally:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def persist_cache_for_execution(
    active_cache: EmbeddingCache,
    cache_path: Path | None,
    *,
    readiness_dir: Path | None,
    embedded_count: int,
    cached_count: int,
) -> None:
    """Persist validated vectors before publishing document readiness."""
    if readiness_dir is not None and (embedded_count + cached_count) > 0:
        if cache_path is None:
            raise ValueError("cache_path is required to publish embedding readiness")
        active_cache.save(cache_path)
    elif cache_path is not None and embedded_count > 0:
        active_cache.save(cache_path)


def publish_document_artifacts(
    readiness_dir: Path,
    doc_name: str,
    admitted_pairs: list[tuple[dict[str, Any], str]],
    result: DocumentEmbeddingResult,
) -> None:
    """Atomically write exact sanitized embedding payloads and document readiness metadata."""
    payloads = [
        {
            "input_id": rec["id"],
            "type": rec["type"],
            "admission_tier": tier,
            "original_content_sha256": rec.get("original_content_sha256", rec["content_sha256"]),
            "payload_sha256": rec["content_sha256"],
            "sanitized": bool(rec.get("sanitized", False)),
            "source_version": rec.get("source", {}).get("source_version"),
            "published_version": rec.get("source", {}).get("published_version"),
            "heading_path": rec.get("source", {}).get("heading_path", []),
            "page_refs": rec.get("source", {}).get("page_refs", []),
            "text": rec["text"],
        }
        for rec, tier in admitted_pairs
    ]
    atomic_write_json(readiness_dir / doc_name / "embedding_payloads.json", payloads)
    atomic_write_json(readiness_dir / doc_name / "embedding_readiness.json", asdict(result))


def _usage_to_dict(u: Usage) -> dict[str, Any]:
    return {
        "calls": u.calls,
        "input_tokens": u.input_tokens,
        "output_tokens": u.output_tokens,
        "cost_usd": str(u.cost_usd),
        "image_requests": u.image_requests,
    }


def _dict_to_usage(raw: dict[str, Any]) -> Usage:
    return Usage(
        calls=int(raw.get("calls", 0)),
        input_tokens=int(raw.get("input_tokens", 0)),
        output_tokens=int(raw.get("output_tokens", 0)),
        cost_usd=Decimal(str(raw.get("cost_usd", "0"))),
        image_requests=int(raw.get("image_requests", 0)),
    )


def _account_to_dict(acc: _Account) -> dict[str, Any]:
    return {
        "limit": _usage_to_dict(acc.limit),
        "confirmed": _usage_to_dict(acc.confirmed),
        "uncertain": _usage_to_dict(acc.uncertain),
        "pending": {tid: _usage_to_dict(u) for tid, u in acc.pending.items()},
        "blocked": acc.blocked,
    }


def _dict_to_account(raw: dict[str, Any]) -> _Account:
    acc = _Account(_dict_to_usage(raw["limit"]))
    acc.confirmed = _dict_to_usage(raw.get("confirmed", {}))
    acc.uncertain = _dict_to_usage(raw.get("uncertain", {}))
    # Any pending reservation from a prior crashed process must fail closed as uncertain.
    for pending_usage in (raw.get("pending") or {}).values():
        acc.uncertain += _dict_to_usage(pending_usage)
    acc.blocked = bool(raw.get("blocked", False))
    return acc


class PersistentUsageLedger(UsageLedger):
    """UsageLedger that atomically persists reservations and settlements across restarts."""

    def __init__(self, state_path: Path) -> None:
        super().__init__()
        self._state_path = state_path
        if state_path.is_file():
            raw = json.loads(state_path.read_text(encoding="utf-8"))
            if raw.get("global") is not None:
                self._global = _dict_to_account(raw["global"])
            for item in raw.get("accounts", []):
                scope = Scope(item["workspace_id"], item["job_id"])
                self._accounts[scope] = _dict_to_account(item["account"])

    def _save(self) -> None:
        payload = {
            "schema_version": "1.0",
            "global": _account_to_dict(self._global) if self._global is not None else None,
            "accounts": [
                {"workspace_id": s.workspace_id, "job_id": s.job_id, "account": _account_to_dict(a)}
                for s, a in self._accounts.items()
            ],
        }
        atomic_write_json(self._state_path, payload)

    def configure(self, scope: Scope, limit: Usage) -> None:
        with self._lock:
            super().configure(scope, limit)
            self._save()

    def configure_global(self, limit: Usage) -> None:
        with self._lock:
            super().configure_global(limit)
            self._save()

    def _reserve(self, scope: Scope, amount: Usage) -> str:
        with self._lock:
            ticket = super()._reserve(scope, amount)
            self._save()
            return ticket

    def _settle(self, scope: Scope, ticket: str, actual: Usage | None) -> None:
        with self._lock:
            super()._settle(scope, ticket, actual)
            self._save()
