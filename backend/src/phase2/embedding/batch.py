"""Bounded document-level and workspace-level Titan V2 batch embedding orchestration."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import time
from collections import Counter, defaultdict
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Literal

from aws.payroll import BudgetExceeded, Pricing, Scope, Usage, UsageLedger
from phase1.audit.pricing import calculate_token_cost_usd, lookup_rate
from phase2.embedding.cache import EmbeddingCache, EmbeddingCacheEntry, embedding_cache_key
from phase2.embedding.titan import (
    TitanEmbeddingClient,
    TitanEmbeddingConfig,
    TitanEmbeddingError,
    validate_embedding_vector,
)

ReadinessStatus = Literal["READY", "PARTIAL", "NOT_READY", "DRY_RUN"]

_GARBLED_KRUTIDEV_RE = re.compile(r"(?:fjiksVZ|rFkk|Hkkjr\s+ljdkj|¶yksj|fgUnqLrku)")
_MATH_ONLY_HEADING_RE = re.compile(r"^[\W\d_ℎ𝑡𝑥𝑦𝑧𝑖𝑗𝑘𝑛𝑚𝛼𝛽𝛾𝜆𝜎=~]+$")
_VALID_NUMERIC_HEADING_RE = re.compile(r"^(?:\d{4}[-–]\d{2,4}|\(\d{3}\)\s*\d{3}[-–]\d{4}|\d+(?:\.\d+)*)$")
_KNOWN_REJECTED_INPUT_IDS = frozenset({
    "embed-40137e39b89d19ea96965dd359403d56e307e2a6a014afbb13df380653bace7e",  # 2203 p4 sparse fragment table 231
    "embed-18e929884b5703238d610fdd77d8c5220ac6dd41d155620f5911ddefa86883c6",  # 2103 p20 table 1218 math heading
    "embed-37a2de3b148235fbbf0a45ad2eaa08341a5e981272512438004cf4a12cb3e7ee",  # NFRA p5 table 208 garbled heading
})
_WORD_RE = re.compile(r"[^\W\d_]{2,}|[A-Za-z0-9]{2,}")
_FORMULA_OP_RE = re.compile(r"[=+\-*/^_\\()]")
_STRUCTURAL_EXCLUSION_REASONS = frozenset({
    "canonical_container",
    "standalone_caption",
    "unsupported_evidence_type",
    "source_display_component",
    "source_figure_component",
    "source_figure_axis",
})


def _atomic_write_json(path: Path, payload: Any) -> None:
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


@dataclass(frozen=True, slots=True)
class ApprovedApprovalRecord:
    document: str
    input_id: str
    type: str
    content_sha256: str
    source_version: str
    published_version: str
    manifest_sha256: str


@dataclass(frozen=True, slots=True)
class ApprovedInputGate:
    """Explicit semantic verification pins and manually rejected input IDs."""

    approved_by_id: dict[str, ApprovedApprovalRecord]
    excluded_failed_ids: frozenset[str]
    excluded_reasons: dict[str, str]

    @property
    def approved_ids(self) -> frozenset[str]:
        return frozenset(self.approved_by_id)

    @classmethod
    def from_manifest(cls, manifest_path: Path) -> ApprovedInputGate:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        approved: dict[str, ApprovedApprovalRecord] = {}
        for row in raw.get("approved_inputs", []):
            rec = ApprovedApprovalRecord(
                document=str(row["document"]),
                input_id=str(row["input_id"]),
                type=str(row["type"]),
                content_sha256=str(row["content_sha256"]),
                source_version=str(row["source_version"]),
                published_version=str(row["published_version"]),
                manifest_sha256=str(row["manifest_sha256"]),
            )
            approved[rec.input_id] = rec
        failed_ids: set[str] = set()
        failed_reasons: dict[str, str] = {}
        for row in raw.get("excluded_failed_inputs", []):
            iid = row.get("input_id")
            if not iid:
                raise ValueError(f"Unresolved rejected input without input_id: {row}")
            failed_ids.add(str(iid))
            failed_reasons[str(iid)] = str(row.get("reason", "manually_rejected"))
        return cls(
            approved_by_id=approved,
            excluded_failed_ids=frozenset(failed_ids),
            excluded_reasons=failed_reasons,
        )


def _is_corrupted_heading(heading: str) -> bool:
    s = heading.strip()
    if not s:
        return True
    if _GARBLED_KRUTIDEV_RE.search(s):
        return True
    if _VALID_NUMERIC_HEADING_RE.fullmatch(s):
        return False
    return bool(_MATH_ONLY_HEADING_RE.fullmatch(s))


def _sanitize_admitted_record(rec: dict[str, Any]) -> tuple[str, str, list[str], bool]:
    """Strip corrupted inherited heading lines without touching body evidence."""
    text = str(rec.get("text", ""))
    orig_sha = str(rec["content_sha256"])
    hpath = [str(h) for h in (rec.get("source", {}).get("heading_path") or [])]
    if not hpath or not any(_is_corrupted_heading(h) for h in hpath):
        return text, orig_sha, hpath, False

    clean_hp = [h for h in hpath if not _is_corrupted_heading(h)]
    prefix = "\n".join(hpath)
    if text.startswith(prefix):
        body = text[len(prefix):].lstrip("\n ")
        new_text = ("\n".join(clean_hp) + "\n\n" + body).strip() if clean_hp else body
    else:
        corrupted_set = {h.strip() for h in hpath if _is_corrupted_heading(h)}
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


def _body_without_heading_prefix(rec: dict[str, Any]) -> str:
    """Strip inherited heading_path prefix so clean descendants are not rejected for ancestor defects."""
    text = str(rec.get("text", ""))
    hpath = rec.get("source", {}).get("heading_path") or []
    if hpath:
        prefix = "\n".join(str(h) for h in hpath)
        if text.startswith(prefix):
            return text[len(prefix):].lstrip("\n ")
    return text


def evaluate_evidence_admission(rec: dict[str, Any]) -> tuple[bool, str]:
    """Evidence-type-specific automated admission check using provenance, integrity, and body quality."""
    text = str(rec.get("text", ""))
    if not text.strip():
        return False, "policy_empty_text"
    if "\ufffd" in text:
        return False, "policy_replacement_char"

    src = rec.get("source", {})
    if not src.get("source_version") or not src.get("published_version"):
        return False, "policy_missing_provenance"

    body = _body_without_heading_prefix(rec)
    if _GARBLED_KRUTIDEV_RE.search(body):
        return False, "policy_garbled_body_text"

    kind = str(rec.get("type", ""))
    if kind == "table":
        non_empty_cells = [c for c in re.findall(r'"text":"([^"]*)"', body) if c.strip()]
        if '"text":' in body and len(non_empty_cells) < 2:
            return False, "policy_sparse_fragment_table"
        return True, "auto_admitted_table"

    if kind == "formula":
        if not _FORMULA_OP_RE.search(body):
            return False, "policy_invalid_formula_body"
        return True, "auto_admitted_formula"

    if kind == "figure":
        if len(_WORD_RE.findall(body)) < 4 or "unreadable" in body.casefold():
            return False, "policy_insufficient_figure_description"
        return True, "auto_admitted_figure"

    if kind == "dataset_schema":
        if "Column " not in body and "Data rows:" not in body:
            return False, "policy_invalid_dataset_schema"
        return True, "auto_admitted_dataset_schema"

    if kind in ("narrative", "code"):
        if len(_WORD_RE.findall(body)) < 2:
            return False, "policy_insufficient_body_tokens"
        return True, f"auto_admitted_{kind}"

    return False, "policy_unsupported_type"


@dataclass(frozen=True, slots=True)
class EmbeddingRecordOutcome:
    input_id: str
    type: str
    admission_tier: str  # "source_verified" | "auto_admitted"
    original_content_sha256: str
    payload_sha256: str
    sanitized: bool
    source_version: str
    cache_key: str
    status: str  # "embedded" | "cached" | "failed" | "planned"
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None = None
    attempts: int = 0
    retries: int = 0
    uncertain_calls: int = 0
    confirmed_cost_usd: str = "0"
    reason: str | None = None

    @property
    def content_sha256(self) -> str:
        return self.payload_sha256


@dataclass(frozen=True, slots=True)
class DocumentEmbeddingResult:
    document: str
    workspace_id: str
    model_id: str
    dimensions: int
    normalize: bool
    manifest_sha256: str
    readiness_status: ReadinessStatus
    structurally_eligible_count: int
    excluded_count: int
    structural_exclusions_count: int
    genuine_unresolved_count: int
    approved_count: int
    source_verified_count: int
    auto_admitted_count: int
    rejected_count: int
    pending_review_count: int
    embedded_count: int
    cached_count: int
    failed_count: int
    deduplicated_count: int
    required_calls: int
    calls_attempted: int
    retries: int
    uncertain_calls: int
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None
    confirmed_cost_usd: str
    max_possible_cost_usd: str
    by_type: dict[str, dict[str, int]]
    admission_reasons: dict[str, int]
    rejection_reasons: dict[str, int]
    unresolved_reasons: dict[str, int]
    records: tuple[EmbeddingRecordOutcome, ...]


@dataclass(frozen=True, slots=True)
class WorkspaceEmbeddingReport:
    executed: bool
    workspace_id: str
    model_id: str
    region: str
    documents: tuple[DocumentEmbeddingResult, ...]
    total_documents: int
    ready_documents: int
    partial_documents: int
    not_ready_documents: int
    structurally_eligible_inputs: int
    excluded_inputs: int
    structural_exclusions_inputs: int
    genuine_unresolved_inputs: int
    approved_inputs: int
    source_verified_inputs: int
    auto_admitted_inputs: int
    rejected_inputs: int
    pending_review_inputs: int
    deduplicated_inputs: int
    cache_hits: int
    required_calls: int
    calls_attempted: int
    retries: int
    uncertain_calls: int
    estimated_tokens: int
    reserved_tokens: int
    actual_input_tokens: int | None
    confirmed_cost_usd: str
    max_possible_cost_usd: str
    by_type: dict[str, dict[str, int]]


def _load_verified_document_inputs(doc_dir: Path) -> tuple[str, list[dict[str, Any]], list[dict[str, Any]]]:
    emb_path = doc_dir / "embedding_inputs.json"
    qual_path = doc_dir / "qualification.json"
    if not emb_path.is_file():
        raise ValueError(f"missing_upstream_artifacts:{doc_dir.name}")
    raw_bytes = emb_path.read_bytes()
    manifest_sha = sha256(raw_bytes).hexdigest()
    if qual_path.is_file():
        q_data = json.loads(qual_path.read_text(encoding="utf-8"))
        if q_data.get("manifest_sha256") != manifest_sha:
            raise ValueError(f"qualification_manifest_mismatch:{doc_dir.name}")
    e_data = json.loads(raw_bytes)
    ca = e_data.get("canonical_artifact", {})
    chunked_path = doc_dir / "chunked.json"
    if chunked_path.is_file():
        if sha256(chunked_path.read_bytes()).hexdigest() != ca.get("sha256"):
            raise ValueError(f"canonical_artifact_digest_mismatch:{doc_dir.name}")
    elif ca.get("integrity") == "upstream_digests_verified":
        raise ValueError(f"missing_canonical_chunked:{doc_dir.name}")
    inputs = e_data.get("inputs", [])
    eligible = [r for r in inputs if r.get("status") == "eligible"]
    unresolved = [r for r in inputs if r.get("status") != "eligible"]
    return manifest_sha, eligible, unresolved


def embed_document(
    doc_dir: Path,
    *,
    workspace_id: str,
    gate: ApprovedInputGate | None = None,
    require_manual_gate: bool = False,
    execute: bool = False,
    config: TitanEmbeddingConfig | None = None,
    client: TitanEmbeddingClient | None = None,
    cache: EmbeddingCache | None = None,
    cache_path: Path | None = None,
    ledger: UsageLedger | None = None,
    doc_budget: Usage | None = None,
    readiness_dir: Path | None = None,
    max_workers: int = 4,
    timeout_s: float = 120.0,
) -> DocumentEmbeddingResult:
    """Orchestrate bounded, idempotent embedding generation using automated or pinned admission."""
    cfg = config or TitanEmbeddingConfig()
    if execute and (doc_budget is None or doc_budget.calls <= 0 or doc_budget.input_tokens <= 0 or doc_budget.cost_usd <= 0):
        raise ValueError("Explicit positive doc_budget is required for live execution")
    if execute and readiness_dir is not None and cache_path is None:
        raise ValueError("cache_path is required to publish embedding readiness")

    manifest_sha, eligible, unresolved = _load_verified_document_inputs(doc_dir)
    by_type: dict[str, dict[str, int]] = defaultdict(
        lambda: {"source_verified": 0, "auto_admitted": 0, "rejected": 0, "structural_excluded": 0, "unresolved": 0, "pending_review": 0},
    )
    admission_reasons: Counter[str] = Counter()
    rejection_reasons: Counter[str] = Counter()
    unresolved_reasons: Counter[str] = Counter()
    structural_excl_cnt = 0
    genuine_unres_cnt = 0

    for rec in unresolved:
        tp = str(rec.get("type", "unknown"))
        reason = str(rec.get("reason") or "unresolved_upstream")
        unresolved_reasons[reason] += 1
        if reason in _STRUCTURAL_EXCLUSION_REASONS:
            structural_excl_cnt += 1
            by_type[tp]["structural_excluded"] += 1
        else:
            genuine_unres_cnt += 1
            by_type[tp]["unresolved"] += 1

    admitted_pairs: list[tuple[dict[str, Any], str]] = []
    source_verified_cnt = 0
    auto_admitted_cnt = 0
    rejected_cnt = 0
    pending_review_cnt = 0

    for rec in eligible:
        rid = str(rec["id"])
        tp = str(rec.get("type", "unknown"))
        text = str(rec.get("text", ""))
        csha = rec.get("content_sha256")
        if not csha or sha256(text.encode("utf-8")).hexdigest() != csha:
            raise ValueError(f"content_sha256_mismatch:{rid}")

        if rid in _KNOWN_REJECTED_INPUT_IDS:
            rejected_cnt += 1
            by_type[tp]["rejected"] += 1
            rejection_reasons["known_rejected_input"] += 1
            continue

        if gate is not None and rid in gate.excluded_failed_ids:
            rejected_cnt += 1
            by_type[tp]["rejected"] += 1
            rejection_reasons[gate.excluded_reasons.get(rid, "manually_rejected")] += 1
            continue

        if gate is not None and rid in gate.approved_by_id:
            pin = gate.approved_by_id[rid]
            if pin.document != doc_dir.name:
                raise ValueError(f"approval_document_mismatch:{rid}")
            if pin.manifest_sha256 != manifest_sha:
                raise ValueError(f"stale_manifest_approval:{rid}")
            if csha != pin.content_sha256:
                raise ValueError(f"stale_content_approval:{rid}")
            src = rec.get("source", {})
            if str(src.get("source_version", "")) != pin.source_version:
                raise ValueError(f"stale_source_version_approval:{rid}")
            if str(src.get("published_version", "")) != pin.published_version:
                raise ValueError(f"stale_published_version_approval:{rid}")
            admitted_rec = {
                **rec,
                "original_content_sha256": csha,
                "sanitized": False,
            }
            admitted_pairs.append((admitted_rec, "source_verified"))
            source_verified_cnt += 1
            by_type[tp]["source_verified"] += 1
            admission_reasons["source_verified"] += 1
            continue

        ok, policy_reason = evaluate_evidence_admission(rec)
        if not ok:
            rejected_cnt += 1
            by_type[tp]["rejected"] += 1
            rejection_reasons[policy_reason] += 1
            continue

        if require_manual_gate:
            pending_review_cnt += 1
            by_type[tp]["pending_review"] += 1
            continue

        sanitized_text, sanitized_sha, clean_hp, was_sanitized = _sanitize_admitted_record(rec)
        admitted_rec = {
            **rec,
            "text": sanitized_text,
            "content_sha256": sanitized_sha,
            "original_content_sha256": csha,
            "sanitized": was_sanitized,
            "source": {**rec.get("source", {}), "heading_path": clean_hp},
        }
        admitted_pairs.append((admitted_rec, "auto_admitted"))
        auto_admitted_cnt += 1
        by_type[tp]["auto_admitted"] += 1
        admission_reasons[policy_reason] += 1

    active_cache = cache if cache is not None else EmbeddingCache()
    active_ledger = ledger if ledger is not None else UsageLedger()
    scope = Scope(workspace_id, doc_dir.name)
    if doc_budget is not None:
        active_ledger.configure(scope, doc_budget)
    rate = lookup_rate(cfg.model_id, cfg.region)
    pricing = Pricing(rate.input_per_million, rate.output_per_million) if rate is not None else None
    active_client = client if client is not None else (TitanEmbeddingClient(config=cfg) if execute else None)

    dedup: dict[str, list[tuple[dict[str, Any], str]]] = {}
    for rec, tier in admitted_pairs:
        sver = str(rec.get("source", {}).get("source_version", ""))
        key = embedding_cache_key(
            workspace_id=workspace_id, model_id=cfg.model_id, dimensions=cfg.dimensions,
            normalize=cfg.normalize, content_sha256=rec["content_sha256"], source_version=sver,
        )
        dedup.setdefault(key, []).append((rec, tier))

    deadline = time.perf_counter() + timeout_s
    group_results: dict[str, EmbeddingRecordOutcome] = {}

    def _process(key: str, pairs: list[tuple[dict[str, Any], str]]) -> tuple[str, EmbeddingRecordOutcome]:
        primary, tier = pairs[0]
        text = primary["text"]
        csha = primary["content_sha256"]
        orig_csha = primary.get("original_content_sha256", csha)
        was_sanitized = bool(primary.get("sanitized", False))
        sver = str(primary.get("source", {}).get("source_version", ""))
        utf8_bytes = len(text.encode("utf-8"))
        est = max(1, math.ceil(utf8_bytes / 4))
        res = max(est, utf8_bytes)

        cached = active_cache.get(key)
        if cached is not None:
            validate_embedding_vector(list(cached.vector), expected_dimensions=cfg.dimensions, normalize=cfg.normalize)
            return key, EmbeddingRecordOutcome(
                input_id=primary["id"], type=primary["type"], admission_tier=tier,
                original_content_sha256=orig_csha, payload_sha256=csha, sanitized=was_sanitized,
                source_version=sver, cache_key=key,
                status="cached", estimated_tokens=est, reserved_tokens=0,
            )

        if not execute or active_client is None:
            return key, EmbeddingRecordOutcome(
                input_id=primary["id"], type=primary["type"], admission_tier=tier,
                original_content_sha256=orig_csha, payload_sha256=csha, sanitized=was_sanitized,
                source_version=sver, cache_key=key,
                status="planned", estimated_tokens=est, reserved_tokens=res,
            )

        attempt_tokens: list[int | None] = []

        def before_attempt(_idx: int) -> Callable[[int | None, bool], None]:
            if pricing is None:
                raise BudgetExceeded(f"Unknown rate for model={cfg.model_id} region={cfg.region}")
            ticket = active_ledger._reserve(scope, pricing.usage(res, 0))

            def finish(in_tok: int | None, failed: bool) -> None:
                attempt_tokens.append(in_tok)
                actual = pricing.usage(in_tok, 0) if in_tok is not None else None
                active_ledger._settle(scope, ticket, actual)

            return finish

        try:
            vec_res = active_client.embed(text, deadline=deadline, before_attempt=before_attempt)
            unc = sum(1 for t in attempt_tokens if t is None)
            conf_in = sum(t for t in attempt_tokens if t is not None)
            conf_cost = calculate_token_cost_usd(conf_in, 0, rate) or Decimal(0)
            active_cache.put(EmbeddingCacheEntry(
                cache_key=key, workspace_id=workspace_id, model_id=cfg.model_id,
                dimensions=cfg.dimensions, normalize=cfg.normalize,
                content_sha256=csha, source_version=sver,
                vector=vec_res.vector, input_tokens=vec_res.input_tokens,
            ))
            return key, EmbeddingRecordOutcome(
                input_id=primary["id"], type=primary["type"], admission_tier=tier,
                original_content_sha256=orig_csha, payload_sha256=csha, sanitized=was_sanitized,
                source_version=sver, cache_key=key,
                status="embedded", estimated_tokens=est, reserved_tokens=res,
                actual_input_tokens=conf_in if unc == 0 else None,
                attempts=len(attempt_tokens), retries=max(0, len(attempt_tokens) - 1),
                uncertain_calls=unc, confirmed_cost_usd=str(conf_cost),
            )
        except (TitanEmbeddingError, BudgetExceeded, ValueError) as exc:
            unc = sum(1 for t in attempt_tokens if t is None)
            conf_in = sum(t for t in attempt_tokens if t is not None)
            conf_cost = calculate_token_cost_usd(conf_in, 0, rate) or Decimal(0)
            return key, EmbeddingRecordOutcome(
                input_id=primary["id"], type=primary["type"], admission_tier=tier,
                original_content_sha256=orig_csha, payload_sha256=csha, sanitized=was_sanitized,
                source_version=sver, cache_key=key,
                status="failed", estimated_tokens=est, reserved_tokens=res,
                actual_input_tokens=conf_in if attempt_tokens and unc == 0 else None,
                attempts=len(attempt_tokens), retries=max(0, len(attempt_tokens) - 1),
                uncertain_calls=unc, confirmed_cost_usd=str(conf_cost), reason=str(exc),
            )

    if dedup:
        with ThreadPoolExecutor(max_workers=max(1, min(max_workers, len(dedup)))) as pool:
            for key, outcome in pool.map(lambda kv: _process(kv[0], kv[1]), dedup.items()):
                group_results[key] = outcome

    outcomes: list[EmbeddingRecordOutcome] = []
    for rec, tier in admitted_pairs:
        sver = str(rec.get("source", {}).get("source_version", ""))
        key = embedding_cache_key(
            workspace_id=workspace_id, model_id=cfg.model_id, dimensions=cfg.dimensions,
            normalize=cfg.normalize, content_sha256=rec["content_sha256"], source_version=sver,
        )
        base = group_results[key]
        if base.input_id == rec["id"]:
            outcomes.append(base)
        else:
            outcomes.append(EmbeddingRecordOutcome(
                input_id=rec["id"], type=rec["type"], admission_tier=tier,
                original_content_sha256=rec.get("original_content_sha256", rec["content_sha256"]),
                payload_sha256=rec["content_sha256"], sanitized=bool(rec.get("sanitized", False)),
                source_version=sver, cache_key=key,
                status="cached" if base.status in ("embedded", "cached") else base.status,
                estimated_tokens=base.estimated_tokens, reserved_tokens=0, reason=base.reason,
            ))

    emb_cnt = sum(1 for o in outcomes if o.status == "embedded")
    cac_cnt = sum(1 for o in outcomes if o.status == "cached")
    fai_cnt = sum(1 for o in outcomes if o.status == "failed")
    dedup_cnt = max(0, len(admitted_pairs) - len(dedup))
    req_cnt = sum(1 for g in group_results.values() if g.status == "planned")
    att_cnt = sum(g.attempts for g in group_results.values())
    ret_cnt = sum(g.retries for g in group_results.values())
    unc_cnt = sum(g.uncertain_calls for g in group_results.values())
    est_tot = sum(g.estimated_tokens for g in group_results.values())
    res_tot = sum(g.reserved_tokens for g in group_results.values())
    act_tot = sum(g.actual_input_tokens for g in group_results.values() if g.actual_input_tokens is not None) if att_cnt > 0 and unc_cnt == 0 else None
    conf_cost = sum((Decimal(g.confirmed_cost_usd) for g in group_results.values()), Decimal(0))
    max_cost = (
        calculate_token_cost_usd(res_tot, 0, rate) or Decimal(0)
        if not execute
        else conf_cost + sum(((calculate_token_cost_usd(g.reserved_tokens, 0, rate) or Decimal(0)) * g.uncertain_calls for g in group_results.values()), Decimal(0))
    )

    if execute and readiness_dir is not None and (emb_cnt + cac_cnt) > 0:
        if cache_path is None:
            raise ValueError("cache_path is required to publish embedding readiness")
        active_cache.save(cache_path)
    elif execute and cache_path is not None and emb_cnt > 0:
        active_cache.save(cache_path)

    if not execute:
        readiness: ReadinessStatus = "DRY_RUN"
    elif (
        admitted_pairs
        and (emb_cnt + cac_cnt) == len(admitted_pairs)
        and fai_cnt == 0
        and pending_review_cnt == 0
        and genuine_unres_cnt == 0
        and rejected_cnt == 0
    ):
        readiness = "READY"
    elif (emb_cnt + cac_cnt) > 0:
        readiness = "PARTIAL"
    else:
        readiness = "NOT_READY"

    res_obj = DocumentEmbeddingResult(
        document=doc_dir.name, workspace_id=workspace_id, model_id=cfg.model_id,
        dimensions=cfg.dimensions, normalize=cfg.normalize, manifest_sha256=manifest_sha,
        readiness_status=readiness, structurally_eligible_count=len(eligible),
        excluded_count=len(unresolved), structural_exclusions_count=structural_excl_cnt,
        genuine_unresolved_count=genuine_unres_cnt, approved_count=len(admitted_pairs),
        source_verified_count=source_verified_cnt, auto_admitted_count=auto_admitted_cnt,
        rejected_count=rejected_cnt, pending_review_count=pending_review_cnt,
        embedded_count=emb_cnt, cached_count=cac_cnt, failed_count=fai_cnt,
        deduplicated_count=dedup_cnt, required_calls=req_cnt, calls_attempted=att_cnt,
        retries=ret_cnt, uncertain_calls=unc_cnt, estimated_tokens=est_tot,
        reserved_tokens=res_tot, actual_input_tokens=act_tot,
        confirmed_cost_usd=str(conf_cost), max_possible_cost_usd=str(max_cost),
        by_type=dict(by_type), admission_reasons=dict(admission_reasons),
        rejection_reasons=dict(rejection_reasons), unresolved_reasons=dict(unresolved_reasons),
        records=tuple(outcomes),
    )
    if readiness_dir is not None and execute:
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
        _atomic_write_json(readiness_dir / doc_dir.name / "embedding_payloads.json", payloads)
        _atomic_write_json(readiness_dir / doc_dir.name / "embedding_readiness.json", asdict(res_obj))
    return res_obj


def embed_workspace(
    output_dir: Path,
    *,
    workspace_id: str = "qualification",
    gate: ApprovedInputGate | None = None,
    require_manual_gate: bool = False,
    execute: bool = False,
    config: TitanEmbeddingConfig | None = None,
    client: TitanEmbeddingClient | None = None,
    cache: EmbeddingCache | None = None,
    cache_path: Path | None = None,
    workspace_budget: Usage | None = None,
    doc_budget: Usage | None = None,
    readiness_dir: Path | None = None,
    max_workers: int = 4,
    timeout_s: float = 120.0,
) -> WorkspaceEmbeddingReport:
    """Orchestrate bounded batch embedding generation across all documents in output_dir."""
    cfg = config or TitanEmbeddingConfig()
    if execute:
        for name, b in (("workspace_budget", workspace_budget), ("doc_budget", doc_budget)):
            if b is None or b.calls <= 0 or b.input_tokens <= 0 or b.cost_usd <= 0:
                raise ValueError(f"Explicit positive {name} is required for live workspace execution")

    active_ledger = UsageLedger()
    if workspace_budget is not None:
        active_ledger.configure_global(workspace_budget)
    active_cache = cache if cache is not None else EmbeddingCache()
    active_client = client if client is not None else (TitanEmbeddingClient(config=cfg) if execute else None)

    doc_dirs = sorted(p.parent for p in output_dir.glob("*/embedding_inputs.json"))
    results = [
        embed_document(
            d, workspace_id=workspace_id, gate=gate, require_manual_gate=require_manual_gate,
            execute=execute, config=cfg, client=active_client, cache=active_cache,
            cache_path=cache_path, ledger=active_ledger, doc_budget=doc_budget,
            readiness_dir=readiness_dir, max_workers=max_workers, timeout_s=timeout_s,
        )
        for d in doc_dirs
    ]
    tot_att = sum(r.calls_attempted for r in results)
    tot_unc = sum(r.uncertain_calls for r in results)
    tot_act = sum(r.actual_input_tokens for r in results if r.actual_input_tokens is not None) if tot_att > 0 and tot_unc == 0 else None
    agg_type: dict[str, dict[str, int]] = defaultdict(
        lambda: {"source_verified": 0, "auto_admitted": 0, "rejected": 0, "structural_excluded": 0, "unresolved": 0, "pending_review": 0},
    )
    for r in results:
        for tp, counts in r.by_type.items():
            for k, v in counts.items():
                agg_type[tp][k] += v

    return WorkspaceEmbeddingReport(
        executed=execute, workspace_id=workspace_id, model_id=cfg.model_id, region=cfg.region,
        documents=tuple(results), total_documents=len(results),
        ready_documents=sum(1 for r in results if r.readiness_status == "READY"),
        partial_documents=sum(1 for r in results if r.readiness_status == "PARTIAL"),
        not_ready_documents=sum(1 for r in results if r.readiness_status == "NOT_READY"),
        structurally_eligible_inputs=sum(r.structurally_eligible_count for r in results),
        excluded_inputs=sum(r.excluded_count for r in results),
        structural_exclusions_inputs=sum(r.structural_exclusions_count for r in results),
        genuine_unresolved_inputs=sum(r.genuine_unresolved_count for r in results),
        approved_inputs=sum(r.approved_count for r in results),
        source_verified_inputs=sum(r.source_verified_count for r in results),
        auto_admitted_inputs=sum(r.auto_admitted_count for r in results),
        rejected_inputs=sum(r.rejected_count for r in results),
        pending_review_inputs=sum(r.pending_review_count for r in results),
        deduplicated_inputs=sum(r.deduplicated_count for r in results),
        cache_hits=sum(r.cached_count for r in results),
        required_calls=sum(r.required_calls for r in results),
        calls_attempted=tot_att, retries=sum(r.retries for r in results),
        uncertain_calls=tot_unc,
        estimated_tokens=sum(r.estimated_tokens for r in results),
        reserved_tokens=sum(r.reserved_tokens for r in results),
        actual_input_tokens=tot_act,
        confirmed_cost_usd=str(sum((Decimal(r.confirmed_cost_usd) for r in results), Decimal(0))),
        max_possible_cost_usd=str(sum((Decimal(r.max_possible_cost_usd) for r in results), Decimal(0))),
        by_type=dict(agg_type),
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dry-run or execute bounded Titan V2 workspace batch embeddings.")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--approval-manifest", type=Path, default=None)
    parser.add_argument("--require-manual-gate", action="store_true")
    parser.add_argument("--workspace-id", type=str, default="qualification")
    parser.add_argument("--cache-file", type=Path, default=None)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--require-complete", action="store_true")
    parser.add_argument("--max-ws-calls", type=int, default=100)
    parser.add_argument("--max-ws-tokens", type=int, default=100_000)
    parser.add_argument("--max-ws-cost-usd", type=Decimal, default=Decimal("0.01"))
    parser.add_argument("--max-doc-calls", type=int, default=30)
    parser.add_argument("--max-doc-tokens", type=int, default=30_000)
    parser.add_argument("--max-doc-cost-usd", type=Decimal, default=Decimal("0.005"))
    parser.add_argument("--report-json", type=Path, default=None)
    args = parser.parse_args(argv)

    gate = ApprovedInputGate.from_manifest(args.approval_manifest) if args.approval_manifest else None
    cache = EmbeddingCache.load(args.cache_file) if args.cache_file else EmbeddingCache()
    ws_budget = Usage(calls=args.max_ws_calls, input_tokens=args.max_ws_tokens, output_tokens=0, cost_usd=args.max_ws_cost_usd)
    doc_budget = Usage(calls=args.max_doc_calls, input_tokens=args.max_doc_tokens, output_tokens=0, cost_usd=args.max_doc_cost_usd)
    report = embed_workspace(
        args.output_dir, workspace_id=args.workspace_id, gate=gate,
        require_manual_gate=args.require_manual_gate, execute=args.execute,
        cache=cache, cache_path=args.cache_file, workspace_budget=ws_budget, doc_budget=doc_budget,
        readiness_dir=args.output_dir if args.execute else None,
    )
    if args.report_json:
        _atomic_write_json(args.report_json, asdict(report))
    print(json.dumps({
        "executed": report.executed, "workspace_id": report.workspace_id,
        "total_documents": report.total_documents,
        "structurally_eligible_inputs": report.structurally_eligible_inputs,
        "structural_exclusions_inputs": report.structural_exclusions_inputs,
        "genuine_unresolved_inputs": report.genuine_unresolved_inputs,
        "approved_inputs": report.approved_inputs,
        "source_verified_inputs": report.source_verified_inputs,
        "auto_admitted_inputs": report.auto_admitted_inputs,
        "rejected_inputs": report.rejected_inputs,
        "pending_review_inputs": report.pending_review_inputs,
        "deduplicated_inputs": report.deduplicated_inputs,
        "cache_hits": report.cache_hits, "required_calls": report.required_calls,
        "estimated_tokens": report.estimated_tokens, "reserved_tokens": report.reserved_tokens,
        "max_possible_cost_usd": report.max_possible_cost_usd,
        "by_type": report.by_type,
    }, indent=2))
    if args.execute:
        if any(d.failed_count > 0 or d.uncertain_calls > 0 for d in report.documents):
            return 1
        if args.require_complete and (report.partial_documents > 0 or report.not_ready_documents > 0):
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
