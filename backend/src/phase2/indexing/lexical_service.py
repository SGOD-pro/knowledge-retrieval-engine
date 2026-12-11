"""Phase 2 BM25 lexical indexing, deletion, and workspace-isolated search."""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from typing import Any

from phase2.embedding.admission import (
    admit_document_inputs,
    load_document_admission_inputs,
    load_document_rejections,
)
from phase2.embedding.contracts import ApprovedInputGate
from phase2.embedding.persistence import atomic_write_json
from phase2.indexing.lexical_contracts import (
    DocumentLexicalResult,
    LexicalIndexConfig,
    LexicalIndexRecord,
    LexicalIndexStatus,
    LexicalSearchHit,
    WorkspaceLexicalReport,
)
from phase2.indexing.lexical_store import BM25LexicalIndexStore


def _build_searchable_text(rec: dict[str, Any]) -> str:
    """Combine sanitized heading_path and canonical evidence text for lexical matching."""
    text = str(rec.get("text", "")).strip()
    hpath = [str(h).strip() for h in (rec.get("source", {}).get("heading_path") or []) if str(h).strip()]
    if not hpath:
        return text
    prefix = "\n".join(hpath)
    if text.startswith(prefix):
        return text
    return f"{prefix}\n\n{text}"


def index_document_lexical(
    doc_dir: Path,
    *,
    workspace_id: str,
    store: BM25LexicalIndexStore,
    config: LexicalIndexConfig | None = None,
    gate: ApprovedInputGate | None = None,
    index_state_dir: Path | None = None,
    activate: bool = True,
    cleanup_stale: bool = True,
    generation_id: str | None = None,
) -> DocumentLexicalResult:
    """Independently screen canonical evidence and atomically publish a BM25 lexical generation."""
    cfg = config or LexicalIndexConfig()
    t0 = time.perf_counter()
    generation_id = generation_id or uuid.uuid4().hex[:16]

    manifest_sha, eligible, unresolved, coverage_blockers = load_document_admission_inputs(doc_dir)
    rejections = load_document_rejections(doc_dir)
    admission = admit_document_inputs(
        doc_dir.name,
        manifest_sha,
        eligible,
        unresolved,
        gate=gate,
        rejections=rejections,
    )

    records: list[LexicalIndexRecord] = []
    for rec, tier in admission.admitted_pairs:
        src = rec.get("source", {})
        sver = str(src.get("source_version") or "")
        pver = str(src.get("published_version") or "")
        if not sver or not pver:
            raise ValueError(f"missing_provenance:{doc_dir.name}:{rec['id']}")
        iid = str(rec["id"])
        records.append(LexicalIndexRecord(
            doc_key=f"{workspace_id}:{doc_dir.name}:{iid}:{generation_id}",
            workspace_id=workspace_id,
            document=doc_dir.name,
            input_id=iid,
            evidence_type=str(rec["type"]),
            admission_tier=tier,
            original_content_sha256=str(rec.get("original_content_sha256", rec["content_sha256"])),
            payload_sha256=str(rec["content_sha256"]),
            sanitized=bool(rec.get("sanitized", False)),
            source_version=sver,
            published_version=pver,
            heading_path=tuple(str(h) for h in (src.get("heading_path") or ())),
            page_refs=tuple(int(pg) for pg in (src.get("page_refs") or ())),
            text=str(rec["text"]),
            searchable_text=_build_searchable_text(rec),
            index_generation=generation_id,
        ))

    src_ver = records[0].source_version if records else ""
    pub_ver = records[0].published_version if records else ""

    with store.document_lock(workspace_id, doc_dir.name):
        store.stage_generation(workspace_id, doc_dir.name, generation_id, records)
        if activate:
            store.activate_generation(workspace_id, doc_dir.name, generation_id)
        deleted_stale = (
            store.delete_stale_generations(workspace_id, doc_dir.name, generation_id)
            if activate and cleanup_stale
            else 0
        )

        if not records:
            status: LexicalIndexStatus = "UNAVAILABLE"
        elif admission.rejected_count == 0 and admission.genuine_unresolved_count == 0 and not coverage_blockers:
            status = "INDEXED"
        else:
            status = "PARTIAL"

        digest_payload = [
            {"input_id": r.input_id, "payload_sha256": r.payload_sha256, "source_version": r.source_version}
            for r in records
        ]
        index_sha = sha256(json.dumps(digest_payload, sort_keys=True).encode("utf-8")).hexdigest()
        result = DocumentLexicalResult(
            document=doc_dir.name,
            workspace_id=workspace_id,
            status=status,
            indexed_count=len(records),
            excluded_rejected_count=admission.rejected_count,
            excluded_unresolved_count=admission.genuine_unresolved_count,
            excluded_structural_count=admission.structural_exclusions_count,
            deleted_stale_count=deleted_stale,
            source_version=src_ver,
            published_version=pub_ver,
            index_sha256=index_sha,
            build_ms=round((time.perf_counter() - t0) * 1000.0, 3),
            index_generation=generation_id,
            coverage_blockers=coverage_blockers,
        )
        if index_state_dir is not None:
            atomic_write_json(index_state_dir / doc_dir.name / "lexical_index_manifest.json", asdict(result))
        return result


