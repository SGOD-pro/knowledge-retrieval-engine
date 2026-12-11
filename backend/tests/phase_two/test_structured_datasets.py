"""Phase 2 Structured Data Foundation tests: registry, provider, discovery, and corpus qualification."""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path

import pytest

from phase1.datasets import extract_dataset
from phase2.datasets import (
    DatasetRegistry,
    JsonlDatasetProvider,
    build_dataset_embedding_inputs,
    index_registered_dataset_lexical,
)
from phase2.embedding.admission import evaluate_evidence_admission
from phase2.embedding.cache import EmbeddingCache, embedding_cache_key
from phase2.indexing.lexical_service import search_lexical_index
from phase2.indexing.lexical_store import BM25LexicalIndexStore


def test_registry_lifecycle_integrity_restart_and_workspace_isolation(tmp_path):
    csv_v1 = tmp_path / "metrics.csv"
    csv_v1.write_text("Name,Amount\nAlice,10.50\nBob,20.25\n", encoding="utf-8")
    art_v1 = extract_dataset(
        csv_v1, tmp_path / "artifacts", workspace_id="ws-a", document_id="doc-1",
        source_version="v1", header_policy="first_row",
    )

    db_path = tmp_path / "registry" / "datasets.db"
    registry = DatasetRegistry(db_path)
    reg1 = registry.register(art_v1.directory, workspace_id="ws-a", document_id="doc-1", source_version="v1")
    assert reg1.readiness == "READY"
    assert reg1.capabilities.exact_calculations is True
    assert reg1.dense_ready is False
    assert reg1.lexical_ready is False

    # Idempotent re-registration preserves published_generation.
    reg1_again = registry.register(art_v1.directory, workspace_id="ws-a", document_id="doc-1", source_version="v1")
    assert reg1_again.published_generation == reg1.published_generation

    # Workspace isolation fails closed.
    assert registry.get_dataset("ws-b", reg1.dataset_id) is None
    assert registry.list_datasets("ws-b") == ()
    assert registry.delete_dataset("ws-b", reg1.dataset_id) is False

    # Interrupted/corrupted replacement leaves v1 completely intact.
    bad_dir = tmp_path / "bad_v2"
    bad_dir.mkdir()
    for p in art_v1.directory.iterdir():
        (bad_dir / p.name).write_bytes(p.read_bytes())
    with (bad_dir / "sheet-1.jsonl").open("ab") as stream:
        stream.write(b"{corrupt\n")
    with pytest.raises(ValueError, match="integrity"):
        registry.register(bad_dir, workspace_id="ws-a", document_id="doc-1", source_version="v1")
    assert registry.get_dataset("ws-a", reg1.dataset_id).published_generation == reg1.published_generation

    # Valid version replacement switches active_artifact_id and published_generation atomically.
    csv_v2 = tmp_path / "metrics_v2.csv"
    csv_v2.write_text("Name,Amount\nAlice,10.50\nBob,20.25\nCara,30.00\n", encoding="utf-8")
    art_v2 = extract_dataset(
        csv_v2, tmp_path / "artifacts", workspace_id="ws-a", document_id="doc-1",
        source_version="v2", header_policy="first_row",
    )
    reg2 = registry.register(art_v2.directory, workspace_id="ws-a", document_id="doc-1", source_version="v2")
    assert reg2.artifact_id != reg1.artifact_id
    assert reg2.published_generation != reg1.published_generation
    assert reg2.manifest.sheets[0].row_count == 3

    # Stale readiness update rejected.
    with pytest.raises(ValueError, match="Stale artifact_id"):
        registry.set_discovery_readiness("ws-a", reg2.dataset_id, artifact_id=reg1.artifact_id, lexical_ready=True)

    # Restart recovery preserves active registration.
    registry.close()
    reopened = DatasetRegistry(db_path)
    loaded_reg = reopened.get_dataset("ws-a", reg2.dataset_id)
    assert loaded_reg is not None
    assert loaded_reg.artifact_id == reg2.artifact_id
    assert loaded_reg.published_generation == reg2.published_generation

    assert reopened.delete_dataset("ws-a", reg2.dataset_id) is True
    assert reopened.get_dataset("ws-a", reg2.dataset_id) is None
    reopened.close()


