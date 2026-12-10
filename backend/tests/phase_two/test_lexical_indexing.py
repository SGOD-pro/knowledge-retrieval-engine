"""Direct pytest tests for Phase 2 BM25 lexical indexing, empty-sheet accounting, and lifecycle safety."""

from __future__ import annotations

import json
import math
import shutil
from collections import Counter
from pathlib import Path

import pytest
from phase1.publication.coverage import classify_block
from phase2.indexing import (
    BM25LexicalIndexStore,
    LexicalIndexConfig,
    index_document_lexical,
    index_workspace_lexical,
    remove_document_from_lexical_index,
    search_lexical_index,
    tokenize_lexical,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
OUTPUT_DIR = REPO_ROOT / "backend" / "output"


def test_empty_workbook_sheet_classified_excluded_while_failed_table_remains_unresolved():
    empty_sheet = {"id": "sheet-2", "type": "table", "headers": [], "header_source": "empty", "row_count": 0, "rows": []}
    assert classify_block(empty_sheet, set(), "v1") == ("excluded", "empty_workbook_sheet")

    failed_non_empty_table = {"id": "t-1", "type": "table", "headers": [], "header_source": "none", "row_count": 0, "rows": []}
    assert classify_block(failed_non_empty_table, set(), "v1") == ("unresolved", "table_grid_missing")


def test_tokenizer_handles_acronyms_identifiers_financial_and_punctuation():
    toks = tokenize_lexical("GPT-3 achieved 12.5% on NFHS-5 ($1.5M) SEC_10Q!")
    for expected in ("gpt-3", "gpt3", "gpt", "3", "12.5%", "12.5", "nfhs-5", "nfhs5", "nfhs", "5", "1.5m", "sec_10q", "sec", "10q"):
        assert expected in toks
    assert tokenize_lexical("") == []
    assert tokenize_lexical("   ...---!!!   ") == []


def test_bm25_scores_match_independent_reference_and_tie_breaking(tmp_path):
    store = BM25LexicalIndexStore()
    docs = [
        ("doc_b", "alpha beta gamma"),
        ("doc_a", "alpha beta gamma"),
        ("doc_c", "alpha delta epsilon zeta"),
    ]
    recs = []
    from phase2.indexing.lexical_contracts import LexicalIndexRecord
    for name, txt in docs:
        recs.append(LexicalIndexRecord(
            doc_key=f"ws:{name}:id1:g1", workspace_id="ws", document=name, input_id="id1",
            evidence_type="narrative", admission_tier="auto_admitted",
            original_content_sha256="a" * 64, payload_sha256="a" * 64, sanitized=False,
            source_version="v1", published_version="p1", heading_path=(), page_refs=(1,),
            text=txt, searchable_text=txt, index_generation="g1",
        ))
    store.stage_generation("ws", "bundle", "g1", recs)
    store.activate_generation("ws", "bundle", "g1")

    cfg = LexicalIndexConfig(k1=1.5, b=0.75, delta=1.0)
    hits = search_lexical_index("beta", workspace_id="ws", store=store, config=cfg, limit=10)
    # Deterministic tie breaking: doc_a sorts before doc_b when scores are identical
    assert [h.document for h in hits] == ["doc_a", "doc_b"]

    # Independent BM25Plus formula check on "beta"
    tokenized = [tokenize_lexical(t) for _, t in docs]
    avgdl = sum(len(d) for d in tokenized) / len(tokenized)
    df = sum(1 for d in tokenized if "beta" in d)
    idf = math.log((len(tokenized) + 1) / df)
    tf = Counter(tokenized[0])["beta"]
    dl = len(tokenized[0])
    expected_score = idf * (1.0 + (tf * (cfg.k1 + 1.0)) / (tf + cfg.k1 * (1.0 - cfg.b + cfg.b * dl / avgdl)))
    assert abs(hits[0].score - expected_score) < 1e-6

    assert search_lexical_index("", workspace_id="ws", store=store) == []
    assert search_lexical_index("nonexistent_xyzzy_token", workspace_id="ws", store=store) == []


def test_full_corpus_lexical_coverage_dataset_discovery_and_frozen_queries(tmp_path):
    store = BM25LexicalIndexStore(path=tmp_path / "bm25_disk")
    rep = index_workspace_lexical(
        OUTPUT_DIR, workspace_id="qualification", store=store, index_state_dir=tmp_path / "idx",
    )
    assert rep.total_documents == 20
    assert rep.indexed_documents == 8
    assert rep.partial_documents == 12
    assert rep.unavailable_documents == 0
    assert rep.total_indexed_records == 1122
    assert rep.total_excluded_rejected == 61
    assert rep.total_excluded_unresolved == 367
    assert rep.total_excluded_structural == 1181

    # Frozen source-grounded lexical queries across heterogeneous documents (unrelated docs stay independent)
    frozen_queries = [
        ("NFHS-5 India Districts Factsheet", "NFHS_5_India_Districts_Factsheet_Data"),
        ("National Financial Reporting Authority NFRA", "2022050694-NFRA-Annual-Report"),
        ("multi-head attention scaled dot-product", "1706.03762v7"),
        ("SEC Form 10-Q", "SEC-Form-10Q"),
        ("NITI Sandhan", "Newsletter-NITI-SandhanOct-25"),
    ]
    for query, expected_doc in frozen_queries:
        hits = search_lexical_index(query, workspace_id="qualification", store=store, limit=3)
        assert hits, f"Expected hits for {query}"
        assert expected_doc in [h.document for h in hits], f"{expected_doc} not in top-3 for {query}"

    # Workspace isolation
    assert search_lexical_index("NFRA", workspace_id="other-ws", store=store) == []

    # Restart recovery from disk
    reloaded = BM25LexicalIndexStore(path=tmp_path / "bm25_disk")
    assert len(reloaded.list_active_records("qualification")) == 1122
    assert search_lexical_index("NFRA", workspace_id="qualification", store=reloaded, limit=1)[0].document == "2022050694-NFRA-Annual-Report"


def test_lexical_interrupted_publication_replacement_and_deletion(tmp_path, monkeypatch):
    store = BM25LexicalIndexStore(path=tmp_path / "bm25")
    doc_dir = tmp_path / "survay"
    shutil.copytree(OUTPUT_DIR / "survay", doc_dir)

    r1 = index_document_lexical(doc_dir, workspace_id="ws", store=store, index_state_dir=tmp_path / "idx")
    assert r1.status == "INDEXED"
    gen1 = r1.index_generation

    # Interrupted stage_generation preserves active gen1
    monkeypatch.setattr(store, "stage_generation", lambda *_a, **_k: (_ for _ in ()).throw(OSError("stage fail")))
    with pytest.raises(OSError, match="stage fail"):
        index_document_lexical(doc_dir, workspace_id="ws", store=store, index_state_dir=tmp_path / "idx")
    assert store.get_active_generation("ws", "survay") == gen1

    monkeypatch.undo()
    r2 = index_document_lexical(doc_dir, workspace_id="ws", store=store, index_state_dir=tmp_path / "idx")
    assert r2.deleted_stale_count == 1
    assert store.get_active_generation("ws", "survay") == r2.index_generation

    removed = remove_document_from_lexical_index("ws", "survay", store=store, index_state_dir=tmp_path / "idx")
    assert removed == 1
    assert store.list_active_records("ws", document="survay") == []
    assert not (tmp_path / "idx" / "survay" / "lexical_index_manifest.json").exists()
