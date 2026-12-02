"""DynamoDB table store implementation for production structured table storage.

Stores structured table schemas, rows, ingestion manifests, and checkpoints
in DynamoDB (`kre-table`) using versioned keys and atomic TransactWriteItems batches.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import logging
import random
import threading
import time
from typing import Any
import uuid

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from config import settings
from db.table_store.base import AggregateOp, Predicate, PredicateOp, TableRowList, bind_schema_identity
from schemas.structured_table import (
    ColumnDefinition,
    HeaderTopology,
    InferredDtype,
    StructuredTable,
    TableCell,
    TableRow,
    TableSchema,
)

logger = logging.getLogger(__name__)


def _serialize_relation_item(item: Any) -> Any:
    if isinstance(item, dict):
        return item
    if hasattr(item, "model_dump"):
        return item.model_dump()
    if hasattr(item, "__dict__"):
        return dict(item.__dict__)
    return item


def _schema_to_json(schema: TableSchema) -> str:
    cols = []
    for c in schema.columns:
        cols.append({
            "col_index": c.col_index,
            "name": c.name,
            "path_hierarchy": list(c.path_hierarchy),
            "inferred_dtype": c.inferred_dtype.value,
            "unit": c.unit,
            "sample_values": list(c.sample_values),
            "null_ratio": c.null_ratio,
        })
    fk_list = [_serialize_relation_item(fk) for fk in getattr(schema, "foreign_keys", ())] if getattr(schema, "foreign_keys", None) else []
    sr_list = [_serialize_relation_item(sr) for sr in getattr(schema, "schema_relations", ())] if getattr(schema, "schema_relations", None) else []
    meta = dict(getattr(schema, "metadata", {}) or {})
    data = {
        "columns": cols,
        "header_rows": list(schema.header_rows),
        "header_topology": schema.header_topology.value,
        "confidence": schema.confidence,
        "foreign_keys": fk_list,
        "schema_relations": sr_list,
        "metadata": meta,
    }
    return json.dumps(data)


def _json_to_schema(s: str) -> TableSchema:
    data = json.loads(s)
    cols = []
    for c in data.get("columns", []):
        cols.append(ColumnDefinition(
            col_index=c["col_index"],
            name=c["name"],
            path_hierarchy=tuple(c.get("path_hierarchy", ())),
            inferred_dtype=InferredDtype(c.get("inferred_dtype", "string")),
            unit=c.get("unit"),
            sample_values=tuple(c.get("sample_values", ())),
            null_ratio=c.get("null_ratio", 0.0),
        ))
    return TableSchema(
        columns=tuple(cols),
        header_rows=tuple(data.get("header_rows", (0,))),
        header_topology=HeaderTopology(data.get("header_topology", "single_row")),
        confidence=data.get("confidence", 1.0),
        foreign_keys=tuple(data.get("foreign_keys", ())),
        schema_relations=tuple(data.get("schema_relations", ())),
        metadata=dict(data.get("metadata", {}) or {}),
    )


def _cells_to_json(cells: tuple[TableCell, ...] | list[TableCell]) -> str:
    raw_list = []
    for c in cells:
        val = c.normalized_value
        if isinstance(val, Decimal):
            norm_val = str(val)
        else:
            norm_val = val
        raw_list.append({
            "cell_id": c.cell_id,
            "row_index": c.row_index,
            "col_index": c.col_index,
            "coordinate": c.coordinate,
            "raw_value": str(c.raw_value) if c.raw_value is not None else None,
            "normalized_value": norm_val,
            "inferred_dtype": c.inferred_dtype.value if hasattr(c.inferred_dtype, "value") else str(c.inferred_dtype),
            "unit": c.unit,
        })
    return json.dumps(raw_list)


def _json_to_cells(s: str) -> tuple[TableCell, ...]:
    raw_list = json.loads(s)
    cells = []
    for d in raw_list:
        norm = d.get("normalized_value")
        if norm is not None and d.get("inferred_dtype") in ("decimal", "integer", "currency", "percentage"):
            try:
                norm = Decimal(str(norm))
            except Exception:
                pass
        cells.append(TableCell(
            cell_id=d.get("cell_id", ""),
            row_index=d.get("row_index", 0),
            col_index=d.get("col_index", 0),
            coordinate=d.get("coordinate", ""),
            raw_value=d.get("raw_value"),
            normalized_value=norm,
            inferred_dtype=InferredDtype(d.get("inferred_dtype", "string")),
            unit=d.get("unit"),
        ))
    return tuple(cells)


class DynamoDBTableStore:
    """Production TableStore implementation backed by DynamoDB (kre-table).

    Key Patterns:
      Schema Item:
        PK = TABLE#{workspace_id}#{table_id}#V#{version}    SK = SCHEMA
      Row Items:
        PK = TABLE#{workspace_id}#{table_id}#V#{version}    SK = ROW#{row_index:010d}
      Checkpoint Item:
        PK = INGESTION#{workspace_id}#{document_id}#V#{version}  SK = CHECKPOINT
      Active Version Pointer:
        PK = TABLE#{workspace_id}#{table_id}                SK = ACTIVE_VERSION
      Manifest Items:
        PK = INGESTION#{workspace_id}#{document_id}         SK = MANIFEST#V#{version}
        PK = INGESTION#{workspace_id}#{document_id}         SK = MANIFEST
      Workspace Catalogue:
        PK = WORKSPACE#{workspace_id}                       SK = TABLE#{table_id}
    """

    def __init__(
        self,
        table_name: str | None = None,
        client: Any = None,
        resource: Any = None,
    ) -> None:
        self.table_name = table_name or settings.DYNAMODB_TABLE_NAME
        self._client = client
        self._resource = resource
        self._tel_lock = threading.Lock()
        self.last_query_telemetry: dict[str, Any] = {}
        self.reset_query_telemetry()

    def reset_query_telemetry(self) -> None:
        with self._tel_lock:
            self.last_query_telemetry = {
                "dynamodb_query_pages": 0,
                "dynamodb_scan_pages": 0,
                "dynamodb_request_ms": 0.0,
                "dynamodb_retry_count": 0,
                "dynamodb_fallback_reason": None,
            }

    def _timed_ddb_call(self, op_type: str, fn: Any, **kwargs: Any) -> dict[str, Any]:
        t0 = time.perf_counter()
        try:
            resp = fn(**kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            page_key = "dynamodb_scan_pages" if op_type == "scan" else "dynamodb_query_pages"
            with self._tel_lock:
                self.last_query_telemetry["dynamodb_request_ms"] = round(
                    float(self.last_query_telemetry.get("dynamodb_request_ms", 0.0)) + elapsed_ms, 3
                )
                self.last_query_telemetry[page_key] = int(self.last_query_telemetry.get(page_key, 0)) + 1
        meta = resp.get("ResponseMetadata") if isinstance(resp, dict) else None
        if isinstance(meta, dict):
            with self._tel_lock:
                self.last_query_telemetry["dynamodb_retry_count"] = int(
                    self.last_query_telemetry.get("dynamodb_retry_count", 0)
                ) + int(meta.get("RetryAttempts", 0) or 0)
        return resp

    @property
    def client(self):
        if self._client is None:
            from aws.infra import get_client
            self._client = get_client("dynamodb")
        return self._client

    @property
    def resource(self):
        if self._resource is None:
            from aws.infra import get_resource
            self._resource = get_resource("dynamodb")
        return self._resource

    @property
    def table(self):
        return self.resource.Table(self.table_name)

    # -------------------------------------------------------------------------
    # Schema and Versioning
    # -------------------------------------------------------------------------

    def store_schema(
        self,
        table_id: str,
        workspace_id: str,
        schema: TableSchema,
        document_id: str,
        document_version: str,
        parser_version: str = "1.0.0",
        schema_version: str = "",
    ) -> None:
        if not workspace_id:
            raise ValueError("workspace_id must not be empty")

        now = datetime.now(timezone.utc).isoformat()
        pk = f"TABLE#{workspace_id}#{table_id}#V#{document_version}"
        col_names = [c.name for c in schema.columns]

        item = {
            "PK": pk,
            "SK": "SCHEMA",
            "table_id": table_id,
            "workspace_id": workspace_id,
            "document_id": document_id,
            "document_version": document_version,
            "schema_json": _schema_to_json(schema),
            "col_count": len(schema.columns),
            "col_names": col_names,
            "parser_version": parser_version,
            "schema_version": schema_version,
            "ingested_at_utc": now,
        }
        self.table.put_item(Item=item)
        logger.info("DynamoDBTableStore.store_schema table=%s doc_ver=%s cols=%d",
                    table_id, document_version, len(col_names))

    def write_row_batch_with_checkpoint(
        self,
        table_id: str,
        workspace_id: str,
        document_id: str,
        version: str,
        rows: list[TableRow],
        checkpoint_batch: int,
        source_rows: int,
        attempted_rows: int,
        persisted_rows: int,
        rejected_rows: int,
        parser_version: str,
        schema_version: str,
        content_hash: str,
        indexed_columns: list[int] | None = None,
    ) -> None:
        """Write a batch of rows and update ingestion checkpoint atomically.

        DynamoDB TransactWriteItems supports up to 100 actions and 4MB per call.
        We batch at most 99 rows + 1 checkpoint update per transaction.
        Checkpoints advance ONLY when the transaction succeeds!
        """
        if not workspace_id:
            raise ValueError("workspace_id must not be empty")

        now = datetime.now(timezone.utc).isoformat()
        table_pk = f"TABLE#{workspace_id}#{table_id}#V#{version}"
        cp_pk = f"INGESTION#{workspace_id}#{document_id}#V#{version}"

        # If batch has more than 99 rows, chunk into slices of 99
        chunk_size = 99
        for start_idx in range(0, max(1, len(rows)), chunk_size):
            chunk_rows = rows[start_idx: start_idx + chunk_size]
            transact_items = []

            for r in chunk_rows:
                sk = f"ROW#{r.row_index:010d}"
                row_item = {
                    "PK": {"S": table_pk},
                    "SK": {"S": sk},
                    "row_id": {"S": r.row_id},
                    "row_index": {"N": str(r.row_index)},
                    "cells_json": {"S": _cells_to_json(r.cells)},
                    "is_header": {"BOOL": r.is_header},
                    "is_subtotal": {"BOOL": r.is_subtotal},
                    "is_empty": {"BOOL": r.is_empty},
                }
                if indexed_columns and not r.is_header:
                    idx_col = int(indexed_columns[0])
                    if 0 <= idx_col < len(r.cells):
                        raw_v = r.cells[idx_col].normalized_value if r.cells[idx_col].normalized_value is not None else r.cells[idx_col].raw_value
                        if raw_v is not None and str(raw_v).strip():
                            val_norm = str(raw_v).strip().lower()
                            gsi1_pk_val = f"CELL#{workspace_id}#{table_id}#V#{version}#C#{idx_col}#V#{val_norm}"
                            if len(gsi1_pk_val.encode("utf-8")) <= 2048:
                                row_item["GSI1PK"] = {"S": gsi1_pk_val}
                                row_item["GSI1SK"] = {"S": sk}
                transact_items.append({
                    "Put": {
                        "TableName": self.table_name,
                        "Item": row_item,
                    }
                })

            # Checkpoint action (advances only with transaction commit)
            cp_item = {
                "PK": {"S": cp_pk},
                "SK": {"S": "CHECKPOINT"},
                "table_id": {"S": table_id},
                "document_id": {"S": document_id},
                "workspace_id": {"S": workspace_id},
                "version": {"S": version},
                "checkpoint_batch": {"N": str(checkpoint_batch)},
                "source_rows": {"N": str(source_rows)},
                "attempted_rows": {"N": str(attempted_rows)},
                "persisted_rows": {"N": str(persisted_rows)},
                "rejected_rows": {"N": str(rejected_rows)},
                "parser_version": {"S": parser_version},
                "schema_version": {"S": schema_version},
                "content_hash": {"S": content_hash},
                "updated_at_utc": {"S": now},
            }
            transact_items.append({
                "Put": {
                    "TableName": self.table_name,
                    "Item": cp_item,
                }
            })

            max_retries = 6
            for attempt in range(max_retries):
                try:
                    self.client.transact_write_items(TransactItems=transact_items)
                    break
                except Exception as e:
                    error_code = getattr(e, "response", {}).get("Error", {}).get("Code", "")
                    if error_code in ("ValidationException", "AccessDeniedException", "ResourceNotFoundException"):
                        logger.error("Non-transient DynamoDB error (%s), failing immediately: %s", error_code, e)
                        raise
                    if attempt == max_retries - 1:
                        logger.error("DynamoDBTableStore transact_write_items failed after %d attempts: %s", max_retries, e)
                        raise
                    # Cap maximum single retry delay to 2.0s to avoid blocking worker threads for extended intervals
                    sleep_time = min(2.0, (2 ** attempt) * 0.5) + random.uniform(0.0, 0.1)
                    logger.warning("DynamoDBTableStore transact_write_items retry %d/%d after %.2fs error: %s", attempt + 1, max_retries, sleep_time, e)
                    time.sleep(sleep_time)

    def publish_active_version(
        self,
        table_id: str,
        workspace_id: str,
        document_id: str,
        version: str,
        manifest: dict,
    ) -> None:
        """Publish active version pointer, catalogue item, and immutable manifest after validation."""
        if not workspace_id:
            raise ValueError("workspace_id must not be empty")

        now = datetime.now(timezone.utc).isoformat()

        # 1. Active Version Pointer: PK = TABLE#{workspace_id}#{table_id}, SK = ACTIVE_VERSION
        idx_cols = [int(c) for c in (manifest.get("indexed_columns") or [])][:1]
        cell_idx_complete = bool(
            manifest.get("coverage_complete", False)
            and manifest.get("cell_index_complete", False)
            and idx_cols
        )
        active_item = {
            "PK": f"TABLE#{workspace_id}#{table_id}",
            "SK": "ACTIVE_VERSION",
            "active_version": version,
            "table_id": table_id,
            "document_id": document_id,
            "workspace_id": workspace_id,
            "coverage_complete": bool(manifest.get("coverage_complete", False)),
            "processing_finished": bool(manifest.get("processing_finished", False)),
            "source_rows": int(manifest.get("source_rows", 0)),
            "persisted_rows": int(manifest.get("persisted_rows", 0)),
            "rejected_rows": int(manifest.get("rejected_rows", 0)),
            "indexed_columns": idx_cols,
            "cell_index_complete": cell_idx_complete,
            "published_at_utc": now,
        }
        self.table.put_item(Item=active_item)

        # 2. Immutable Manifest: PK = INGESTION#{workspace_id}#{document_id}, SK = MANIFEST#V#{version}
        # and active manifest pointer SK = MANIFEST
        serialized_manifest = dict(manifest)
        serialized_manifest["updated_at_utc"] = now
        serialized_manifest.setdefault("table_id", table_id)
        serialized_manifest.setdefault("workspace_id", workspace_id)
        serialized_manifest.setdefault("document_id", document_id)
        serialized_manifest.setdefault("document_version", version)

        man_v_item = {
            "PK": f"INGESTION#{workspace_id}#{document_id}",
            "SK": f"MANIFEST#V#{version}",
            **serialized_manifest,
        }
        self.table.put_item(Item=man_v_item)

        man_latest_item = {
            "PK": f"INGESTION#{workspace_id}#{document_id}",
            "SK": "MANIFEST",
            **serialized_manifest,
        }
        self.table.put_item(Item=man_latest_item)

        # 3. Workspace Catalogue: PK = WORKSPACE#{workspace_id}, SK = TABLE#{table_id}
        cat_item = {
            "PK": f"WORKSPACE#{workspace_id}",
            "SK": f"TABLE#{table_id}",
            "table_id": table_id,
            "document_id": document_id,
            "active_version": version,
            "coverage_complete": bool(manifest.get("coverage_complete", False)),
            "updated_at_utc": now,
        }
        self.table.put_item(Item=cat_item)

        logger.info("DynamoDBTableStore published active version table=%s ver=%s coverage_complete=%s",
                    table_id, version, manifest.get("coverage_complete"))

    def publish_document_manifest(
        self,
        document_id: str,
        workspace_id: str,
        version: str,
        manifest: dict,
    ) -> None:
        """Publish document-level manifest (e.g. aggregated multi-sheet workbook coverage)."""
        if not workspace_id:
            raise ValueError("workspace_id must not be empty")
        now = datetime.now(timezone.utc).isoformat()
        serialized = dict(manifest)
        serialized["updated_at_utc"] = now
        serialized.setdefault("workspace_id", workspace_id)
        serialized.setdefault("document_id", document_id)
        serialized.setdefault("document_version", version)
        self.table.put_item(
            Item={
                "PK": f"INGESTION#{workspace_id}#{document_id}",
                "SK": f"MANIFEST#V#{version}",
                **serialized,
            }
        )
        self.table.put_item(
            Item={
                "PK": f"INGESTION#{workspace_id}#{document_id}",
                "SK": "MANIFEST",
                **serialized,
            }
        )

    def get_active_version(self, table_id: str, workspace_id: str) -> str | None:
        if not workspace_id:
            return None
        pk = f"TABLE#{workspace_id}#{table_id}"
        resp = self.table.get_item(Key={"PK": pk, "SK": "ACTIVE_VERSION"})
        item = resp.get("Item")
        if item:
            return item.get("active_version")
        return None

    def list_tables(self, workspace_id: str) -> list[str]:
        """List all active tables for workspace via catalogue lookup — zero table scans."""
        if not workspace_id:
            return []
        pk = f"WORKSPACE#{workspace_id}"
        resp = self.table.query(
            KeyConditionExpression=Key("PK").eq(pk) & Key("SK").begins_with("TABLE#")
        )
        items = resp.get("Items", [])
        tables = [item["table_id"] for item in items if "table_id" in item]
        return sorted(tables)

    def get_ingestion_manifest(
        self,
        document_id: str,
        workspace_id: str,
        version: str | None = None,
    ) -> dict | None:
        if not workspace_id or not document_id:
            return None
        pk = f"INGESTION#{workspace_id}#{document_id}"
        sk = f"MANIFEST#V#{version}" if version else "MANIFEST"
        resp = self.table.get_item(Key={"PK": pk, "SK": sk})
        item = resp.get("Item")
        if not item:
            return None
        # Clean DynamoDB types
        res = dict(item)
        res.pop("PK", None)
        res.pop("SK", None)
        return res

    def get_checkpoint(
        self,
        document_id: str,
        workspace_id: str,
        version: str,
    ) -> dict | None:
        if not workspace_id or not document_id:
            return None
        pk = f"INGESTION#{workspace_id}#{document_id}#V#{version}"
        resp = self.table.get_item(Key={"PK": pk, "SK": "CHECKPOINT"})
        item = resp.get("Item")
        if not item:
            return None
        res = dict(item)
        res.pop("PK", None)
        res.pop("SK", None)
        return res

    def has_coverage_complete_table(self, table_id: str, workspace_id: str) -> bool:
        if not workspace_id:
            return False
        pk = f"TABLE#{workspace_id}#{table_id}"
        resp = self.table.get_item(Key={"PK": pk, "SK": "ACTIVE_VERSION"})
        item = resp.get("Item")
        if item:
            return bool(item.get("coverage_complete", False))
        return False

    def get_table(
        self,
        table_id: str,
        workspace_id: str,
        version: str | None = None,
    ) -> StructuredTable | None:
        if not workspace_id:
            return None
        ver = version or self.get_active_version(table_id, workspace_id)
        if not ver:
            return None

        pk = f"TABLE#{workspace_id}#{table_id}#V#{ver}"
        resp = self.table.get_item(Key={"PK": pk, "SK": "SCHEMA"})
        item = resp.get("Item")
        if not item or "schema_json" not in item:
            return None

        schema = _json_to_schema(item["schema_json"])
        doc_id = item.get("document_id", "")
        # Note: does NOT load all rows into memory; returns metadata with empty rows
        # Use query_rows or execute_single_pass_query to access rows
        return StructuredTable(
            table_id=table_id,
            document_id=doc_id,
            sheet_name=None,
            page_number=None,
            schema=schema,
            rows=(),
            row_count=int(item.get("col_count", 0)),
            col_count=len(schema.columns),
        )

    # -------------------------------------------------------------------------
    # Single-Pass Paginated Query Execution
    # -------------------------------------------------------------------------

    def _matches_predicate(self, cells: tuple[TableCell, ...], pred: Predicate) -> bool:
        if pred.column_index < 0 or pred.column_index >= len(cells):
            return False
        cell = cells[pred.column_index]
        cell_val = cell.normalized_value if cell.normalized_value is not None else cell.raw_value
        target_val = pred.value

        # Normalize string comparison
        if isinstance(cell_val, str) and isinstance(target_val, str):
            c_str, t_str = cell_val.strip().lower(), target_val.strip().lower()
            if pred.op == PredicateOp.EQ:
                return c_str == t_str
            if pred.op == PredicateOp.NEQ:
                return c_str != t_str
            if pred.op == PredicateOp.CONTAINS:
                return t_str in c_str

        # Numeric comparison
        try:
            if pred.op in (PredicateOp.EQ, PredicateOp.NEQ, PredicateOp.GT, PredicateOp.LT, PredicateOp.GTE, PredicateOp.LTE):
                try:
                    num_cell = Decimal(str(cell_val).replace(",", "").strip())
                    num_target = Decimal(str(target_val).replace(",", "").strip())
                    if pred.op == PredicateOp.EQ:
                        return num_cell == num_target
                    if pred.op == PredicateOp.NEQ:
                        return num_cell != num_target
                    if pred.op == PredicateOp.GT:
                        return num_cell > num_target
                    if pred.op == PredicateOp.LT:
                        return num_cell < num_target
                    if pred.op == PredicateOp.GTE:
                        return num_cell >= num_target
                    if pred.op == PredicateOp.LTE:
                        return num_cell <= num_target
                except Exception:
                    pass

            if pred.op == PredicateOp.EQ:
                return cell_val == target_val
            if pred.op == PredicateOp.NEQ:
                return cell_val != target_val
            if pred.op == PredicateOp.GT:
                return cell_val > target_val
            if pred.op == PredicateOp.LT:
                return cell_val < target_val
            if pred.op == PredicateOp.GTE:
                return cell_val >= target_val
            if pred.op == PredicateOp.LTE:
                return cell_val <= target_val
            if pred.op == PredicateOp.IN:
                return cell_val in target_val
            if pred.op == PredicateOp.CONTAINS:
                return str(target_val).lower() in str(cell_val).lower()
        except Exception:
            return False
        return False

    @staticmethod
    def _build_sk_ranges(total_rows_hint: int) -> list[tuple[str, str | None]]:
        """Partition ROW# sort keys into disjoint inclusive ranges covering all rows >= 0."""
        num_shards = min(16, max(2, total_rows_hint // 2000))
        step = max(1, (total_rows_hint + num_shards - 1) // num_shards)
        ranges: list[tuple[str, str | None]] = []
        for i in range(num_shards):
            start_idx = 0 if i == 0 else i * step + 1
            if i == num_shards - 1:
                ranges.append((f"ROW#{start_idx:010d}", None))
            else:
                end_idx = (i + 1) * step
                ranges.append((f"ROW#{start_idx:010d}", f"ROW#{end_idx:010d}"))
        return ranges

    def _run_single_pass_sk_range(
        self,
        table_pk: str,
        start_sk: str,
        end_sk: str | None,
        column_index: int | None,
        predicates: list[Predicate] | None,
        limit: int | None,
    ) -> tuple[list[str], list[int], list[Decimal], int]:
        matched_ids: list[str] = []
        matched_indices: list[int] = []
        numeric_values: list[Decimal] = []
        total_count = 0

        if end_sk is None:
            sk_expr = Key("SK").between(start_sk, "ROW#~")
        else:
            sk_expr = Key("SK").between(start_sk, end_sk)

        query_kwargs: dict[str, Any] = {
            "KeyConditionExpression": Key("PK").eq(table_pk) & sk_expr,
            "ConsistentRead": True,
        }

        while True:
            resp = self._timed_ddb_call("query", self.table.query, **query_kwargs)
            items = resp.get("Items", [])

            for item in items:
                if item.get("is_header"):
                    continue

                cells = _json_to_cells(item.get("cells_json", "[]"))
                if predicates and not all(self._matches_predicate(cells, p) for p in predicates):
                    continue

                r_id = item.get("row_id", "")
                r_idx = int(item.get("row_index", 0))

                total_count += 1
                matched_ids.append(r_id)
                matched_indices.append(r_idx)

                if column_index is not None and column_index < len(cells):
                    cell = cells[column_index]
                    val = cell.normalized_value
                    if val is not None:
                        if isinstance(val, Decimal):
                            numeric_values.append(val)
                        else:
                            try:
                                clean_str = str(val).replace(",", "").strip()
                                numeric_values.append(Decimal(clean_str))
                            except Exception:
                                pass

                if limit is not None and total_count >= limit:
                    break

            if limit is not None and total_count >= limit:
                break

            last_key = resp.get("LastEvaluatedKey")
            if not last_key:
                break
            query_kwargs["ExclusiveStartKey"] = last_key

        return matched_ids, matched_indices, numeric_values, total_count

    def _get_indexed_columns(self, table_id: str, workspace_id: str, version: str) -> set[int]:
        """Return column indices indexed on GSI1 for this active table version, if complete and ready."""
        pk = f"TABLE#{workspace_id}#{table_id}"
        resp = self.table.get_item(Key={"PK": pk, "SK": "ACTIVE_VERSION"})
        item = resp.get("Item") or {}
        if str(item.get("active_version") or "") != str(version):
            return set()
        if not bool(item.get("coverage_complete", False)) or not bool(item.get("cell_index_complete", False)):
            return set()
        raw_cols = item.get("indexed_columns") or []
        return {int(c) for c in raw_cols}

    def _run_gsi1_exact_lookup(
        self,
        workspace_id: str,
        table_id: str,
        version: str,
        indexed_pred: Predicate,
        all_predicates: list[Predicate],
        column_index: int | None,
    ) -> tuple[list[str], list[int], list[Decimal], int] | None:
        """Query GSI1 for exact cell value match within an active table version."""
        val_norm = str(indexed_pred.value).strip().lower()
        if not val_norm:
            return None
        gsi1_pk = f"CELL#{workspace_id}#{table_id}#V#{version}#C#{indexed_pred.column_index}#V#{val_norm}"
        if len(gsi1_pk.encode("utf-8")) > 2048:
            return None
        query_kwargs: dict[str, Any] = {
            "IndexName": "GSI1",
            "KeyConditionExpression": Key("GSI1PK").eq(gsi1_pk),
        }
        matched_ids: list[str] = []
        matched_indices: list[int] = []
        numeric_values: list[Decimal] = []
        total_count = 0

        try:
            while True:
                resp = self._timed_ddb_call("query", self.table.query, **query_kwargs)
                for item in resp.get("Items", []):
                    if item.get("is_header"):
                        continue
                    cells = _json_to_cells(item.get("cells_json", "[]"))
                    if all_predicates and not all(self._matches_predicate(cells, p) for p in all_predicates):
                        continue
                    total_count += 1
                    matched_ids.append(item.get("row_id", ""))
                    matched_indices.append(int(item.get("row_index", 0)))
                    if column_index is not None and column_index < len(cells):
                        val = cells[column_index].normalized_value
                        if val is not None:
                            if isinstance(val, Decimal):
                                numeric_values.append(val)
                            else:
                                try:
                                    numeric_values.append(Decimal(str(val).replace(",", "").strip()))
                                except Exception:
                                    pass
                last_key = resp.get("LastEvaluatedKey")
                if not last_key:
                    break
                query_kwargs["ExclusiveStartKey"] = last_key
        except ClientError as exc:
            code = (exc.response.get("Error") or {}).get("Code", "")
            if code in ("ValidationException", "ResourceNotFoundException"):
                with self._tel_lock:
                    self.last_query_telemetry["dynamodb_fallback_reason"] = "missing_gsi1"
                return None
            raise

        return matched_ids, matched_indices, numeric_values, total_count

    def execute_single_pass_query(
        self,
        table_id: str,
        workspace_id: str,
        column_index: int | None,
        op: AggregateOp | None,
        predicates: list[Predicate] | None = None,
        limit: int | None = None,
        version: str | None = None,
        total_rows_hint: int | None = None,
        is_unique_lookup: bool = False,
    ) -> tuple[Decimal | None, int, list[str], list[int], str]:
        """Single-pass paginated query over DynamoDB rows.

        Computes count, aggregate accumulator, row_ids, row_indices, and digest
        in ONE pass over paginated items, correctly handling the 1MB page boundary.
        """
        ver = version or self.get_active_version(table_id, workspace_id)
        if not ver:
            return None, 0, [], [], hashlib.sha256(b"").hexdigest()[:16]

        table_pk = f"TABLE#{workspace_id}#{table_id}#V#{ver}"

        matched_ids: list[str] = []
        matched_indices: list[int] = []
        numeric_values: list[Decimal] = []
        total_count = 0

        eq_preds = [p for p in (predicates or []) if p.op == PredicateOp.EQ]
        indexed_pred: Predicate | None = None
        if eq_preds and limit is None:
            try:
                indexed_cols = self._get_indexed_columns(table_id, workspace_id, ver)
                indexed_pred = next((p for p in eq_preds if p.column_index in indexed_cols), None)
            except Exception:
                indexed_pred = None

        gsi_res = None
        if indexed_pred is not None and is_unique_lookup:
            gsi_res = self._run_gsi1_exact_lookup(
                workspace_id=workspace_id,
                table_id=table_id,
                version=ver,
                indexed_pred=indexed_pred,
                all_predicates=list(predicates or []),
                column_index=column_index,
            )
            # An eventually consistent GSI cannot prove completeness for unique/missing, nor for
            # callers requiring the full selection. Only >= 2 matches on an ambiguity-only lookup
            # can short-circuit safely without scanning the base table.
            if gsi_res is not None and gsi_res[3] <= 1:
                with self._tel_lock:
                    self.last_query_telemetry["dynamodb_fallback_reason"] = "gsi1_completeness_unproven"
                gsi_res = None
        elif indexed_pred is not None:
            with self._tel_lock:
                self.last_query_telemetry["dynamodb_fallback_reason"] = "gsi1_completeness_unproven"

        if gsi_res is not None:
            matched_ids, matched_indices, numeric_values, total_count = gsi_res
        elif total_rows_hint is not None and total_rows_hint >= 1000 and limit is None:
            _ = self.table
            sk_ranges = self._build_sk_ranges(total_rows_hint)
            with ThreadPoolExecutor(max_workers=len(sk_ranges)) as pool:
                futures = [
                    pool.submit(
                        self._run_single_pass_sk_range,
                        table_pk,
                        s_sk,
                        e_sk,
                        column_index,
                        predicates,
                        None,
                    )
                    for s_sk, e_sk in sk_ranges
                ]
                for fut in futures:
                    s_ids, s_idx, s_nums, s_cnt = fut.result()
                    matched_ids.extend(s_ids)
                    matched_indices.extend(s_idx)
                    numeric_values.extend(s_nums)
                    total_count += s_cnt
        else:
            query_kwargs: dict[str, Any] = {
                "KeyConditionExpression": Key("PK").eq(table_pk) & Key("SK").begins_with("ROW#"),
                "ConsistentRead": True,
            }

            while True:
                resp = self._timed_ddb_call("query", self.table.query, **query_kwargs)
                items = resp.get("Items", [])

                for item in items:
                    if item.get("is_header"):
                        continue

                    cells = _json_to_cells(item.get("cells_json", "[]"))
                    if predicates:
                        if not all(self._matches_predicate(cells, p) for p in predicates):
                            continue

                    r_id = item.get("row_id", "")
                    r_idx = int(item.get("row_index", 0))

                    total_count += 1
                    matched_ids.append(r_id)
                    matched_indices.append(r_idx)

                    if column_index is not None and column_index < len(cells):
                        cell = cells[column_index]
                        val = cell.normalized_value
                        if val is not None:
                            if isinstance(val, Decimal):
                                numeric_values.append(val)
                            else:
                                try:
                                    clean_str = str(val).replace(",", "").strip()
                                    numeric_values.append(Decimal(clean_str))
                                except Exception:
                                    pass

                    if limit is not None and total_count >= limit:
                        break

                if limit is not None and total_count >= limit:
                    break

                last_key = resp.get("LastEvaluatedKey")
                if not last_key:
                    break
                query_kwargs["ExclusiveStartKey"] = last_key

        digest = hashlib.sha256(",".join(sorted(matched_ids)).encode()).hexdigest()[:16]

        agg_val: Decimal | None = None
        if op == AggregateOp.COUNT:
            agg_val = Decimal(total_count)
        elif op and numeric_values:
            if op == AggregateOp.SUM:
                agg_val = sum(numeric_values)
            elif op == AggregateOp.AVG:
                agg_val = sum(numeric_values) / Decimal(len(numeric_values))
            elif op == AggregateOp.MIN:
                agg_val = min(numeric_values)
            elif op == AggregateOp.MAX:
                agg_val = max(numeric_values)

        return agg_val, total_count, matched_ids, matched_indices, digest

    def get_schema(
        self,
        table_id: str,
        workspace_id: str,
        version: str | None = None,
    ) -> TableSchema | None:
        ver = version or self.get_active_version(table_id, workspace_id)
        if not ver:
            return None
        pk = f"TABLE#{workspace_id}#{table_id}#V#{ver}"
        resp = self.table.get_item(Key={"PK": pk, "SK": "SCHEMA"})
        item = resp.get("Item")
        if item and "schema_json" in item:
            return bind_schema_identity(
                _json_to_schema(item["schema_json"]),
                workspace_id=item.get("workspace_id") or workspace_id,
                table_id=item.get("table_id") or table_id,
                document_id=item.get("document_id"),
                document_version=item.get("document_version") or ver,
            )
        return None

    def get_row(
        self,
        table_id: str,
        workspace_id: str,
        row_id: str | int,
        version: str | None = None,
    ) -> TableRow | None:
        ver = version or self.get_active_version(table_id, workspace_id)
        if not ver:
            return None

        row_id_str = str(row_id)
        row_idx = int(row_id) if row_id_str.isdigit() else None
        table_pk = f"TABLE#{workspace_id}#{table_id}#V#{ver}"

        if row_idx is not None:
            sk = f"ROW#{row_idx:010d}"
            resp = self.table.get_item(Key={"PK": table_pk, "SK": sk})
            item = resp.get("Item")
            if item:
                cells = _json_to_cells(item.get("cells_json", "[]"))
                return TableRow(
                    row_id=item.get("row_id", ""),
                    row_index=int(item.get("row_index", 0)),
                    cells=cells,
                    is_header=item.get("is_header", False),
                    is_subtotal=item.get("is_subtotal", False),
                    is_empty=item.get("is_empty", False),
                )

        query_kwargs: dict[str, Any] = {
            "KeyConditionExpression": Key("PK").eq(table_pk) & Key("SK").begins_with("ROW#"),
            "Limit": 50,
        }
        resp = self.table.query(**query_kwargs)
        for item in resp.get("Items", []):
            if str(item.get("row_id")) == row_id_str:
                cells = _json_to_cells(item.get("cells_json", "[]"))
                return TableRow(
                    row_id=item.get("row_id", ""),
                    row_index=int(item.get("row_index", 0)),
                    cells=cells,
                    is_header=item.get("is_header", False),
                    is_subtotal=item.get("is_subtotal", False),
                    is_empty=item.get("is_empty", False),
                )
        return None

    def _run_query_rows_sk_range(
        self,
        table_pk: str,
        start_sk: str,
        end_sk: str | None,
        predicates: list[Predicate] | None,
    ) -> tuple[list[TableRow], int]:
        if end_sk is None:
            sk_expr = Key("SK").between(start_sk, "ROW#~")
        else:
            sk_expr = Key("SK").between(start_sk, end_sk)

        query_kwargs: dict[str, Any] = {
            "KeyConditionExpression": Key("PK").eq(table_pk) & sk_expr,
            "ConsistentRead": True,
        }
        rows: list[TableRow] = []
        scanned = 0
        while True:
            resp = self._timed_ddb_call("query", self.table.query, **query_kwargs)
            for item in resp.get("Items", []):
                scanned += 1
                if item.get("is_header"):
                    continue
                cells = _json_to_cells(item.get("cells_json", "[]"))
                if predicates and not all(self._matches_predicate(cells, p) for p in predicates):
                    continue
                rows.append(TableRow(
                    row_id=item.get("row_id", ""),
                    row_index=int(item.get("row_index", 0)),
                    cells=cells,
                    is_header=item.get("is_header", False),
                    is_subtotal=item.get("is_subtotal", False),
                    is_empty=item.get("is_empty", False),
                ))
            last_key = resp.get("LastEvaluatedKey")
            if not last_key:
                break
            query_kwargs["ExclusiveStartKey"] = last_key
        return rows, scanned

    def query_rows(
        self,
        table_id: str,
        workspace_id: str,
        predicates: list[Predicate] | None = None,
        limit: int | None = None,
        version: str | None = None,
        max_scan_items: int | None = None,
        total_rows_hint: int | None = None,
    ) -> list[TableRow]:
        ver = version or self.get_active_version(table_id, workspace_id)
        if not ver:
            return TableRowList([], is_truncated=False, scanned_count=0)

        table_pk = f"TABLE#{workspace_id}#{table_id}#V#{ver}"
        results: list[TableRow] = []
        scanned_count = 0
        is_truncated = False

        eq_preds = [p for p in (predicates or []) if p.op == PredicateOp.EQ]
        if eq_preds and limit is not None:
            try:
                indexed_cols = self._get_indexed_columns(table_id, workspace_id, ver)
                indexed_pred = next((p for p in eq_preds if p.column_index in indexed_cols), None)
            except Exception:
                indexed_pred = None
            if indexed_pred is not None:
                val_norm = str(indexed_pred.value).strip().lower()
                gsi1_pk = f"CELL#{workspace_id}#{table_id}#V#{ver}#C#{indexed_pred.column_index}#V#{val_norm}"
                if val_norm and len(gsi1_pk.encode("utf-8")) <= 2048:
                    q_kwargs: dict[str, Any] = {
                        "IndexName": "GSI1",
                        "KeyConditionExpression": Key("GSI1PK").eq(gsi1_pk),
                    }
                    try:
                        while True:
                            resp = self._timed_ddb_call("query", self.table.query, **q_kwargs)
                            for item in resp.get("Items", []):
                                scanned_count += 1
                                if item.get("is_header"):
                                    continue
                                cells = _json_to_cells(item.get("cells_json", "[]"))
                                if predicates and not all(self._matches_predicate(cells, p) for p in predicates):
                                    continue
                                results.append(TableRow(
                                    row_id=item.get("row_id", ""),
                                    row_index=int(item.get("row_index", 0)),
                                    cells=cells,
                                    is_header=item.get("is_header", False),
                                    is_subtotal=item.get("is_subtotal", False),
                                    is_empty=item.get("is_empty", False),
                                ))
                                if len(results) >= limit:
                                    break
                            if len(results) >= limit:
                                break
                            lk = resp.get("LastEvaluatedKey")
                            if not lk:
                                break
                            q_kwargs["ExclusiveStartKey"] = lk
                        if len(results) >= limit:
                            return TableRowList(results, is_truncated=True, scanned_count=scanned_count)
                        # Fewer than `limit` matches on eventually consistent GSI1 cannot prove absence;
                        # fall back to the pinned base-table version.
                        with self._tel_lock:
                            self.last_query_telemetry["dynamodb_fallback_reason"] = "gsi1_completeness_unproven"
                        results = []
                        scanned_count = 0
                    except ClientError as exc:
                        code = (exc.response.get("Error") or {}).get("Code", "")
                        if code in ("ValidationException", "ResourceNotFoundException"):
                            with self._tel_lock:
                                self.last_query_telemetry["dynamodb_fallback_reason"] = "missing_gsi1"
                            results = []
                            scanned_count = 0
                        else:
                            raise
        elif eq_preds and limit is None:
            with self._tel_lock:
                self.last_query_telemetry["dynamodb_fallback_reason"] = "gsi1_completeness_unproven"

        if total_rows_hint is not None and total_rows_hint >= 1000 and limit is None and max_scan_items is None:
            _ = self.table
            sk_ranges = self._build_sk_ranges(total_rows_hint)
            with ThreadPoolExecutor(max_workers=len(sk_ranges)) as pool:
                futures = [
                    pool.submit(self._run_query_rows_sk_range, table_pk, s_sk, e_sk, predicates)
                    for s_sk, e_sk in sk_ranges
                ]
                for fut in futures:
                    shard_rows, shard_scanned = fut.result()
                    results.extend(shard_rows)
                    scanned_count += shard_scanned
            results.sort(key=lambda r: r.row_index)
            return TableRowList(results, is_truncated=False, scanned_count=scanned_count)

        query_kwargs: dict[str, Any] = {
            "KeyConditionExpression": Key("PK").eq(table_pk) & Key("SK").begins_with("ROW#"),
            "ConsistentRead": True,
        }

        while True:
            resp = self._timed_ddb_call("query", self.table.query, **query_kwargs)
            items = resp.get("Items", [])
            for idx, item in enumerate(items):
                scanned_count += 1
                if item.get("is_header"):
                    continue
                cells = _json_to_cells(item.get("cells_json", "[]"))
                if predicates and not all(self._matches_predicate(cells, p) for p in predicates):
                    if max_scan_items is not None and scanned_count >= max_scan_items:
                        has_more = (idx + 1 < len(items)) or bool(resp.get("LastEvaluatedKey"))
                        if has_more:
                            is_truncated = True
                        break
                    continue

                results.append(TableRow(
                    row_id=item.get("row_id", ""),
                    row_index=int(item.get("row_index", 0)),
                    cells=cells,
                    is_header=item.get("is_header", False),
                    is_subtotal=item.get("is_subtotal", False),
                    is_empty=item.get("is_empty", False),
                ))
                if limit is not None and len(results) >= limit:
                    break
                if max_scan_items is not None and scanned_count >= max_scan_items:
                    has_more = (idx + 1 < len(items)) or bool(resp.get("LastEvaluatedKey"))
                    if has_more:
                        is_truncated = True
                    break

            if limit is not None and len(results) >= limit:
                break
            if max_scan_items is not None and scanned_count >= max_scan_items:
                break

            last_key = resp.get("LastEvaluatedKey")
            if not last_key:
                break
            query_kwargs["ExclusiveStartKey"] = last_key

        return TableRowList(results, is_truncated=is_truncated, scanned_count=scanned_count)

    def aggregate(
        self,
        table_id: str,
        workspace_id: str,
        column_index: int,
        op: AggregateOp,
        predicates: list[Predicate] | None = None,
        version: str | None = None,
    ) -> Decimal | None:
        agg_val, _, _, _, _ = self.execute_single_pass_query(
            table_id=table_id,
            workspace_id=workspace_id,
            column_index=column_index,
            op=op,
            predicates=predicates,
            limit=None,
            version=version,
        )
        return agg_val

    def invalidate_document_version(
        self,
        document_id: str,
        workspace_id: str,
        version: str | None = None,
    ) -> int:
        """Prune rows, schemas, checkpoints, and manifests for document version."""
        deleted_count = 0
        # If version not specified, find all versions from manifests
        versions_to_delete = []
        if version:
            versions_to_delete.append(version)
        else:
            pk = f"INGESTION#{workspace_id}#{document_id}"
            resp = self.table.query(
                KeyConditionExpression=Key("PK").eq(pk) & Key("SK").begins_with("MANIFEST#V#")
            )
            for it in resp.get("Items", []):
                sk = it["SK"]
                v = sk.replace("MANIFEST#V#", "")
                if v:
                    versions_to_delete.append(v)

        # For each version, delete rows and schema
        for v in versions_to_delete:
            # Find table_id from manifest
            man = self.get_ingestion_manifest(document_id, workspace_id, v)
            table_id = man.get("table_id") if man else None
            if table_id:
                table_pk = f"TABLE#{workspace_id}#{table_id}#V#{v}"
                # Query rows
                q_kwargs: dict[str, Any] = {"KeyConditionExpression": Key("PK").eq(table_pk)}
                while True:
                    r_resp = self.table.query(**q_kwargs)
                    for r_item in r_resp.get("Items", []):
                        self.table.delete_item(Key={"PK": r_item["PK"], "SK": r_item["SK"]})
                        deleted_count += 1
                    lk = r_resp.get("LastEvaluatedKey")
                    if not lk:
                        break
                    q_kwargs["ExclusiveStartKey"] = lk

                # Clear active pointer if this was active
                if self.get_active_version(table_id, workspace_id) == v:
                    self.table.delete_item(Key={"PK": f"TABLE#{workspace_id}#{table_id}", "SK": "ACTIVE_VERSION"})
                    self.table.delete_item(Key={"PK": f"WORKSPACE#{workspace_id}", "SK": f"TABLE#{table_id}"})

            # Delete checkpoint
            cp_pk = f"INGESTION#{workspace_id}#{document_id}#V#{v}"
            self.table.delete_item(Key={"PK": cp_pk, "SK": "CHECKPOINT"})
            # Delete version manifest
            self.table.delete_item(Key={"PK": f"INGESTION#{workspace_id}#{document_id}", "SK": f"MANIFEST#V#{v}"})

        if not version:
            self.table.delete_item(Key={"PK": f"INGESTION#{workspace_id}#{document_id}", "SK": "MANIFEST"})

        return deleted_count

    def store_table(self, table: StructuredTable, workspace_id: str) -> None:
        """Legacy compatibility store_table writing unversioned / default version."""
        v = str(uuid.uuid4())[:8]
        doc_id = table.document_id or f"doc_{table.table_id}"
        self.store_schema(table.table_id, workspace_id, table.schema, doc_id, v)
        self.write_row_batch_with_checkpoint(
            table_id=table.table_id,
            workspace_id=workspace_id,
            document_id=doc_id,
            version=v,
            rows=list(table.rows),
            checkpoint_batch=1,
            source_rows=len(table.rows),
            attempted_rows=len(table.rows),
            persisted_rows=len(table.rows),
            rejected_rows=0,
            parser_version="1.0.0",
            schema_version="legacy",
            content_hash=f"hash_{v}",
        )
        self.publish_active_version(
            table_id=table.table_id,
            workspace_id=workspace_id,
            document_id=doc_id,
            version=v,
            manifest={
                "table_id": table.table_id,
                "document_id": doc_id,
                "workspace_id": workspace_id,
                "document_version": v,
                "source_rows": len(table.rows),
                "persisted_rows": len(table.rows),
                "rejected_rows": 0,
                "coverage_complete": True,
                "processing_finished": True,
            },
        )

    def delete_table(self, table_id: str, workspace_id: str) -> bool:
        ver = self.get_active_version(table_id, workspace_id)
        if not ver:
            return False
        # Get document_id
        pk = f"TABLE#{workspace_id}#{table_id}"
        resp = self.table.get_item(Key={"PK": pk, "SK": "ACTIVE_VERSION"})
        doc_id = resp.get("Item", {}).get("document_id", "")
        self.invalidate_document_version(doc_id, workspace_id, ver)
        return True