def test_registry_concurrent_replacement_stays_consistent(tmp_path):
    db_path = tmp_path / "concurrent.db"
    registry = DatasetRegistry(db_path)
    artifacts = []
    for idx in range(4):
        src = tmp_path / f"v{idx}.csv"
        src.write_text(f"Name,Val\nrow-{idx},{idx}\n", encoding="utf-8")
        artifacts.append(extract_dataset(
            src, tmp_path / "artifacts", workspace_id="ws", document_id="doc",
            source_version=f"v{idx}", header_policy="first_row",
        ))

    def _worker(art):
        return registry.register(
            art.directory, workspace_id="ws", document_id="doc", source_version=art.manifest.source_version,
        )

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(_worker, artifacts))

    active = registry.get_dataset("ws", results[0].dataset_id)
    assert active is not None
    assert active.artifact_id in {a.manifest.artifact_id for a in artifacts}
    registry.close()


def test_provider_projection_pagination_decimals_units_formulas_and_staleness(tmp_path):
    from openpyxl import Workbook

    wb_path = tmp_path / "rich.xlsx"
    wb = Workbook()
    ws1 = wb.active
    ws1.title = "Readings"
    ws1.append(["Name", "Dup", "Dup", "Derived", "Pct"])
    ws1.append(["Alice", "1234567890.12345678901234567890", 9007199254740993, "=C2*2", 0.125])
    ws1.cell(2, 5).number_format = "0.0%"
    ws1.append(["Bob", "", None, "=C3*2", 0.25])
    ws1.cell(3, 5).number_format = "0%"
    ws1.append(["Cara", "3.5", 1, "=C4*2", None])
    ws2 = wb.create_sheet("Headerless")
    ws2.append(["Jane Patient", "pending"])
    ws2.append(["John Patient", 17])
    wb.save(wb_path)

    artifact = extract_dataset(
        wb_path, tmp_path / "artifacts", workspace_id="ws", document_id="wb",
        source_version="v1", header_policy="auto",
        sheet_header_policies={"Readings": "first_row", "Headerless": "auto"},
    )
    registry = DatasetRegistry(tmp_path / "reg.db")
    reg = registry.register(artifact.directory, workspace_id="ws", document_id="wb", source_version="v1")
    # Ambiguous Headerless sheet + missing XLSX formula caches keep PARTIAL and exact_calculations=False.
    assert reg.readiness == "PARTIAL"
    assert reg.capabilities.exact_calculations is False

    provider = JsonlDatasetProvider(registry)
    sheet1, names1 = provider.get_schema("ws", reg.dataset_id, "Readings")
    assert names1 == ("Name", "Dup", "Dup", "Derived", "Pct")
    sheet2, names2 = provider.get_schema("ws", reg.dataset_id, 2)
    assert names2 == ("Column 1", "Column 2")

    # Duplicate header name raises ambiguity error; column_id or 1-based position succeeds.
    with pytest.raises(ValueError, match="Ambiguous duplicate column name"):
        list(provider.stream_records("ws", reg.dataset_id, "Readings", columns=["Dup"]))

    projected = list(provider.stream_records(
        "ws", reg.dataset_id, "Readings", columns=["Name", 2, sheet1.columns[3].column_id, "Pct"],
    ))
    assert len(projected) == 3
    assert projected[0].cells[0].value == "Alice"
    assert projected[0].cells[1].value == "1234567890.12345678901234567890"
    assert projected[0].cells[2].formula == "=C2*2"
    assert projected[0].cells[2].cache_status == "missing"
    assert projected[0].cells[3].unit == "%"
    assert projected[1].cells[1].value == ""  # empty string preserved vs None

    # Physical vs logical rows on Headerless sheet (auto keeps row 1 as record).
    p1 = provider.read_page("ws", reg.dataset_id, "Headerless", page_size=1)
    assert len(p1.records) == 1 and p1.has_more is True and p1.next_cursor is not None
    assert p1.records[0].cells[0].value == "Jane Patient"
    p2 = provider.read_page("ws", reg.dataset_id, "Headerless", page_size=1, cursor=p1.next_cursor)
    assert len(p2.records) == 1 and p2.has_more is False and p2.next_cursor is None
    assert p2.records[0].cells[0].value == "John Patient"
    assert p2.total_sheet_rows == 2 and p2.total_sheet_records == 2

    # Tampered cursor & stale artifact reference fail closed.
    with pytest.raises(ValueError, match="cursor"):
        provider.read_page("ws", reg.dataset_id, "Headerless", cursor=p1.next_cursor[:-2] + "AA")
    with pytest.raises(ValueError, match="Stale artifact_id"):
        provider.read_page("ws", reg.dataset_id, "Headerless", expected_artifact_id="wrong")
    with pytest.raises(KeyError):
        provider.read_page("other-ws", reg.dataset_id, "Headerless")
    registry.close()


