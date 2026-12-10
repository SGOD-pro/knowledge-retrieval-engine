"""Workspace-safe, content-hash embedding cache with model and config identity."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock


def embedding_cache_key(
    *,
    workspace_id: str,
    model_id: str,
    dimensions: int,
    normalize: bool,
    content_sha256: str,
    source_version: str,
) -> str:
    """Derive a collision-resistant cache key isolated by workspace, model, config, content, and source version."""
    identity = f"{workspace_id}\0{model_id}\0{dimensions}\0{int(normalize)}\0{content_sha256}\0{source_version}"
    return sha256(identity.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class EmbeddingCacheEntry:
    cache_key: str
    workspace_id: str
    model_id: str
    dimensions: int
    normalize: bool
    content_sha256: str
    source_version: str
    vector: tuple[float, ...]
    input_tokens: int | None


class EmbeddingCache:
    """Thread-safe JSON-backed cache storing only validated embedding vectors."""

    def __init__(self, entries: dict[str, EmbeddingCacheEntry] | None = None) -> None:
        self._lock = Lock()
        self._entries: dict[str, EmbeddingCacheEntry] = dict(entries or {})

    def get(self, cache_key: str) -> EmbeddingCacheEntry | None:
        with self._lock:
            return self._entries.get(cache_key)

    def put(self, entry: EmbeddingCacheEntry) -> None:
        with self._lock:
            self._entries[entry.cache_key] = entry

    def keys(self) -> frozenset[str]:
        with self._lock:
            return frozenset(self._entries)

    @classmethod
    def load(cls, path: Path) -> EmbeddingCache:
        if not path.exists():
            return cls()
        raw = json.loads(path.read_text(encoding="utf-8"))
        entries = {
            k: EmbeddingCacheEntry(
                cache_key=v["cache_key"],
                workspace_id=v["workspace_id"],
                model_id=v["model_id"],
                dimensions=int(v["dimensions"]),
                normalize=bool(v["normalize"]),
                content_sha256=v["content_sha256"],
                source_version=v["source_version"],
                vector=tuple(float(x) for x in v["vector"]),
                input_tokens=v.get("input_tokens"),
            )
            for k, v in raw.items()
        }
        return cls(entries)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            payload = {k: asdict(v) for k, v in self._entries.items()}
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
