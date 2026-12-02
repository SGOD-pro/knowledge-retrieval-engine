"""Ingestion parse service.

Parses a file into a Document, then:
1. Embeds all chunks (both fast + full embeddings).
2. Runs OKF extraction and persists to DynamoDB.

OKF extraction is fire-and-forget: failures are logged, never raised.
"""

import concurrent.futures
import logging
import time
import uuid
from pathlib import Path

from ingestion.format_router import route
from schemas.models import Document

logger = logging.getLogger(__name__)

# Bounded thread pool executor for background OKF extraction tasks
_OKF_EXECUTOR = concurrent.futures.ThreadPoolExecutor(
    max_workers=4,
    thread_name_prefix="okf_builder",
)


def generate_deterministic_doc_id(
    path_or_name: Path | str,
    workspace_id: str = "",
) -> str:
    """Generate a deterministic UUID5 for a document.

    Seed is ``f"{workspace_id}::{filename}"`` when workspace_id is provided,
    which guarantees isolation between workspaces that upload a file with the
    same name.  When workspace_id is omitted (legacy / migration fallback)
    the seed is the bare filename — identical to the previous behaviour.
    """
    name = path_or_name.name if isinstance(path_or_name, Path) else path_or_name
    seed = f"{workspace_id}::{name}" if workspace_id else name
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, seed))


def parse_file(
    path: Path,
    document_id: str | None = None,
    filename: str | None = None,
    workspace_id: str = "",
) -> Document:
    """Parse a file to a Document with chunks. Does NOT embed or run OKF.

    Embedding and OKF are orchestrated by the ingestion route handler
    so they can be skipped in unit tests that only care about parsing.
    """
    t0 = time.perf_counter()
    doc_filename = filename or path.name
    document_id = document_id or generate_deterministic_doc_id(
        doc_filename, workspace_id=workspace_id
    )
    source_format, adapter = route(path)
    raw_chunks = adapter(path, document_id, workspace_id=workspace_id)
    exclusions = tuple(getattr(raw_chunks, "exclusions", ()))
    incomplete_cov = bool(getattr(raw_chunks, "incomplete_coverage", False))

    file_ver = None
    if path.exists():
        try:
            import hashlib
            file_ver = hashlib.sha256(path.read_bytes()).hexdigest()[:32]
        except Exception:
            pass

    from dataclasses import replace

    chunk_list = []
    for c in raw_chunks:
        meta = dict(c.metadata or {})
        chunk_ver = meta.get("version") or meta.get("document_version") or file_ver
        if chunk_ver:
            meta["version"] = chunk_ver
            meta["document_version"] = chunk_ver
            chunk_list.append(replace(c, metadata=meta))
        else:
            chunk_list.append(c)

    chunks = tuple(chunk_list)
    sheet_inventory = None
    if source_format in ("xls", "xlsx") and file_ver:
        try:
            from ingestion.adapters.sheet_inventory import extract_workbook_sheet_inventory
            sheet_inventory = extract_workbook_sheet_inventory(
                path=path,
                source_format=source_format,
                version=file_ver,
                incomplete_coverage=incomplete_cov,
            )
        except Exception as inv_err:
            logger.warning("parse_service.sheet_inventory_failed doc_id=%s error=%s", document_id, inv_err)

    doc = Document(
        id=document_id,
        filename=doc_filename,
        source_format=source_format,
        chunks=chunks,
        workspace_id=workspace_id,
        incomplete_coverage_flag=incomplete_cov,
        exclusions=exclusions,
        sheet_inventory=sheet_inventory,
    )
    latency_ms = (time.perf_counter() - t0) * 1000.0
    logger.info(
        "parse_service.done doc_id=%s format=%s chunks=%d exclusions=%d latency_ms=%.2f",
        document_id,
        source_format,
        len(chunks),
        len(exclusions),
        latency_ms,
    )
    return doc