def test_discovery_adapts_schema_respects_privacy_and_reuses_cache(tmp_path):
    csv_path = tmp_path / "patients.csv"
    csv_path.write_text("PatientName,Balance\nAlice Secret,9999\nBob Secret,1234\n", encoding="utf-8")

    # Confirmed schema authorized, samples withheld.
    art_auth = extract_dataset(
        csv_path, tmp_path / "artifacts", workspace_id="ws-a", document_id="patients",
        source_version="v1", header_policy="first_row", schema_authorized=True, include_samples=False,
    )
    # Schema withheld even though header_policy=first_row.
    art_withheld = extract_dataset(
        csv_path, tmp_path / "artifacts", workspace_id="ws-b", document_id="patients",
        source_version="v1", header_policy="first_row", schema_authorized=False, include_samples=False,
    )

    registry = DatasetRegistry(tmp_path / "reg.db")
    reg_a = registry.register(art_auth.directory, workspace_id="ws-a", document_id="patients", source_version="v1")
    reg_b = registry.register(art_withheld.directory, workspace_id="ws-b", document_id="patients", source_version="v1")

    emb_a = build_dataset_embedding_inputs(reg_a)
    emb_b = build_dataset_embedding_inputs(reg_b)
    assert emb_a["inputs"][0]["type"] == "dataset_schema"
    assert "PatientName" in emb_a["inputs"][0]["text"]
    assert "Alice Secret" not in emb_a["inputs"][0]["text"]
    assert "PatientName" not in emb_b["inputs"][0]["text"]
    assert "Alice Secret" not in emb_b["inputs"][0]["text"]

    admitted, reason = evaluate_evidence_admission(emb_a["inputs"][0])
    assert admitted is True and reason == "auto_admitted_dataset_schema"

    # Cache hit check with exact payload + model identity.
    from phase2.embedding.cache import EmbeddingCacheEntry

    cache = EmbeddingCache()
    payload_sha = emb_a["inputs"][0]["content_sha256"]
    ckey = embedding_cache_key(
        workspace_id="ws-a",
        model_id="amazon.titan-embed-text-v2:0",
        dimensions=1024,
        normalize=True,
        content_sha256=payload_sha,
        source_version="v1",
    )
    cache.put(EmbeddingCacheEntry(
        cache_key=ckey,
        workspace_id="ws-a",
        model_id="amazon.titan-embed-text-v2:0",
        dimensions=1024,
        normalize=True,
        content_sha256=payload_sha,
        source_version="v1",
        vector=(1.0,) + (0.0,) * 1023,
        input_tokens=20,
    ))
    assert cache.get(ckey) is not None

    # BM25 lexical discovery works offline without leaking row values or crossing workspaces.
    lex_store = BM25LexicalIndexStore(path=tmp_path / "lexical_idx")
    lex_res = index_registered_dataset_lexical(reg_a, store=lex_store, registry=registry)
    assert lex_res.status == "INDEXED" and lex_res.indexed_count == 1
    assert registry.get_dataset("ws-a", reg_a.dataset_id).lexical_ready is True
    assert registry.get_dataset("ws-a", reg_a.dataset_id).dense_ready is False

    hits = search_lexical_index("PatientName Balance", workspace_id="ws-a", store=lex_store)
    assert len(hits) == 1 and hits[0].document == "patients"
    assert search_lexical_index("Alice Secret", workspace_id="ws-a", store=lex_store) == []
    assert search_lexical_index("PatientName", workspace_id="ws-b", store=lex_store) == []
    registry.close()


def test_corpus_seven_datasets_and_large_streaming_qualification(tmp_path):
    corpus_dir = Path(__file__).resolve().parents[3] / "data" / "non_pdf_formats"
    if not corpus_dir.is_dir():
        pytest.skip("data/non_pdf_formats corpus directory not present")

    registry = DatasetRegistry(tmp_path / "corpus.db")
    provider = JsonlDatasetProvider(registry)
    lex_store = BM25LexicalIndexStore(path=tmp_path / "corpus_lex")

    from phase1.datasets import TABULAR_EXTENSIONS

    files = sorted(p for p in corpus_dir.iterdir() if p.is_file() and p.suffix.lower() in TABULAR_EXTENSIONS)
    assert len(files) == 7
    total_streamed = 0
    for src in files:
        art = extract_dataset(
            src, tmp_path / "artifacts", workspace_id="qual", document_id=src.stem,
        )
        t0 = time.perf_counter()
        reg = registry.register(
            art.directory, workspace_id="qual", document_id=src.stem, source_version=art.manifest.source_version,
        )
        reg_ms = (time.perf_counter() - t0) * 1000.0
        assert reg_ms >= 0.0
        for sheet in reg.manifest.sheets:
            if sheet.coverage == "unavailable":
                continue
            rows = list(provider.stream_records("qual", reg.dataset_id, sheet.sheet_id, include_headers=True))
            assert len(rows) == sheet.record_count
            total_streamed += len(rows)
        lex = index_registered_dataset_lexical(reg, store=lex_store, registry=registry)
        assert lex.indexed_count >= 1

    assert total_streamed == 87_804
    registry.close()


