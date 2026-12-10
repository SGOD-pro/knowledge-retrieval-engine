"""Atomic persistence for embedding caches, sanitized payloads, and readiness manifests."""

from __future__ import annotations

import json
import os
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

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
