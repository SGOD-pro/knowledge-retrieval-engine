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
        dataset_registry=registry,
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
        tmp_path / "v2",
        name="doc_a",
        source_version="sv2",
        published_version="pv2",
        body_text="Updated revenue 99 million USD.",
        cache_path=env["cache"],
    )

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
        tmp_path / "v3",
        name="doc_a",
        source_version="sv3",
        published_version="pv3",
        body_text="Third version content.",
        cache_path=env["cache"],
    )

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
        tmp_path / "v4",
        name="doc_a",
        source_version="sv4",
        published_version="pv4",
        body_text="Fourth version content.",
        cache_path=env["cache"],
    )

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


def test_concurrent_reader_during_staging_pre_scoring_filter_and_cleanup_isolation(tmp_path, monkeypatch):
    env = _build_env(tmp_path)
    doc_v1 = _prepare_cached_doc_dir(
        tmp_path / "v1",
        name="doc_a",
        source_version="sv1",
        published_version="pv1",
        body_text="Committed baseline alpha report.",
        cache_path=env["cache"],
    )
    pub1 = env["pipeline"].publish_document(doc_v1, workspace_id="ws-a")
    assert pub1.status == "PUBLISHED"

    # During v2 staging (before commit), CommittedSnapshotReader must still see only v1 even with top_k=1.
    doc_v2 = _prepare_cached_doc_dir(
        tmp_path / "v2",
        name="doc_a",
        source_version="sv2",
        published_version="pv2",
        body_text="Committed baseline alpha report staged alpha alpha alpha.",
        cache_path=env["cache"],
    )
    observed_during_staging = {}
    real_map_stage = env["map"].stage

    def _stage_and_observe(doc_map, **kwargs):
        staged = real_map_stage(doc_map, **kwargs)
        observed_during_staging["source"] = env["reader"].get_source("ws-a", "doc_a").published_version
        observed_during_staging["dense"] = [
            h.published_version for h in env["reader"].search_dense("ws-a", [1.0] + [0.0] * 1023, top_k=1)
        ]
        observed_during_staging["lexical"] = [
            h.published_version for h in env["reader"].search_lexical("ws-a", "alpha", top_k=1)
        ]
        return staged

    # Inject a post-commit cleanup failure and ensure v2 stays committed without rollback.
    def _fail_cleanup(*args, **kwargs):
        raise RuntimeError("cleanup permission denied")

    monkeypatch.setattr(env["map"], "stage", _stage_and_observe)
    monkeypatch.setattr(env["lexical"], "delete_stale_generations", _fail_cleanup)
    pub2 = env["pipeline"].publish_document(doc_v2, workspace_id="ws-a")
    assert observed_during_staging == {"source": "pv1", "dense": ["pv1"], "lexical": ["pv1"]}
    assert pub2.status == "PUBLISHED"
    assert "post_commit_cleanup_failed" in pub2.limitations
    assert env["reader"].get_source("ws-a", "doc_a").published_version == "pv2"
    assert env["reader"].search_lexical("ws-a", "alpha", top_k=1)[0].published_version == "pv2"
    _close_env(env)


def test_deletion_before_first_commit_dataset_replacement_failure_and_restart_retry_limit(tmp_path, monkeypatch):
    env = _build_env(tmp_path)

    # 1. Deletion before first successful publication fences any in-flight commit.
    doc_new = _prepare_cached_doc_dir(tmp_path / "new", name="doc_fenced", cache_path=env["cache"])

    def _delete_mid_flight(state):
        env["pipeline"].revoke_or_delete("ws-a", "doc_fenced", reason="revoked_early")

    fenced = env["pipeline"].publish_document(doc_new, workspace_id="ws-a", stage_runner=_delete_mid_flight)
    assert fenced.status == "FAILED"
    assert len(fenced.attempts) == 1
    assert env["reader"].get_source("ws-a", "doc_fenced") is None
    assert env["reader"].search_dense("ws-a", [1.0] + [0.0] * 1023) == []
    assert env["reader"].search_lexical("ws-a", "Quarterly") == []

    # 2. Failed dataset replacement preserves previous valid dataset registration, map, and BM25.
    csv1 = tmp_path / "d1.csv"
    csv1.write_text("Region,Revenue\nNorth,100\n", encoding="utf-8")
    ds1 = env["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="sales-ds", source_path=csv1,
        artifact_output_root=tmp_path / "ds_art", header_policy="first_row",
    )
    assert ds1.status == "DEGRADED"

    def _fail_commit(*args, **kwargs):
        raise TransientStorageError("commit failure")

    monkeypatch.setattr(env["commits"], "commit", _fail_commit)
    csv2 = tmp_path / "d2.csv"
    csv2.write_text("Region,Revenue\nSouth,200\n", encoding="utf-8")
    ds2 = env["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="sales-ds", source_path=csv2,
        artifact_output_root=tmp_path / "ds_art", header_policy="first_row",
    )
    assert ds2.status == "FAILED"
    assert len(ds2.attempts) == 3
    page = env["reader"].read_dataset_page("ws-a", "sales-ds")
    assert page.records[0].cells[0].value == "North"
    monkeypatch.undo()

    # 3. Retry limits hold across process restarts (reopening PublicationCommitStore).
    doc_r = _prepare_cached_doc_dir(tmp_path / "r", name="doc_retry", cache_path=env["cache"])

    def _fail_twice_then_pass(state):
        raise TransientStorageError("persistent storage outage")

    first_fail = env["pipeline"].publish_document(doc_r, workspace_id="ws-a", stage_runner=_fail_twice_then_pass)
    assert first_fail.status == "FAILED"
    assert len(first_fail.attempts) == 3
    _close_env(env)

    reopened = _build_env(tmp_path)
    calls_after_restart = {"n": 0}

    def _should_not_run(state):
        calls_after_restart["n"] += 1

    second_run = reopened["pipeline"].publish_document(doc_r, workspace_id="ws-a", stage_runner=_should_not_run)
    assert second_run.status == "FAILED"
    assert calls_after_restart["n"] == 0
    assert len(second_run.attempts) == 3
    _close_env(reopened)