def test_ambiguous_sheet_selection_schema_redaction_and_single_pass_verification(tmp_path, monkeypatch):
    from openpyxl import Workbook

    import phase2.datasets.provider as provider_mod

    wb_path = tmp_path / "multi_secret.xlsx"
    wb = Workbook()
    ws1 = wb.active
    ws1.title = "Alpha"
    ws1.append(["SecretColA", "SecretColB"])
    ws1.append(["row1", 10])
    ws2 = wb.create_sheet("Beta")
    ws2.append(["OtherCol"])
    ws2.append(["row2"])
    wb.save(wb_path)

    art = extract_dataset(
        wb_path,
        tmp_path / "artifacts",
        workspace_id="ws",
        document_id="wb",
        source_version="v1",
        header_policy="first_row",
        schema_authorized=False,
    )
    registry = DatasetRegistry(tmp_path / "reg.db")
    reg = registry.register(art.directory, workspace_id="ws", document_id="wb", source_version="v1")
    provider = JsonlDatasetProvider(registry)

    # Ambiguous unnamed sheet selection must fail on multi-sheet workbooks.
    with pytest.raises(ValueError, match="Ambiguous unnamed sheet selection"):
        provider.resolve_sheet("ws", reg.dataset_id)
    with pytest.raises(ValueError, match="Ambiguous unnamed sheet selection"):
        provider.get_schema("ws", reg.dataset_id)
    with pytest.raises(ValueError, match="Ambiguous unnamed sheet selection"):
        provider.read_page("ws", reg.dataset_id)

    # Redacted schema across resolve_sheet, get_schema, and RecordPage.selected_columns.
    _, resolved = provider.resolve_sheet("ws", reg.dataset_id, "Alpha")
    assert [c.name for c in resolved.columns] == ["Column 1", "Column 2"]
    schema, names = provider.get_schema("ws", reg.dataset_id, 1)
    assert names == ("Column 1", "Column 2")
    assert [c.name for c in schema.columns] == ["Column 1", "Column 2"]

    calls = 0
    real_load = provider_mod.load_dataset

    def _counting_load(*args, **kwargs):
        nonlocal calls
        calls += 1
        return real_load(*args, **kwargs)

    monkeypatch.setattr(provider_mod, "load_dataset", _counting_load)
    page = provider.read_page("ws", reg.dataset_id, "Alpha", columns=[1, 2])
    assert calls == 1
    assert [c.name for c in page.selected_columns] == ["Column 1", "Column 2"]
    list(provider.stream_records("ws", reg.dataset_id, "Alpha", columns=[1]))
    assert calls == 2
    registry.close()


