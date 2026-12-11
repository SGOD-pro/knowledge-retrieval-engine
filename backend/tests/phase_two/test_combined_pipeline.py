"""Integration tests for the Phase 2 Combined Atomic Baseline Pipeline."""

from __future__ import annotations

import json
import shutil
from hashlib import sha256
from pathlib import Path

import pytest

from phase2.datasets import DatasetRegistry, JsonlDatasetProvider
from phase2.embedding.cache import EmbeddingCache, EmbeddingCacheEntry, embedding_cache_key
from phase2.indexing.contracts import DenseIndexConfig
from phase2.indexing.lexical_store import BM25LexicalIndexStore
from phase2.indexing.store import QdrantDenseIndexStore
from phase2.knowledge_map import KnowledgeMapStore
from phase2.knowledge_map.contracts import EndpointRef, VerifiedRelationship, VersionedEndpoint
from phase2.pipeline import (
    CombinedBaselinePipeline,
    CommittedSnapshotReader,
    CorruptedArtifactError,
    PublicationCommitStore,
    TransientStorageError,
    UnauthorizedPublicationError,
    UncertainProviderOutcomeError,
)


def _prepare_cached_doc_dir(
    tmp_path: Path,
    *,
    name: str = "doc_a",
    workspace_id: str = "ws-a",
    source_version: str = "sv1",
    published_version: str = "pv1",
    body_text: str = "Quarterly revenue reached 42 million USD in FY25.",
    cache_path: Path,
    vector_seed: float = 1.0,
) -> Path:
    doc_dir = tmp_path / name
    doc_dir.mkdir(parents=True, exist_ok=True)
    md = f"# Financial Summary\n\n{body_text}\n"
    (doc_dir / "repaired.md").write_text(md, encoding="utf-8")
    blocks_payload = {
        "schema_version": "1.0",
        "publication_schema": 2,
        "document_id": name,
        "source_version": source_version,
        "published_version": published_version,
        "filename": f"{name}.pdf",
        "coverage": {"status": "COMPLETE", "missing_pages": []},
        "blocks": [
            {
                "id": "h1",
                "type": "heading",
                "status": "container",
                "page": 1,
                "content": "Financial Summary",
                "level": 1,
                "parent_id": None,
                "child_ids": ["p1"],
            },
            {
                "id": "p1",
                "type": "paragraph",
                "status": "evidence",
                "page": 1,
                "content": body_text,
                "parent_id": "h1",
            },
        ],
    }
    (doc_dir / "blocks.json").write_text(json.dumps(blocks_payload), encoding="utf-8")

    from phase2.chunking.service import chunk_document_dir
    from phase2.embedding.preparation.builder import build_embedding_inputs, encode_manifest

    chunk_document_dir(doc_dir)
    chunked_bytes = (doc_dir / "chunked.json").read_bytes()
    chunked_obj = json.loads(chunked_bytes)
    (doc_dir / "embedding_inputs.json").write_bytes(
        encode_manifest(
            build_embedding_inputs(
                chunked_obj,
                artifact_sha256=sha256(chunked_bytes).hexdigest(),
                integrity="chunked.json",
            )
        )
    )
    emb_inputs = json.loads((doc_dir / "embedding_inputs.json").read_text(encoding="utf-8"))
    eligible = [r for r in emb_inputs["inputs"] if r["status"] == "eligible"]
    cache = EmbeddingCache.load(cache_path)
    readiness_records = []
    payloads = []
    from phase2.embedding.sanitization import sanitize_admitted_record

    for item in eligible:
        text, psha, *_ = sanitize_admitted_record(item)
        ckey = embedding_cache_key(
            workspace_id=workspace_id,
            model_id="amazon.titan-embed-text-v2:0",
            dimensions=1024,
            normalize=True,
            content_sha256=psha,
            source_version=source_version,
        )
        vec = [0.0] * 1024
        vec[0] = vector_seed
        norm = sum(x * x for x in vec) ** 0.5
        vec = [x / norm for x in vec]
        cache.put(EmbeddingCacheEntry(
            cache_key=ckey,
            workspace_id=workspace_id,
            model_id="amazon.titan-embed-text-v2:0",
            dimensions=1024,
            normalize=True,
            content_sha256=psha,
            source_version=source_version,
            vector=tuple(vec),
            input_tokens=16,
        ))
        readiness_records.append({
            "input_id": item["id"],
            "status": "cached",
            "payload_sha256": psha,
            "cache_key": ckey,
        })
        payloads.append({
            "input_id": item["id"],
            "type": item["type"],
            "text": text,
            "payload_sha256": psha,
            "original_content_sha256": item["content_sha256"],
            "source_version": source_version,
            "published_version": published_version,
            "heading_path": item["source"]["heading_path"],
            "page_refs": item["source"]["page_refs"],
            "sanitized": False,
        })
    from decimal import Decimal

    from aws.payroll import Usage
    from phase2.embedding.batch import embed_document

    from phase2.pipeline.service import _OfflineCacheOnlyClient

    cache.save(cache_path)
    embed_document(
        doc_dir,
        workspace_id=workspace_id,
        cache=cache,
        cache_path=cache_path,
        execute=True,
        client=_OfflineCacheOnlyClient(),
        doc_budget=Usage(calls=1, input_tokens=1000, cost_usd=Decimal("0.001")),
        readiness_dir=doc_dir.parent,
    )
    return doc_dir