def test_post_commit_interruption_zero_visibility_gap_and_pinned_cleanup_fencing(tmp_path, monkeypatch):
    env = _build_env(tmp_path)

    # 1. Document replacement: crash/error right after CommitPointer.commit before map.publish or activation.
    d1 = _prepare_cached_doc_dir(
        tmp_path / "doc_v1", name="doc_gap", source_version="sv1", published_version="pv1",
        body_text="Version one baseline.", cache_path=env["cache"],
    )
    pub1 = env["pipeline"].publish_document(d1, workspace_id="ws-a")
    assert pub1.status == "PUBLISHED"
    pin_id = "reader-pin-1"
    env["commits"].pin_generation(pin_id, "ws-a", "doc_gap", pub1.commit_pointer.bm25_generation)
    env["commits"].pin_generation("reader-pin-dense", "ws-a", "doc_gap", pub1.commit_pointer.dense_generation)

    d2 = _prepare_cached_doc_dir(
        tmp_path / "doc_v2", name="doc_gap", source_version="sv2", published_version="pv2",
        body_text="Version two committed.", cache_path=env["cache"],
    )

    def _fail_map_publish(*args, **kwargs):
        raise RuntimeError("simulated crash before map.publish")

    monkeypatch.setattr(env["map"], "publish", _fail_map_publish)
    pub2 = env["pipeline"].publish_document(d2, workspace_id="ws-a")
    assert pub2.status == "PUBLISHED"
    assert "post_commit_maintenance_incomplete" in pub2.limitations
    # Immediately readable through CommittedSnapshotReader without map.publish or index activation!
    assert env["reader"].get_source("ws-a", "doc_gap").published_version == "pv2"
    assert env["reader"].search_dense("ws-a", [1.0] + [0.0] * 1023)[0].published_version == "pv2"
    assert env["reader"].search_lexical("ws-a", "committed")[0].published_version == "pv2"
    # Pinned v1 generations were NOT deleted by post-commit cleanup.
    assert len(env["lexical"].list_generation_records("ws-a", "doc_gap", pub1.commit_pointer.bm25_generation)) == 1
    assert len(env["dense"].list_document_points(
        DenseIndexConfig(), "ws-a", "doc_gap", index_generation=pub1.commit_pointer.dense_generation,
    )) == 1
    monkeypatch.undo()

    # 2. Dataset replacement: error right after CommitPointer.commit before registry.register / map.publish.
    csv1 = tmp_path / "ds1.csv"
    csv1.write_text("City,Pop\nDelhi,10\n", encoding="utf-8")
    ds1 = env["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="cities", source_path=csv1,
        artifact_output_root=tmp_path / "ds_art", header_policy="first_row",
    )
    assert ds1.status == "DEGRADED"

    csv2 = tmp_path / "ds2.csv"
    csv2.write_text("City,PopNew\nMumbai,20\n", encoding="utf-8")

    def _fail_reg_promote(*args, **kwargs):
        raise RuntimeError("simulated crash before registry.register")

    monkeypatch.setattr(env["registry"], "register", _fail_reg_promote)
    ds2 = env["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="cities", source_path=csv2,
        artifact_output_root=tmp_path / "ds_art", header_policy="first_row",
    )
    assert ds2.status == "DEGRADED"
    assert "post_commit_maintenance_incomplete" in ds2.limitations
    assert env["reader"].get_source("ws-a", "cities").published_version == ds2.commit_pointer.published_version
    assert env["reader"].get_dataset_schema("ws-a", "cities")[1] == ("City", "PopNew")
    page2 = env["reader"].read_dataset_page("ws-a", "cities")
    assert page2.records[0].cells[0].value == "Mumbai"
    assert env["reader"].search_lexical("ws-a", "PopNew")[0].document == "cities"
    _close_env(env)


