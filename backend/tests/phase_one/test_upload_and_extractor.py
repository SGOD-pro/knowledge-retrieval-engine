"""E2E tests for DocumentUploadService and DocumentExtractor using files from the root data/ folder."""

from dataclasses import asdict
import json
import mimetypes
import os
from pathlib import Path
import time

import pytest
import requests

from phase1.extraction.service import DocumentExtractor, ExtractedDocument
from phase1.ingestion.upload import DocumentUploadService

CACHE_FILE = Path(__file__).parent / "uploaded_test_docs.json"
OUTPUT_DIR = Path(__file__).parent / "output"
REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = REPO_ROOT / "data"

_SUPPORTED_EXTENSIONS = frozenset({
    ".pdf",
    ".txt",
    ".md",
    ".csv",
    ".xlsx",
    ".xlsm",
    ".xls",
    ".docx",
    ".pptx",
})


def _load_data_files() -> list[tuple[Path, str]]:
    """Collect document files placed in the root data/ folder."""
    if not DATA_DIR.exists():
        return []
    resolved: list[tuple[Path, str]] = []
    for path in sorted(DATA_DIR.rglob("*")):
        if path.is_file() and path.suffix.lower() in _SUPPORTED_EXTENSIONS:
            mime, _ = mimetypes.guess_type(path.name)
            resolved.append((path, mime or "application/octet-stream"))
    return resolved


def _get_or_upload_docs(batch_size: int = 5) -> list[dict]:
    records: list[dict] = (
        json.loads(CACHE_FILE.read_text(encoding="utf-8")) if CACHE_FILE.exists() else []
    )
    uploaded_names = {r["filename"] for r in records}

    files = _load_data_files()
    assert files, f"No supported files found in {DATA_DIR}"
    pending = [(p, ct) for p, ct in files if p.name not in uploaded_names]
    if not pending:
        return records

    service = DocumentUploadService()
    for i in range(0, len(pending), batch_size):
        batch = pending[i : i + batch_size]
        for file_path, content_type in batch:
            t0 = time.perf_counter()
            presigned = service.create_presigned_upload_url(
                workspace_id="e2e-data-folder",
                filename=file_path.name,
                content_type=content_type,
            )
            resp = requests.put(
                presigned["upload_url"],
                data=file_path.read_bytes(),
                headers={"Content-Type": content_type},
                timeout=300,
            )
            resp.raise_for_status()

            saved = service.complete_upload(
                workspace_id="e2e-data-folder",
                document_id=presigned["document_id"],
                filename=file_path.name,
                s3_key=presigned["s3_key"],
                s3_bucket=presigned["s3_bucket"],
                content_type=content_type,
            )
            records.append(saved)
            CACHE_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")
            print(f"[UPLOAD] {file_path.name} ({file_path.stat().st_size} B) in {time.perf_counter() - t0:.2f}s", flush=True)

    return records


@pytest.mark.skipif(os.getenv("PHASE1_LIVE_TEST") != "1", reason="requires live AWS S3 and ODL Lambda")
def test_e2e_upload_once_and_extract_from_s3():
    docs = _get_or_upload_docs(batch_size=5)
    assert len(docs) > 0
    assert CACHE_FILE.exists()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results: list[dict] = []

    for doc in docs:
        t0 = time.perf_counter()
        extracted = DocumentExtractor(
            s3_key=doc["s3_key"],
            s3_bucket=doc["s3_bucket"],
            document_id=doc["document_id"],
        ).extract()
        elapsed = time.perf_counter() - t0
        print(f"[EXTRACT] {doc['filename']} -> {len(extracted.content)} chars in {elapsed:.2f}s", flush=True)
        assert isinstance(extracted, ExtractedDocument)
        assert len(extracted.content.strip()) > 0

        item = asdict(extracted)
        results.append(item)
        out_file = OUTPUT_DIR / f"{doc['document_id']}.json"
        out_file.write_text(json.dumps(item, indent=2, ensure_ascii=False), encoding="utf-8")

    (OUTPUT_DIR / "extracted_results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8"
    )