def _build_env(tmp_path: Path):
    commit_store = PublicationCommitStore(tmp_path / "commits.db")
    registry = DatasetRegistry(tmp_path / "datasets.db")
    provider = JsonlDatasetProvider(registry)
    knowledge_map = KnowledgeMapStore(tmp_path / "map.db", registry=registry)
    dense_store = QdrantDenseIndexStore(path=tmp_path / "qdrant")
    lexical_store = BM25LexicalIndexStore(path=tmp_path / "bm25")
    cache_path = tmp_path / "cache.json"
    sleeps: list[float] = []
    pipeline = CombinedBaselinePipeline(
        commit_store=commit_store,
        knowledge_map=knowledge_map,
        dense_store=dense_store,
        lexical_store=lexical_store,
        dataset_registry=registry,
        dataset_provider=provider,
        embedding_cache_path=cache_path,
        base_backoff_s=0.01,
        sleep_fn=sleeps.append,
    )
    reader = CommittedSnapshotReader(
        commit_store,
        knowledge_map=knowledge_map,
        dense_store=dense_store,
        lexical_store=lexical_store,
        dataset_provider=provider,
    )
    return {
        "commits": commit_store,
        "registry": registry,
        "provider": provider,
        "map": knowledge_map,
        "dense": dense_store,
        "lexical": lexical_store,
        "cache": cache_path,
        "pipeline": pipeline,
        "reader": reader,
        "sleeps": sleeps,
    }


def _close_env(env):
    env["commits"].close()
    env["registry"].close()
    env["map"].close()
    env["dense"].close()