def index_workspace_lexical(
    output_dir: Path,
    *,
    workspace_id: str,
    store: BM25LexicalIndexStore,
    config: LexicalIndexConfig | None = None,
    gate: ApprovedInputGate | None = None,
    index_state_dir: Path | None = None,
) -> WorkspaceLexicalReport:
    """Build BM25 lexical index across all documents with embedding_inputs.json in output_dir."""
    cfg = config or LexicalIndexConfig()
    t0 = time.perf_counter()
    doc_dirs = sorted(p.parent for p in output_dir.glob("*/embedding_inputs.json"))
    results = [
        index_document_lexical(
            d, workspace_id=workspace_id, store=store, config=cfg,
            gate=gate, index_state_dir=index_state_dir,
        )
        for d in doc_dirs
    ]
    return WorkspaceLexicalReport(
        workspace_id=workspace_id,
        index_name=cfg.index_name,
        total_documents=len(results),
        indexed_documents=sum(1 for r in results if r.status == "INDEXED"),
        partial_documents=sum(1 for r in results if r.status == "PARTIAL"),
        unavailable_documents=sum(1 for r in results if r.status == "UNAVAILABLE"),
        total_indexed_records=sum(r.indexed_count for r in results),
        total_excluded_rejected=sum(r.excluded_rejected_count for r in results),
        total_excluded_unresolved=sum(r.excluded_unresolved_count for r in results),
        total_excluded_structural=sum(r.excluded_structural_count for r in results),
        total_deleted_stale=sum(r.deleted_stale_count for r in results),
        build_ms=round((time.perf_counter() - t0) * 1000.0, 3),
        documents=tuple(results),
    )


def remove_document_from_lexical_index(
    workspace_id: str,
    document: str,
    *,
    store: BM25LexicalIndexStore,
    index_state_dir: Path | None = None,
) -> int:
    """Atomically deactivate and delete a document's BM25 lexical index."""
    with store.document_lock(workspace_id, document):
        removed = store.deactivate_and_delete(workspace_id, document)
        if index_state_dir is not None:
            (index_state_dir / document / "lexical_index_manifest.json").unlink(missing_ok=True)
        return removed


def search_lexical_index(
    query: str,
    *,
    workspace_id: str,
    store: BM25LexicalIndexStore,
    config: LexicalIndexConfig | None = None,
    limit: int = 10,
    document: str | None = None,
    evidence_type: str | None = None,
    generation_by_document: dict[str, str] | None = None,
) -> list[LexicalSearchHit]:
    """Search the active or committed BM25 lexical generations for workspace_id."""
    cfg = config or LexicalIndexConfig()
    return store.search(
        cfg,
        workspace_id,
        query,
        limit=limit,
        document=document,
        evidence_type=evidence_type,
        generation_by_document=generation_by_document,
    )