def ingest_document(
    path: Path,
    document_id: str | None = None,
    filename: str | None = None,
    provider: str = "dev",
    workspace_id: str = "",
) -> Document:
    """Full ingestion pipeline: parse → embed → OKF → return Document with embeddings.

    Use this in the /ingest route handler.
    Use parse_file() directly in unit tests.
    """
    doc = parse_file(
        path, document_id=document_id, filename=filename, workspace_id=workspace_id
    )
    chunks_list = list(doc.chunks)

    # Structured table ingestion (runs independently before embedding)
    if doc.source_format in ("csv", "xlsx", "xls"):
        try:
            from db.table_store import get_shared_table_store
            from ingestion.csv_table_ingester import ingest_csv_to_table_store

            store = get_shared_table_store()
            base_name = Path(doc.filename).stem.lower() if doc.filename else None
            if doc.source_format == "csv":
                res = ingest_csv_to_table_store(path, doc.id, workspace_id, store, table_name=base_name)
                logger.info(
                    "parse_service.structured_ingested doc_id=%s source=%d persisted=%d rejected=%d complete=%s",
                    doc.id,
                    res.source_rows,
                    res.persisted_rows,
                    res.rejected_rows,
                    res.coverage_complete,
                )
            elif doc.source_format in ("xls", "xlsx"):
                import csv as _csv
                import hashlib as _hashlib
                import tempfile as _tempfile

                wb_ver = _hashlib.sha256(path.read_bytes()).hexdigest()[:32]
                sheet_tables: list[dict[str, Any]] = []
                total_source_rows = 0
                total_persisted_rows = 0
                total_rejected_rows = 0
                all_rejection_reasons: list[str] = []
                all_complete = True

                def _ingest_sheet(sname: str, write_rows_fn: Any, total_sheets: int) -> None:
                    nonlocal total_source_rows, total_persisted_rows, total_rejected_rows, all_complete
                    with _tempfile.NamedTemporaryFile("w", suffix=".csv", newline="", delete=True, encoding="utf-8") as tmp:
                        writer = _csv.writer(tmp)
                        if not write_rows_fn(writer):
                            return
                        tmp.flush()
                        t_name = base_name if total_sheets == 1 else f"{base_name}__{sname.lower().replace(' ', '_')}"
                        res = ingest_csv_to_table_store(
                            Path(tmp.name), doc.id, workspace_id, store, table_name=t_name, version_override=wb_ver
                        )
                        total_source_rows += res.source_rows
                        total_persisted_rows += res.persisted_rows
                        total_rejected_rows += res.rejected_rows
                        all_rejection_reasons.extend(res.rejection_reasons)
                        all_complete = all_complete and res.coverage_complete
                        sheet_tables.append({
                            "table_id": res.table_id,
                            "sheet_name": sname,
                            "source_rows": res.source_rows,
                            "persisted_rows": res.persisted_rows,
                            "rejected_rows": res.rejected_rows,
                            "coverage_complete": res.coverage_complete,
                        })
                        logger.info(
                            "parse_service.excel_sheet_ingested doc_id=%s sheet=%s table=%s source=%d persisted=%d",
                            doc.id,
                            sname,
                            res.table_id,
                            res.source_rows,
                            res.persisted_rows,
                        )

                if doc.source_format == "xls":
                    import xlrd as _xlrd

                    wb = _xlrd.open_workbook(str(path))
                    sheet_names = wb.sheet_names()
                    for sname in sheet_names:
                        ws = wb.sheet_by_name(sname)
                        def _write_xls(writer: Any, _ws: Any = ws) -> bool:
                            if _ws.nrows == 0:
                                return False
                            for rx in range(_ws.nrows):
                                row_vals = [
                                    int(v) if isinstance(v, float) and v.is_integer() else v
                                    for v in (_ws.cell_value(rx, cx) for cx in range(_ws.ncols))
                                ]
                                if rx == 0 or any(v is not None and str(v).strip() != "" for v in row_vals):
                                    writer.writerow(["" if v is None else v for v in row_vals])
                            return True
                        _ingest_sheet(sname, _write_xls, len(sheet_names))
                else:
                    import openpyxl as _openpyxl

                    wb = _openpyxl.load_workbook(path, data_only=True, read_only=True)
                    try:
                        sheet_names = wb.sheetnames
                        for sname in sheet_names:
                            ws = wb[sname]
                            def _write_xlsx(writer: Any, _ws: Any = ws) -> bool:
                                rows_iter = _ws.iter_rows(values_only=True)
                                first_row = next(rows_iter, None)
                                while first_row is not None and not any(v is not None and str(v).strip() != "" for v in first_row):
                                    first_row = next(rows_iter, None)
                                if first_row is None:
                                    return False
                                writer.writerow(["" if v is None else str(v) for v in first_row])
                                for r in rows_iter:
                                    if any(v is not None and str(v).strip() != "" for v in r):
                                        writer.writerow(["" if v is None else v for v in r])
                                return True
                            _ingest_sheet(sname, _write_xlsx, len(sheet_names))
                    finally:
                        wb.close()

                if sheet_tables and hasattr(store, "publish_document_manifest"):
                    store.publish_document_manifest(
                        document_id=doc.id,
                        workspace_id=workspace_id,
                        version=wb_ver,
                        manifest={
                            "table_id": sheet_tables[-1]["table_id"],
                            "tables": sheet_tables,
                            "document_id": doc.id,
                            "workspace_id": workspace_id,
                            "document_version": wb_ver,
                            "source_rows": total_source_rows,
                            "persisted_rows": total_persisted_rows,
                            "rejected_rows": total_rejected_rows,
                            "rejection_reasons": all_rejection_reasons[:100],
                            "coverage_complete": all_complete,
                            "processing_finished": True,
                        },
                    )
        except Exception as e:
            logger.error("parse_service.structured_ingest_failed doc_id=%s error=%s", doc.id, e)
            raise

    # Embed both columns
    try:
        from ingestion.embed_service import embed_chunks_dual

        t0 = time.perf_counter()
        embedded = embed_chunks_dual(chunks_list, provider=provider)
        logger.info(
            "parse_service.embed_done doc_id=%s latency_ms=%.2f",
            doc.id,
            (time.perf_counter() - t0) * 1000,
        )
        doc = Document(
            id=doc.id,
            filename=doc.filename,
            source_format=doc.source_format,
            chunks=tuple(embedded),
            workspace_id=doc.workspace_id,
            incomplete_coverage_flag=doc.incomplete_coverage_flag,
            exclusions=doc.exclusions,
            sheet_inventory=doc.sheet_inventory,
        )
    except Exception as e:
        logger.error("parse_service.embed_failed doc_id=%s error=%s", doc.id, e)


    # PageIndex structural extraction and persistence for PDF documents
    if doc.source_format == "pdf":
        try:
            import hashlib
            from ingestion.page_index_service import extract_and_persist_page_index

            doc_ver = (
                hashlib.sha256(path.read_bytes()).hexdigest()[:32]
                if path.exists()
                else "v1"
            )
            extract_and_persist_page_index(
                path=path,
                document_id=doc.id,
                workspace_id=doc.workspace_id,
                document_version=doc_ver,
                chunks=doc.chunks,
            )
        except Exception as e:
            logger.error("parse_service.page_index_failed doc_id=%s error=%s", doc.id, e)

    # OKF — silent, bounded thread pool execution, never blocks ingestion
    try:
        from ingestion.okf_builder import build_okf

        _OKF_EXECUTOR.submit(build_okf, doc)
    except Exception as e:
        logger.error("parse_service.okf_failed doc_id=%s error=%s", doc.id, e)

    return doc