def test_dataset_restart_recovery_idempotent_replay_and_bm25_generation_cache(tmp_path, monkeypatch):
    import phase2.indexing.lexical_store as lex_mod

    env = _build_env(tmp_path)
    csv_path = tmp_path / "metrics.csv"
    csv_path.write_text("Metric,Score\nLatency,5\n", encoding="utf-8")

    # Fail once on dataset publication, reopen stores, then succeed on resume (within budget).
    attempts_seen = {"n": 0}

    def _fail_once(state):
        attempts_seen["n"] += 1
        if attempts_seen["n"] == 1:
            raise TransientStorageError("transient dataset staging error")

    # Use max_retries=0 on first instance? No, fail twice on first instance, reopen, then 3rd succeeds!
    def _fail_twice(state):
        attempts_seen["n"] += 1
        if attempts_seen["n"] <= 2:
            raise TransientStorageError("transient dataset staging error")

    # 1. Dataset retry exhaustion holds across restarts.
    env["pipeline"]._max_retries = 1
    r1 = env["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="metrics-ds", source_path=csv_path,
        artifact_output_root=tmp_path / "art", header_policy="first_row", stage_runner=_fail_twice,
    )
    assert r1.status == "FAILED" and len(r1.attempts) == 2
    _close_env(env)

    env2 = _build_env(tmp_path)
    env2["pipeline"]._max_retries = 1
    r2 = env2["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="metrics-ds", source_path=csv_path,
        artifact_output_root=tmp_path / "art", header_policy="first_row",
    )
    assert r2.status == "FAILED" and len(r2.attempts) == 2

    # 2. Idempotent replay on committed dataset & BM25 generation-set cache.
    csv_b = tmp_path / "metrics_b.csv"
    csv_b.write_text("Metric,Score\nThroughput,100\n", encoding="utf-8")
    pub = env2["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="metrics-b", source_path=csv_b,
        artifact_output_root=tmp_path / "art", header_policy="first_row",
    )
    assert pub.status == "DEGRADED"
    replay = env2["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="metrics-b", source_path=csv_b,
        artifact_output_root=tmp_path / "art", header_policy="first_row",
    )
    assert replay.commit_pointer.publication_id == pub.commit_pointer.publication_id

    bm25_builds = {"count": 0}
    orig_bm25 = lex_mod.BM25Plus

    def _counting_bm25(*args, **kwargs):
        bm25_builds["count"] += 1
        return orig_bm25(*args, **kwargs)

    monkeypatch.setattr(lex_mod, "BM25Plus", _counting_bm25)
    assert len(env2["reader"].search_lexical("ws-a", "Metric")) == 1
    assert len(env2["reader"].search_lexical("ws-a", "Metric Score")) == 1
    assert env2["reader"].search_lexical("ws-a", "Throughput") == []
    assert bm25_builds["count"] == 1
    _close_env(env2)


def test_immutable_snapshots_reject_conflicting_upsert_and_keep_committed_intact(tmp_path):
    env = _build_env(tmp_path)
    d1 = _prepare_cached_doc_dir(
        tmp_path / "v1", name="doc_imm", source_version="sv1", published_version="pv1",
        body_text="Immutable snapshot v1.", cache_path=env["cache"],
    )
    pub1 = env["pipeline"].publish_document(d1, workspace_id="ws-a")
    assert pub1.status == "PUBLISHED"

    # Staging a DIFFERENT DocumentMap under the same (sv1, pv1) never modifies pub1's committed snapshot.
    from phase2.knowledge_map.builder import build_document_map

    dmap = build_document_map(
        d1, workspace_id="ws-a", dense_result=pub1.dense_result, dense_store=env["dense"],
        lexical_result=pub1.bm25_result, lexical_store=env["lexical"],
    )
    altered_sec = dmap.sections[0].model_copy(update={"title": "Tampered", "heading_path": ("Tampered",)})
    env["map"].stage(dmap.model_copy(update={"sections": (altered_sec,)}))

    # Original committed snapshot referenced by CommitPointer remains 100% untouched.
    snap = env["map"].get_snapshot_document(
        "ws-a", "doc_imm", "sv1", "pv1", digest=pub1.commit_pointer.knowledge_map_digest,
    )
    assert snap is not None and snap.sections[0].title == "Financial Summary"

    # Attempt to overwrite an existing dataset_generations entry with different content fails.
    csv1 = tmp_path / "imm.csv"
    csv1.write_text("A,B\n1,2\n", encoding="utf-8")
    ds1 = env["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="ds_imm", source_path=csv1,
        artifact_output_root=tmp_path / "art", header_policy="first_row",
    )
    assert ds1.status == "DEGRADED"
    with pytest.raises(ValueError, match="Immutable"):
        env["registry"].stage_generation(
            ds1.dataset_registration.artifact_dir,
            workspace_id="ws-a",
            document_id="ds_imm",
            source_version=ds1.commit_pointer.source_version,
            published_generation="different-gen",
        )
    _close_env(env)