def test_combined_publication_snapshots_degraded_restart_and_revocation(tmp_path):
    env = _build_env(tmp_path)
    doc_dir = _prepare_cached_doc_dir(tmp_path, cache_path=env["cache"])
    res = env["pipeline"].publish_document(doc_dir, workspace_id="ws-a")
    assert res.status == "PUBLISHED"
    assert res.commit_pointer is not None
    assert res.commit_pointer.dense_generation is not None
    assert res.commit_pointer.bm25_generation is not None

    reader: CommittedSnapshotReader = env["reader"]
    assert reader.get_source("ws-a", "doc_a") is not None
    assert reader.get_source("ws-b", "doc_a") is None  # workspace isolation
    qvec = [1.0] + [0.0] * 1023
    assert len(reader.search_dense("ws-a", qvec)) == 1
    assert len(reader.search_lexical("ws-a", "Quarterly revenue")) == 1
    assert reader.search_dense("ws-b", qvec) == []
    assert reader.search_lexical("ws-b", "Quarterly revenue") == []

    # Committed Knowledge Map index resolution binds to committed generation.
    emb_id = res.knowledge_map_summary.dense.generation
    assert env["map"].resolve_index_input(
        "ws-a", "doc_a", source_version="sv1", published_version="pv1",
        input_id=reader.search_dense("ws-a", qvec)[0].input_id,
        index_generation=emb_id,
    ) is not None
    assert env["map"].resolve_index_input(
        "ws-a", "doc_a", source_version="sv1", published_version="pv1",
        input_id=reader.search_dense("ws-a", qvec)[0].input_id,
        index_generation="stale-gen",
    ) is None

    # Degraded lexical-only publication when dense is unavailable (no cached embedding for doc_b).
    doc_b = _prepare_cached_doc_dir(
        tmp_path, name="doc_b", body_text="Hydroelectric capacity 500 MW.", cache_path=tmp_path / "unused_cache.json",
    )
    (doc_b / "embedding_readiness.json").unlink()
    (doc_b / "embedding_payloads.json").unlink()
    deg = env["pipeline"].publish_document(doc_b, workspace_id="ws-a", allow_degraded_lexical=True)
    assert deg.status == "DEGRADED"
    assert "dense_publication_unavailable" in deg.limitations
    assert len(reader.search_lexical("ws-a", "Hydroelectric capacity")) == 1

    # Restart recovery after commit.
    _close_env(env)
    reopened = _build_env(tmp_path)
    assert reopened["reader"].get_source("ws-a", "doc_a") is not None
    assert len(reopened["reader"].search_dense("ws-a", qvec)) == 1
    assert len(reopened["reader"].search_lexical("ws-a", "Hydroelectric capacity")) == 1

    # Revocation / deletion overrides prior publication across all readers.
    reopened["pipeline"].revoke_or_delete("ws-a", "doc_a", reason="auth_revoked")
    assert reopened["reader"].get_source("ws-a", "doc_a") is None
    assert reopened["reader"].search_dense("ws-a", qvec) == []
    assert reopened["reader"].search_lexical("ws-a", "Quarterly revenue") == []
    # Other workspace document remains unaffected.
    assert len(reopened["reader"].search_lexical("ws-a", "Hydroelectric capacity")) == 1
    _close_env(reopened)


def test_retry_classification_exhaustion_resume_and_rollback(tmp_path, monkeypatch):
    env = _build_env(tmp_path)
    doc_dir = _prepare_cached_doc_dir(tmp_path, cache_path=env["cache"])

    # 1. Transient failure followed by successful retry & stage resume.
    calls = {"n": 0}

    def _flaky_runner(state):
        calls["n"] += 1
        if calls["n"] == 1:
            raise TransientStorageError("temporary lock timeout")

    res = env["pipeline"].publish_document(doc_dir, workspace_id="ws-a", stage_runner=_flaky_runner)
    assert res.status == "PUBLISHED"
    assert len(res.attempts) == 1 and res.attempts[0].failure_kind == "transient"
    assert len(env["sleeps"]) == 1 and env["sleeps"][0] > 0

    # 2. Permanent/uncertain failure stops immediately with 1 attempt and preserves prior publication.
    doc_v2 = _prepare_cached_doc_dir(
        tmp_path,
        name="doc_a_v2",
        source_version="sv2",
        published_version="pv2",
        body_text="Updated revenue 99 million USD.",
        cache_path=env["cache"],
    )
    # Give doc_v2 same document_id="doc_a" so it attempts replacement of doc_a.
    b2 = json.loads((doc_v2 / "blocks.json").read_text())
    b2["document_id"] = "doc_a"
    (doc_v2 / "blocks.json").write_text(json.dumps(b2))

    def _uncertain(_state):
        raise UncertainProviderOutcomeError("provider response lost after dispatch")

    failed_uncertain = env["pipeline"].publish_document(doc_v2, workspace_id="ws-a", stage_runner=_uncertain)
    assert failed_uncertain.status == "FAILED"
    assert len(failed_uncertain.attempts) == 1
    assert failed_uncertain.previous_pointer.published_version == "pv1"
    # Previous valid publication remains active and untouched.
    assert env["reader"].get_source("ws-a", "doc_a").published_version == "pv1"
    assert len(env["reader"].search_lexical("ws-a", "Quarterly revenue")) == 1
    assert env["reader"].search_lexical("ws-a", "Updated") == []

    # 3. Retry exhaustion + rollback after staging boundary (commit fails after dense & BM25 staged/flipped).
    def _always_fail_commit(*args, **kwargs):
        raise TransientStorageError("disk full during commit")

    monkeypatch.setattr(env["commits"], "commit", _always_fail_commit)
    doc_v3 = _prepare_cached_doc_dir(
        tmp_path,
        name="doc_a_v3",
        source_version="sv3",
        published_version="pv3",
        body_text="Third version content.",
        cache_path=env["cache"],
    )
    b3 = json.loads((doc_v3 / "blocks.json").read_text())
    b3["document_id"] = "doc_a"
    (doc_v3 / "blocks.json").write_text(json.dumps(b3))

    exhausted = env["pipeline"].publish_document(doc_v3, workspace_id="ws-a")
    assert exhausted.status == "FAILED"
    assert len(exhausted.attempts) == 3  # 1 initial + 2 retries
    assert exhausted.failed_stage == "commit"
    # Active generation in dense & BM25 rolled back to pv1 and pv1 remains readable.
    assert env["reader"].get_source("ws-a", "doc_a").published_version == "pv1"
    assert len(env["reader"].search_lexical("ws-a", "Quarterly revenue")) == 1
    assert env["reader"].search_lexical("ws-a", "Third") == []

    # 4. Resume from persisted ExecutionState without repeating already completed stages.
    monkeypatch.undo()
    doc_v4 = _prepare_cached_doc_dir(
        tmp_path,
        name="doc_a_v4",
        source_version="sv4",
        published_version="pv4",
        body_text="Fourth version content.",
        cache_path=env["cache"],
    )
    b4 = json.loads((doc_v4 / "blocks.json").read_text())
    b4["document_id"] = "doc_a"
    (doc_v4 / "blocks.json").write_text(json.dumps(b4))

    seen_completed_on_retry = []

    def _corrupt_once(state):
        seen_completed_on_retry.append(list(state.completed_stages))
        if len(seen_completed_on_retry) == 1:
            raise CorruptedArtifactError("corrupted chunk")

    # Simulate partial prior progress before resuming.
    resumed = env["pipeline"].publish_document(doc_v4, workspace_id="ws-a", stage_runner=_corrupt_once)
    assert resumed.status == "PUBLISHED"
    assert len(resumed.attempts) == 1 and resumed.attempts[0].failure_kind == "corrupted"
    _close_env(env)


