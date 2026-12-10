"""Qualification contracts and upstream verification for Titan V2 benchmark tooling."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class ApprovedEmbeddingSpec:
    document: str
    input_id: str
    type: str
    content_sha256: str
    source_version: str
    manifest_sha256: str
    utf8_bytes: int
    published_version: str = ""


@dataclass(frozen=True, slots=True)
class VerifiedApprovedInput:
    spec: ApprovedEmbeddingSpec
    text: str
    estimated_tokens: int
    reserved_tokens: int


@dataclass(frozen=True, slots=True)
class TitanItemResult:
    document: str
    input_id: str
    type: str
    content_sha256: str
    source_version: str
    cache_key: str
    status: str  # "embedded" | "cached" | "failed" | "planned"
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None = None
    attempts: int = 0
    retries: int = 0
    uncertain_calls: int = 0
    latency_ms: float = 0.0
    cost_usd: str | None = None
    confirmed_cost_usd: str = "0"
    max_possible_cost_usd: str | None = None
    reason: str | None = None
    vector_norm: float | None = None


@dataclass(frozen=True, slots=True)
class TitanQualificationReport:
    executed: bool
    model_id: str
    region: str
    dimensions: int
    normalize: bool
    workspace_id: str
    items: tuple[TitanItemResult, ...]
    total_inputs: int
    unique_inputs: int
    deduplicated_inputs: int
    cache_hits: int
    calls_attempted: int
    retries: int
    uncertain_calls: int
    validation_passed: int
    failed_count: int
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None
    cost_usd: str | None
    confirmed_cost_usd: str
    max_possible_cost_usd: str | None
    p50_latency_ms: float | None
    p95_latency_ms: float | None
    acceptance_checks: dict[str, str]


def load_approved_specs(manifest_path: Path) -> tuple[ApprovedEmbeddingSpec, ...]:
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    return tuple(ApprovedEmbeddingSpec(**row) for row in raw["approved_inputs"])


def verify_approved_inputs(
    specs: tuple[ApprovedEmbeddingSpec, ...],
    output_dir: Path,
) -> tuple[VerifiedApprovedInput, ...]:
    """Verify upstream manifest integrity, content hashes, and source versions without altering text."""
    verified: list[VerifiedApprovedInput] = []
    manifest_cache: dict[str, dict[str, Any]] = {}
    for spec in specs:
        doc_dir = output_dir / spec.document
        if spec.document not in manifest_cache:
            q_data = json.loads((doc_dir / "qualification.json").read_text(encoding="utf-8"))
            raw_bytes = (doc_dir / "embedding_inputs.json").read_bytes()
            if q_data.get("manifest_sha256") != spec.manifest_sha256:
                raise ValueError(f"qualification_manifest_mismatch:{spec.document}")
            if sha256(raw_bytes).hexdigest() != spec.manifest_sha256:
                raise ValueError(f"embedding_manifest_digest_mismatch:{spec.document}")
            e_data = json.loads(raw_bytes)
            ca = e_data.get("canonical_artifact", {})
            allowed_integrity = {"upstream_digests_verified"} if spec.type != "dataset_schema" else {"upstream_digests_verified", "chunked_artifact_only"}
            if ca.get("integrity") not in allowed_integrity:
                raise ValueError(f"upstream_integrity_unverified:{spec.document}")
            chunked_path = doc_dir / "chunked.json"
            if chunked_path.exists() and sha256(chunked_path.read_bytes()).hexdigest() != ca.get("sha256"):
                raise ValueError(f"canonical_artifact_digest_mismatch:{spec.document}")
            manifest_cache[spec.document] = {row["id"]: row for row in e_data.get("inputs", [])}

        record = manifest_cache[spec.document].get(spec.input_id)
        if record is None or record.get("status") != "eligible":
            raise ValueError(f"input_not_eligible:{spec.document}:{spec.input_id}")
        if record.get("content_sha256") != spec.content_sha256:
            raise ValueError(f"content_sha256_mismatch:{spec.input_id}")
        if str(record.get("source", {}).get("source_version")) != spec.source_version:
            raise ValueError(f"source_version_mismatch:{spec.input_id}")
        text = record.get("text", "")
        if sha256(text.encode("utf-8")).hexdigest() != spec.content_sha256:
            raise ValueError(f"approved_text_modified:{spec.input_id}")

        utf8_bytes = len(text.encode("utf-8"))
        est = max(1, math.ceil(utf8_bytes / 4))
        res = max(est, utf8_bytes)
        verified.append(VerifiedApprovedInput(spec=spec, text=text, estimated_tokens=est, reserved_tokens=res))
    return tuple(verified)