def test_commit_aware_knowledge_map_discovery_without_post_commit_promotion(tmp_path, monkeypatch):
    env = _build_env(tmp_path)
    d1 = _prepare_cached_doc_dir(
        tmp_path / "d1", name="doc_disc", source_version="sv1", published_version="pv1",
        body_text="Discoverable narrative body.", cache_path=env["cache"],
    )
    csv1 = tmp_path / "disc.csv"
    csv1.write_text("Revenue,Quarter\n100,Q1\n", encoding="utf-8")

    # Block post-commit map.publish and registry.register completely.
    monkeypatch.setattr(env["map"], "publish", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("no map.publish")))
    monkeypatch.setattr(env["registry"], "register", lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("no register")))

    pub_doc = env["pipeline"].publish_document(d1, workspace_id="ws-a")
    pub_ds = env["pipeline"].publish_dataset(
        workspace_id="ws-a", document_id="ds_disc", source_path=csv1,
        artifact_output_root=tmp_path / "art", header_policy="first_row",
    )
    assert pub_doc.status == "PUBLISHED" and pub_ds.status == "DEGRADED"

    reader = env["reader"]
    assert len(reader.find_sections("ws-a", "Financial").items) == 1
    assert len(reader.find_columns("ws-a", "Revenue").items) == 1
    assert len(reader.list_sheets("ws-a", "ds_disc").items) == 1
    assert len(reader.list_evidence("ws-a", "doc_disc").items) == 1
    assert reader.resolve_sheet("ws-a", "ds_disc", 1) is not None
    assert reader.capabilities("ws-a", "ds_disc").dataset.capabilities.schema_discovery is True
    _close_env(env)


def test_automatic_reader_pin_and_post_commit_restart_reconciliation(tmp_path, monkeypatch):
    env = _build_env(tmp_path)
    d1 = _prepare_cached_doc_dir(
        tmp_path / "p1", name="doc_rec", source_version="sv1", published_version="pv1",
        body_text="Initial commit text.", cache_path=env["cache"],
    )

    # Simulate process crash (BaseException) right after CommitPointer.commit before ExecutionState settles.
    real_save_state = env["commits"].save_execution_state
    committed_once = {"done": False}

    def _commit_then_crash_state(state):
        if state.status == "COMMITTED" and not committed_once["done"]:
            committed_once["done"] = True
            raise SystemExit("crash before execution state settlement")
        return real_save_state(state)

    monkeypatch.setattr(env["commits"], "save_execution_state", _commit_then_crash_state)
    with pytest.raises(SystemExit, match="crash before execution state settlement"):
        env["pipeline"].publish_document(d1, workspace_id="ws-a")
    monkeypatch.undo()

    # Restart: ExecutionState is still IN_PROGRESS, but CommitPointer is already committed.
    _close_env(env)
    reopened = _build_env(tmp_path)
    stage_calls = {"n": 0}

    def _should_not_redo(state):
        stage_calls["n"] += 1

    reconciled = reopened["pipeline"].publish_document(d1, workspace_id="ws-a", stage_runner=_should_not_redo)
    assert reconciled.status == "PUBLISHED"
    assert stage_calls["n"] == 0

    # Automatic reader pin acquisition & release during CommittedSnapshotReader reads.
    pins_observed = []
    real_pin = reopened["commits"].pinned_pointer

    from contextlib import contextmanager

    @contextmanager
    def _spy_pin(workspace_id, document_id):
        with real_pin(workspace_id, document_id) as ptr:
            pins_observed.append(reopened["commits"].protected_generations(workspace_id, document_id))
            yield ptr

    monkeypatch.setattr(reopened["commits"], "pinned_pointer", _spy_pin)
    assert reopened["reader"].get_source("ws-a", "doc_rec") is not None
    assert len(pins_observed) == 1
    assert reconciled.commit_pointer.bm25_generation in pins_observed[0]
    _close_env(reopened)