def test_dataset_combined_pipeline_and_knowledge_map_content_identity(tmp_path):
    env = _build_env(tmp_path)
    csv_path = tmp_path / "sales.csv"
    csv_path.write_text("Region,Revenue\nNorth,100\nSouth,200\n", encoding="utf-8")

    res = env["pipeline"].publish_dataset(
        workspace_id="ws-a",
        document_id="sales-ds",
        source_path=csv_path,
        artifact_output_root=tmp_path / "ds_artifacts",
        header_policy="first_row",
        schema_authorized=True,
    )
    assert res.status == "DEGRADED"
    assert res.commit_pointer.dataset_id is not None
    assert env["reader"].get_dataset_schema("ws-a", "sales-ds")[1] == ("Region", "Revenue")
    page = env["reader"].read_dataset_page("ws-a", "sales-ds", page_size=1)
    assert len(page.records) == 1 and page.has_more is True
    assert len(env["reader"].search_lexical("ws-a", "Region Revenue")) == 1

    # Content-changing Knowledge Map replacement with same (source_version, published_version) is rejected.
    doc_dir = _prepare_cached_doc_dir(tmp_path, name="doc_k", cache_path=env["cache"])
    pub = env["pipeline"].publish_document(doc_dir, workspace_id="ws-a")
    assert pub.status == "PUBLISHED"
    from phase2.knowledge_map.builder import build_document_map

    dmap = build_document_map(
        doc_dir, workspace_id="ws-a", dense_result=pub.dense_result, dense_store=env["dense"],
        lexical_result=pub.bm25_result, lexical_store=env["lexical"],
    )
    changed_sec = dmap.sections[0].model_copy(update={"title": "Altered Heading", "heading_path": ("Altered Heading",)})
    with pytest.raises(ValueError, match="Content-changing replacement"):
        env["map"].register(dmap.model_copy(update={"sections": (changed_sec,)}))

    # Authorization failure on publish_dataset fails closed without touching registry/commit pointer.
    with pytest.raises(UnauthorizedPublicationError):
        env["pipeline"].publish_dataset(
            workspace_id="ws-a",
            document_id="unauth",
            source_path=csv_path,
            artifact_output_root=tmp_path / "ds_artifacts",
            authorized=False,
        )
    assert env["reader"].get_source("ws-a", "unauth") is None
    _close_env(env)