def test_stale_deleted_and_failed_lexical_indexing_preserves_active_generation(tmp_path, monkeypatch):
    csv1 = tmp_path / "v1.csv"
    csv1.write_text("MetricName,Val\nAlphaTerm,1\n", encoding="utf-8")
    csv2 = tmp_path / "v2.csv"
    csv2.write_text("MetricName,Val\nBetaTerm,2\n", encoding="utf-8")

    art1 = extract_dataset(
        csv1, tmp_path / "art", workspace_id="ws", document_id="doc",
        source_version="v1", header_policy="first_row",
    )
    art2 = extract_dataset(
        csv2, tmp_path / "art", workspace_id="ws", document_id="doc",
        source_version="v2", header_policy="first_row",
    )
    registry = DatasetRegistry(tmp_path / "reg.db")
    reg1 = registry.register(art1.directory, workspace_id="ws", document_id="doc", source_version="v1")
    lex_store = BM25LexicalIndexStore(path=tmp_path / "lex")
    index_registered_dataset_lexical(reg1, store=lex_store, registry=registry)
    assert len(search_lexical_index("MetricName", workspace_id="ws", store=lex_store)) == 1

    # Replace registration with v2, then try to index stale reg1 -> rejected and v1 stays untouched.
    reg2 = registry.register(art2.directory, workspace_id="ws", document_id="doc", source_version="v2")
    with pytest.raises(ValueError, match="Stale dataset registration"):
        index_registered_dataset_lexical(reg1, store=lex_store, registry=registry)

    # Index v2 properly, then simulate a staging failure -> active v2 generation remains intact.
    index_registered_dataset_lexical(reg2, store=lex_store, registry=registry)
    active_before = lex_store.get_active_generation("ws", "doc")
    assert active_before is not None

    def _fail_stage(*args, **kwargs):
        raise RuntimeError("simulated stage failure")

    monkeypatch.setattr(lex_store, "stage_generation", _fail_stage)
    with pytest.raises(RuntimeError, match="simulated stage failure"):
        index_registered_dataset_lexical(reg2, store=lex_store, registry=registry)
    assert lex_store.get_active_generation("ws", "doc") == active_before

    # Deleted registration cannot activate a lexical generation.
    monkeypatch.undo()
    assert registry.delete_dataset("ws", reg2.dataset_id) is True
    with pytest.raises(KeyError, match="deleted"):
        index_registered_dataset_lexical(reg2, store=lex_store, registry=registry)
    registry.close()


def test_wide_schema_partitioning_token_budgets_and_dense_readiness_guard(tmp_path):
    cols = [f"VeryLongMetricColumnName_{idx:03d}" for idx in range(60)]
    csv_path = tmp_path / "wide.csv"
    csv_path.write_text(",".join(cols) + "\n" + ",".join("1" for _ in cols) + "\n", encoding="utf-8")

    art = extract_dataset(
        csv_path, tmp_path / "art", workspace_id="ws", document_id="wide",
        source_version="v1", header_policy="first_row",
    )
    registry = DatasetRegistry(tmp_path / "reg.db")
    reg = registry.register(art.directory, workspace_id="ws", document_id="wide", source_version="v1")

    emb = build_dataset_embedding_inputs(reg, max_input_tokens=512)
    assert len(emb["inputs"]) > 1
    combined_text = "\n".join(item["text"] for item in emb["inputs"])
    for col_name in cols:
        assert col_name in combined_text
    for item in emb["inputs"]:
        assert item["token_budget"]["estimated_tokens"] <= 512
        admitted, reason = evaluate_evidence_admission(item)
        assert admitted is True and reason == "auto_admitted_dataset_schema"

    with pytest.raises(ValueError, match="dense_index_sha256"):
        registry.set_discovery_readiness("ws", reg.dataset_id, artifact_id=reg.artifact_id, dense_ready=True)
    registry.close()


def test_discovery_foundation_rejects_unverified_publication_and_projects_refs(tmp_path):
    source = tmp_path / "candidate.csv"
    source.write_text("Private label,N\nvalue,1\n", encoding="utf-8")
    artifact = extract_dataset(source, tmp_path / "art", workspace_id="ws", document_id="doc")
    registry = DatasetRegistry(tmp_path / "registry.db")
    reg = registry.register(artifact.directory, workspace_id="ws", document_id="doc",
                            source_version=artifact.manifest.source_version)
    store = BM25LexicalIndexStore()
    with pytest.raises(ValueError, match="dense_index_sha256"):
        registry.set_discovery_readiness("ws", reg.dataset_id, artifact_id=reg.artifact_id,
                                         dense_ready=True, dense_index_sha256="a" * 64)
    with pytest.raises((TypeError, ValueError), match="registry"):
        index_registered_dataset_lexical(reg, store=store)
    assert store.get_active_generation("ws", "doc") is None

    provider = JsonlDatasetProvider(registry)
    reference, sheet = provider.resolve_sheet("ws", reg.dataset_id)
    assert reference.artifact_id == reg.artifact_id
    assert reference.published_generation == reg.published_generation
    assert not hasattr(reference, "manifest")
    assert not hasattr(reference, "artifact_dir")
    assert sheet.columns[0].name == "Column 1"
    with pytest.raises(ValueError, match="page_size"):
        provider.read_page("ws", reg.dataset_id, page_size=1001)

    registry.delete_dataset("ws", reg.dataset_id)
    replacement = registry.register(artifact.directory, workspace_id="ws", document_id="doc",
                                    source_version=reg.source_version)
    assert replacement.published_generation != reg.published_generation
    with pytest.raises(ValueError, match="Stale dataset registration"):
        index_registered_dataset_lexical(reg, store=store, registry=registry)
    assert store.get_active_generation("ws", "doc") is None
    registry.close()


