"""Command-line entry point and orchestration for Phase 1 document processing."""

import argparse
import json
import logging
import mimetypes
import sys
import time
from collections.abc import Callable
from decimal import Decimal
from pathlib import Path
from typing import Any

import requests

# Phase 1 modules use top-level imports also when run as `python -m src.main`.
_SRC_DIR = Path(__file__).resolve().parent
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from aws.bedrock import BedrockClient
from aws.infra import AWSClient
from aws.payroll import Usage, UsageLedger
from phase1.extractor import DocumentExtractor
from phase1.pdf_repair import PDFRepair
from phase1.upload import DocumentUploadService

__all__ = [
    "DEFAULT_DATA_DIR",
    "DEFAULT_OUTPUT_DIR",
    "SUPPORTED_EXTENSIONS",
    "discover_files",
    "main",
    "orchestrate_phase1",
    "process_document",
    "upload_document",
]

logger = logging.getLogger(__name__)

_BACKEND_DIR = _SRC_DIR.parent
_REPO_ROOT = _BACKEND_DIR.parent
DEFAULT_DATA_DIR = _REPO_ROOT / "data"
DEFAULT_OUTPUT_DIR = _BACKEND_DIR / "output"

SUPPORTED_EXTENSIONS = frozenset(
    {
        ".pdf",
        ".txt",
        ".md",
        ".csv",
        ".xlsx",
        ".xlsm",
        ".xls",
        ".docx",
        ".pptx",
    }
)


def _resolve_input_path(path: Path, data_dir: Path) -> Path:
    if path.is_absolute():
        return path
    for base in (Path.cwd(), _REPO_ROOT, data_dir):
        candidate = base / path
        if candidate.exists():
            return candidate
    return path


def discover_files(
    data_dir: Path = DEFAULT_DATA_DIR, files: list[Path] | None = None
) -> list[Path]:
    """Return sorted supported document paths from explicit files or data_dir."""
    if files:
        resolved: list[Path] = []
        for raw_path in files:
            path = _resolve_input_path(raw_path, data_dir)
            if not path.is_file():
                raise FileNotFoundError(f"Input file not found: {raw_path}")
            if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                raise ValueError(
                    f"Unsupported file extension '{path.suffix}': {path.name}"
                )
            resolved.append(path)
        return resolved

    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")

    return [
        path
        for path in sorted(data_dir.rglob("*"))
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    ]


def upload_document(
    upload_service: DocumentUploadService,
    workspace_id: str,
    file_path: Path,
) -> dict[str, Any]:
    """Upload a local PDF or non-PDF document to S3 and persist metadata."""
    if file_path.suffix.lower() == ".pdf":
        return upload_service.upload_local_pdf(workspace_id, file_path)

    content_type, _ = mimetypes.guess_type(file_path.name)
    effective_type = content_type or "application/octet-stream"
    presigned = upload_service.create_presigned_upload_url(
        workspace_id=workspace_id,
        filename=file_path.name,
        content_type=effective_type,
    )
    response = requests.put(
        presigned["upload_url"],
        data=file_path.read_bytes(),
        headers={"Content-Type": effective_type},
        timeout=300,
    )
    response.raise_for_status()
    return upload_service.complete_upload(
        workspace_id=workspace_id,
        document_id=presigned["document_id"],
        filename=file_path.name,
        s3_key=presigned["s3_key"],
        s3_bucket=presigned["s3_bucket"],
        content_type=effective_type,
    )


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def process_document(
    file_path: Path,
    *,
    output_dir: Path,
    workspace_id: str,
    aws_client: AWSClient,
    upload_service: DocumentUploadService,
    bedrock_factory: Callable[[], BedrockClient],
    budget: Usage | None = None,
) -> dict[str, Any]:
    """Run upload -> extract -> repair -> save outputs for a single document."""
    upload_started = time.perf_counter()
    record = upload_document(upload_service, workspace_id, file_path)
    upload_ms = (time.perf_counter() - upload_started) * 1000.0

    extractor = DocumentExtractor(
        s3_key=record["s3_key"],
        s3_bucket=record["s3_bucket"],
        document_id=record["document_id"],
        aws_client=aws_client,
        source_version=record.get("version_id"),
    )

    document_id = record["document_id"]
    filename = file_path.name
    doc_output_dir = output_dir / file_path.stem
    md_path = doc_output_dir / "repaired.md"
    blocks_path = doc_output_dir / "blocks.json"
    blocks_payload: dict[str, Any] = {"document_id": document_id, "filename": filename}

    if file_path.suffix.lower() == ".pdf":
        extraction_started = time.perf_counter()
        extraction = extractor.extract_pdf()
        odl_ms = (time.perf_counter() - extraction_started) * 1000.0

        repair_result = PDFRepair(bedrock_factory).repair(
            extraction,
            source_pdf=file_path,
            workspace_id=workspace_id,
            job_id=record.get("job_id"),
            source_version=record.get("version_id"),
            budget=budget,
            ledger=UsageLedger() if budget is not None else None,
            upload_ms=upload_ms,
            odl_ms=odl_ms,
        )
        repair_result.write_markdown(md_path)
        status = repair_result.document_status
        unresolved_count = len(repair_result.unresolved)
        blocks_payload.update(
            source_version=repair_result.source_version,
            published_version=repair_result.published_version,
            document_status=status,
            blocks=list(repair_result.blocks),
            headings=list(repair_result.headings),
            figures=repair_result.figure_descriptions,
        )
    else:
        extracted = extractor.extract()
        doc_output_dir.mkdir(parents=True, exist_ok=True)
        md_path.write_text(extracted.content, encoding="utf-8")
        status = extracted.extraction_status
        unresolved_count = 0
        blocks_payload.update(
            extension=extracted.extension,
            source_version=extracted.source_version,
            extraction_status=status,
            blocks=list(extracted.ordered_blocks),
            native_structure=extracted.native_structure,
        )

    _write_json(blocks_path, blocks_payload)
    return {
        "filename": filename,
        "document_id": document_id,
        "status": status,
        "markdown_path": str(md_path),
        "blocks_path": str(blocks_path),
        "unresolved_count": unresolved_count,
    }


