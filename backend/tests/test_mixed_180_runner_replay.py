"""Offline replay regression tests for run_mixed_180_benchmark.py."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from db.workspace_boundary_repo import DocumentSnapshot, InMemoryWorkspaceBoundaryRepository
from schemas.models import Chunk
import scripts.run_mixed_180_benchmark as runner


def test_runner_persists_evidence_and_replays_grades_offline(tmp_path: Path):
    ws = "ws_replay_test"
    b_repo = InMemoryWorkspaceBoundaryRepository()
    b_repo.create_workspace("Replay WS", "owner-1", workspace_id=ws)

    b_repo.create_source(ws, "2103.16775v1.pdf", source_id="doc_pdf")
    b_repo.save_document_snapshot(
        DocumentSnapshot(
            workspace_id=ws,
            document_id="doc_pdf",
            source="2103.16775v1.pdf",
            version="v_pdf",
            format="pdf",
            created_at="2026-12-01T00:00:00Z",
        )
    )

    b_repo.create_source(ws, "MO_Post_2024_25.csv", source_id="doc_mo")
    b_repo.save_document_snapshot(
        DocumentSnapshot(
            workspace_id=ws,
            document_id="doc_mo",
            source="MO_Post_2024_25.csv",
            version="v_mo",
            format="csv",
            created_at="2026-12-01T00:00:00Z",
        )
    )

    chunks = [
        Chunk(
            id="doc_pdf:p1:0",
            document_id="doc_pdf",
            source_format="pdf",
            element_type="paragraph",
            page_number=1,
            text="The corpus comprises 650 works from archival collections.",
            workspace_id=ws,
            document_version="v_pdf",
        ),
        Chunk(
            id="doc_pdf:p3:0",
            document_id="doc_pdf",
            source_format="pdf",
            element_type="paragraph",
            page_number=3,
            text="We analyzed 6,567 papers in total.",
            workspace_id=ws,
            document_version="v_pdf",
        ),
        Chunk(
            id="doc_mo:row:1",
            document_id="doc_mo",
            source_format="csv",
            element_type="table_row",
            text="SYSTEM: UNANI | SANCTION: 105 | VACANT: 46",
            workspace_id=ws,
            document_version="v_mo",
        ),
    ]

    class _MockQR:
        def get_all_chunks(self, workspace_id: str = ""):
            return chunks

    def _mock_caller(payload: dict):
        q = payload["query"]
        if "650" in q or "how many works" in q.lower():
            return {
                "answer": "650 works.",
                "citations": [
                    {
                        "chunk_id": "doc_pdf:p1:0",
                        "document_filename": "2103.16775v1.pdf",
                        "document_version": "v_pdf",
                        "page_number": 1,
                        "location_reference": "Page 1",
                        "text": "The corpus comprises 650 works from archival collections.",
                    }
                ],
                "executed_path": "vector_rerank",
                "synthesis_calls": 1,
                "token_usage": {"input_tokens": 100, "output_tokens": 10},
            }
        if "unani" in q.lower():
            return {
                "answer": "43.81% (46 / 105).",
                "citations": [
                    {
                        "chunk_id": "doc_mo:row:1",
                        "document_filename": "MO_Post_2024_25.csv",
                        "document_version": "v_mo",
                        "evidence_type": "structured_aggregate",
                        "operator": "ratio",
                        "target_column": "VACANT",
                        "predicate_columns": ["SYSTEM"],
                        "predicate_values": ["UNANI"],
                        "operands": [46, 105],
                        "row_ids": ["doc_mo:row:1"],
                        "result_value": "43.81",
                        "unit": "percent",
                        "location_reference": "1 row(s) from MO_Post_2024_25",
                        "text": "SYSTEM: UNANI | SANCTION: 105 | VACANT: 46",
                    }
                ],
                "executed_path": "structured_aggregate",
                "synthesis_calls": 0,
                "token_usage": {"input_tokens": 0, "output_tokens": 0},
            }
        # Failing answer case (KRE180-Q002)
        return {
            "answer": "1,234 papers.",
            "citations": [
                {
                    "chunk_id": "doc_pdf:p3:0",
                    "document_filename": "2103.16775v1.pdf",
                    "document_version": "v_pdf",
                    "page_number": 3,
                    "location_reference": "Page 3",
                    "text": "We analyzed 6,567 papers in total.",
                }
            ],
            "executed_path": "vector_rerank",
            "synthesis_calls": 1,
            "token_usage": {"input_tokens": 90, "output_tokens": 8},
        }

    out_dir = tmp_path / "run_out"
    with (
        patch.object(runner, "get_workspace_boundary_repo", return_value=b_repo),
        patch.object(runner, "QueryRepository", return_value=_MockQR()),
    ):
        summary = runner.run_mixed_180(
            workspace_id=ws,
            question_ids=["KRE180-Q001", "KRE180-Q101", "KRE180-Q002"],
            output_dir=out_dir,
            query_caller=_mock_caller,
        )

    assert summary["runner_version"] == "2.4.0"
    assert summary["questions_only_sha256"]
    assert summary["test_suite_sha256"]

    results_path = out_dir / "mixed_180_results.json"
    saved = json.loads(results_path.read_text(encoding="utf-8"))
    by_id = {r["id"]: r for r in saved}

    assert by_id["KRE180-Q001"]["answer_correct"] is True
    assert by_id["KRE180-Q001"]["grounded_correct"] is True
    assert by_id["KRE180-Q101"]["answer_correct"] is True
    assert by_id["KRE180-Q101"]["grounded_correct"] is True
    assert by_id["KRE180-Q002"]["answer_correct"] is False
    assert by_id["KRE180-Q002"]["grounded_correct"] is False

    # Replay offline without any workspace reads or provider calls
    bench_path = Path(__file__).resolve().parents[2] / "data" / "kre_benchmark_180.json"
    replayed = runner.replay_saved_180_results(results_path, bench_path)
    replayed_by_id = {r["id"]: r for r in replayed}

    for qid in ("KRE180-Q001", "KRE180-Q101", "KRE180-Q002"):
        assert replayed_by_id[qid]["answer_correct"] == by_id[qid]["answer_correct"]
        assert replayed_by_id[qid]["grounded_correct"] == by_id[qid]["grounded_correct"]
        assert replayed_by_id[qid]["reason"] == by_id[qid]["reason"]