def test_dense_readiness_checks_active_storage_and_exact_schema_publication(tmp_path):
    from dataclasses import asdict, replace

    from phase2.embedding.sanitization import sanitize_admitted_record
    from phase2.indexing.contracts import DenseIndexConfig, DenseIndexRecord, DocumentIndexResult
    from phase2.indexing.store import QdrantDenseIndexStore, deterministic_point_id

    source = tmp_path / "verified.csv"
    source.write_text("Measure,Value\nRain,2\n", encoding="utf-8")
    artifact = extract_dataset(source, tmp_path / "art", workspace_id="ws", document_id="doc")
    registry = DatasetRegistry(tmp_path / "registry.db")
    reg = registry.register(artifact.directory, workspace_id="ws", document_id="doc",
                            source_version=artifact.manifest.source_version)
    cfg = DenseIndexConfig()
    input_, = build_dataset_embedding_inputs(reg)["inputs"]
    content, payload_hash, headings, sanitized = sanitize_admitted_record(input_)
    generation = "generation-a"
    record = DenseIndexRecord(
        point_id=deterministic_point_id("ws", "doc", input_["id"], generation),
        workspace_id="ws", document="doc", input_id=input_["id"], evidence_type="dataset_schema",
        admission_tier="auto_admitted", original_content_sha256=input_["content_sha256"],
        payload_sha256=payload_hash, sanitized=sanitized, source_version=reg.source_version,
        published_version=reg.published_generation, heading_path=tuple(headings), page_refs=(1,),
        text=content, cache_key="test-point", model_id=cfg.model_id, dimensions=cfg.dimensions,
        normalize=cfg.normalize, index_generation=generation,
    )
    fields = {key: asdict(record)[key] for key in ("point_id", "input_id", "payload_sha256", "source_version")}
    index_hash = sha256(json.dumps([fields], sort_keys=True).encode()).hexdigest()
    publication = DocumentIndexResult(
        document="doc", workspace_id="ws", status="INDEXED", indexed_count=1, unique_vectors_count=1,
        deduplicated_count=0, excluded_rejected_count=0, excluded_unresolved_count=0, excluded_failed_count=0,
        deleted_stale_count=0, source_version=reg.source_version, published_version=reg.published_generation,
        index_sha256=index_hash, build_ms=0.0, index_generation=generation,
    )
    store = QdrantDenseIndexStore()
    try:
        def mark_ready(publication_):
            return registry.set_discovery_readiness(
                "ws", reg.dataset_id, artifact_id=reg.artifact_id, dense_ready=True,
                dense_publication=publication_, dense_store=store,
            )

        with pytest.raises(ValueError, match="generation is not active"):
            mark_ready(publication)
        # The local index needs a valid vector shape to exercise publication, not a provider response.
        store.upsert_records(cfg, [record], {record.cache_key: [1.0] + [0.0] * (cfg.dimensions - 1)})
        store.activate_generation("ws", "doc", generation)
        with pytest.raises(ValueError, match="index digest"):
            mark_ready(replace(publication, index_sha256="a" * 64))
        with pytest.raises(ValueError, match="active dataset registration"):
            mark_ready(replace(publication, published_version="stale"))
        assert mark_ready(publication).capabilities.dense_discovery
    finally:
        store.close()
        registry.close()


def test_unverified_legacy_flags_do_not_survive_restart_as_discovery_proof(tmp_path):
    import sqlite3

    source = tmp_path / "legacy.csv"
    source.write_text("Measure,Value\nWater,2\n", encoding="utf-8")
    artifact = extract_dataset(source, tmp_path / "art", workspace_id="ws", document_id="doc")
    db_path = tmp_path / "registry.db"
    registry = DatasetRegistry(db_path)
    reg = registry.register(artifact.directory, workspace_id="ws", document_id="doc",
                            source_version=artifact.manifest.source_version)
    registry.close()
    with sqlite3.connect(db_path) as conn:
        conn.execute("UPDATE datasets SET dense_ready = 1, lexical_ready = 1")
    reopened = DatasetRegistry(db_path)
    try:
        active = reopened.get_dataset("ws", reg.dataset_id)
        assert not active.dense_ready and not active.lexical_ready
        assert not active.capabilities.dense_discovery and not active.capabilities.lexical_discovery
    finally:
        reopened.close()