def orchestrate_phase1(
    *,
    data_dir: Path = DEFAULT_DATA_DIR,
    files: list[Path] | None = None,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    workspace_id: str = "default",
    budget: Usage | None = None,
    aws_client: AWSClient | None = None,
    upload_service: DocumentUploadService | None = None,
    bedrock_factory: Callable[[], BedrockClient] | None = None,
) -> list[dict[str, Any]]:
    """Orchestrate Phase 1 for all selected files from data_dir and save outputs."""
    target_files = discover_files(data_dir=data_dir, files=files)
    if not target_files:
        logger.warning("orchestrate.no_files data_dir=%s", data_dir)
        return []

    output_dir.mkdir(parents=True, exist_ok=True)
    aws = aws_client or AWSClient()
    uploader = upload_service or DocumentUploadService(aws_client=aws)
    factory = bedrock_factory or (lambda: BedrockClient(aws.bedrock()))

    summaries: list[dict[str, Any]] = []
    for file_path in target_files:
        logger.info("orchestrate.processing file=%s", file_path)
        summary = process_document(
            file_path,
            output_dir=output_dir,
            workspace_id=workspace_id,
            aws_client=aws,
            upload_service=uploader,
            bedrock_factory=factory,
            budget=budget,
        )
        summaries.append(summary)
        logger.info(
            "orchestrate.completed file=%s status=%s md=%s blocks=%s",
            file_path.name,
            summary["status"],
            summary["markdown_path"],
            summary["blocks_path"],
        )
    return summaries


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    parser = argparse.ArgumentParser(
        description="Run Phase 1 orchestration: data files -> upload -> extract -> repair -> output.",
    )
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument(
        "--files",
        type=Path,
        nargs="*",
        default=None,
        help="Specific file(s) to process",
    )
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--workspace-id", default="default")
    parser.add_argument("--max-calls", type=int, default=None)
    parser.add_argument("--max-cost-usd", default=None)
    args = parser.parse_args(argv)

    budget = None
    if args.max_calls is not None or args.max_cost_usd is not None:
        budget = Usage(
            calls=args.max_calls if args.max_calls is not None else 1000,
            input_tokens=10_000_000,
            output_tokens=1_000_000,
            cost_usd=Decimal(args.max_cost_usd)
            if args.max_cost_usd is not None
            else Decimal("10.00"),
            image_requests=1000,
        )

    summaries = orchestrate_phase1(
        data_dir=args.data_dir,
        files=args.files,
        output_dir=args.output_dir,
        workspace_id=args.workspace_id,
        budget=budget,
    )
    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
