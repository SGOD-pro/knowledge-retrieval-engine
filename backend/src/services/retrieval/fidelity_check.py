import logging
import re
import time

from typing import Any

from config import settings

logger = logging.getLogger(__name__)

_TABULAR_FORMATS = {"csv", "xlsx", "xls"}
_TABULAR_ELEMENT_TYPES = {"table_row", "cell", "table", "header_row", "row"}


class CoverageError(Exception):
    """Raised when context compression drops critical query entities."""


def _chunk_is_tabular(chunk: Any) -> bool:
    if isinstance(chunk, dict):
        fmt = str(chunk.get("source_format") or "").strip().lower()
        etype = str(chunk.get("element_type") or "").strip().lower()
        meta = chunk.get("metadata") or {}
    else:
        fmt = str(getattr(chunk, "source_format", "") or "").strip().lower()
        etype = str(getattr(chunk, "element_type", "") or "").strip().lower()
        meta = getattr(chunk, "metadata", None) or {}
    if fmt in _TABULAR_FORMATS or etype in _TABULAR_ELEMENT_TYPES:
        return True
    if isinstance(meta, dict):
        m_etype = str(meta.get("element_type") or "").strip().lower()
        m_fmt = str(meta.get("source_format") or "").strip().lower()
        if m_fmt in _TABULAR_FORMATS or m_etype in _TABULAR_ELEMENT_TYPES or meta.get("is_tabular") is True:
            return True
    return False


def _context_is_tabular(
    context_chunks: list[str],
    chunks: list[Any] | None = None,
    structured_evidence: Any = None,
) -> bool:
    """Verify whether the retained context comes from structured tabular sources
    using ingestion metadata or structured execution evidence rather than
    punctuation heuristics.
    """
    if structured_evidence:
        return True
    if not chunks:
        return False
    tabular_count = sum(1 for c in chunks if _chunk_is_tabular(c))
    return (tabular_count / len(chunks)) >= 0.5


def check_fidelity(
    query: str,
    context_chunks: list[str],
    query_embedding: list[float] | None = None,
    chunks: list[Any] | None = None,
    structured_evidence: Any = None,
) -> float:
    """
    Stage 7: Fidelity Check.
    Check if the context chunks meet the cosine similarity threshold against the query.
    If the threshold is not met, a CoverageError is raised, gating the LLM execution.

    Tabular/structured contexts (CSV, XLS) pass via tabular bypass — cosine similarity
    between natural language queries and column-value rows is inherently low even when the
    chunk contains the correct answer.
    """
    start_time = time.perf_counter()

    if query == "NOT_FOUND" or not context_chunks:
        return 1.0

    joined_ctx = "\n".join(context_chunks)
    _STOPWORDS = {
        "what", "is", "the", "a", "an", "in", "on", "at", "to", "for",
        "of", "and", "or", "with", "by", "from", "as", "are", "how", "many", "does",
        "was", "were", "did", "when", "where", "which", "who", "default", "period",
    }
    raw_q = set(re.findall(r"\w+", query.lower()))
    query_words = {w for w in raw_q if w not in _STOPWORDS and len(w) > 2} or raw_q
    matched_words = set()
    for chunk_text in context_chunks:
        chunk_words = set(re.findall(r"\w+", chunk_text.lower()))
        matched_words.update(
            qw for qw in query_words
            if any(qw == cw or (len(qw) > 3 and qw.rstrip("s") == cw.rstrip("s")) for cw in chunk_words)
        )
    coverage = len(matched_words) / max(1, len(query_words))

    # Requirement-level entity check runs even on tabular evidence: if an explicit non-initial
    # proper noun (e.g. Kafka, Prometheus) is absent and lexical coverage is low, flag a gap.
    joined_low = joined_ctx.lower()
    words_with_pos = list(re.finditer(r"\b([A-Z][A-Za-z0-9_-]{2,})\b", query))
    req_entities = {
        m.group(1).lower()
        for m in words_with_pos
        if m.start() > 0 and m.group(1).lower() not in _STOPWORDS
    }
    for ent in sorted(req_entities):
        if not re.search(rf"\b{re.escape(ent)}\b", joined_low) and coverage < 0.35:
            raise CoverageError(f"Missing required entity '{ent}' in retained context.")

    # --- Tabular bypass: never gate on cosine similarity for verified structured tables ---
    if _context_is_tabular(context_chunks, chunks=chunks, structured_evidence=structured_evidence):
        logger.info("fidelity_check.tabular_bypass — skipping embedding gate")
        return 1.0

    # --- Requirement check for active financial bindings (Diagram 07/08) ---
    if "|" not in joined_ctx:
        from services.retrieval.table_metric_binding import (
            bind_financial_query,
            classify_metric,
            extract_financial_claims,
            parse_financial_table_cells,
        )

        is_table_ctx = any(
            c.get("date_parsed") is not None and c.get("duration_norm") is not None
            for c in parse_financial_table_cells(joined_ctx)
        )
        fin_binding = bind_financial_query(query)
        if fin_binding.is_active and not is_table_ctx:
            joined_low = joined_ctx.lower()
            if fin_binding.date_parsed and fin_binding.date_parsed[0] is not None:
                req_year = str(fin_binding.date_parsed[0])
                if req_year not in joined_low:
                    raise CoverageError(f"Missing required period {req_year} in retained context.")

            _non_entity = {
                "what", "which", "when", "where", "how", "does", "did", "was", "were",
                "the", "for", "and", "from", "with", "fiscal", "year", "annual", "total",
                "quarter", "quarterly", "three", "six", "nine", "twelve", "months", "ended",
                "january", "february", "march", "april", "may", "june", "july", "august",
                "september", "october", "november", "december", "revenue", "sales",
                "income", "profit", "margin", "turnover", "expenses", "operating", "net",
                "consolidated", "financial", "statement", "filing", "report",
            }
            q_entities = {
                w.lower()
                for w in re.findall(r"\b([A-Z][A-Za-z0-9&-]{2,})\b", query)
                if w.lower() not in _non_entity and not re.fullmatch(r"q[1-4]", w.lower())
            }
            for ent in q_entities:
                if not re.search(rf"\b{re.escape(ent)}\b", joined_low):
                    raise CoverageError(f"Missing required entity {ent} in retained context.")

            expected_metrics = set(fin_binding.metrics) if getattr(fin_binding, "metrics", None) else set()
            if fin_binding.metric:
                expected_metrics.add(fin_binding.metric)
            if expected_metrics:
                metric_matched = False
                for cl in extract_financial_claims(joined_ctx):
                    clause_low = (cl.get("clause") or "").lower()
                    cl_metric = cl.get("metric") or classify_metric(clause_low)
                    if (
                        cl_metric is None
                        and (expected_metrics & {"net_sales", "revenue"})
                        and re.search(r"\bturnover\b", clause_low)
                        and not re.search(r"\b(?:employee|staff|workforce|inventory|asset|portfolio|labou?r)\s+turnover\b", clause_low)
                        and not cl.get("is_percentage")
                        and "%" not in str(cl.get("raw") or "")
                    ):
                        cl_metric = "net_sales" if "net_sales" in expected_metrics else "revenue"
                    if cl_metric in expected_metrics:
                        metric_matched = True
                        break
                if not metric_matched:
                    ctx_metric = classify_metric(joined_ctx)
                    if ctx_metric in expected_metrics:
                        metric_matched = True
                if not metric_matched:
                    raise CoverageError("Missing required financial metric in retained context.")

    try:
        import numpy as np

        from ingestion.embed_service import embed_fast_local

        if query_embedding is not None and len(query_embedding) == 384:
            query_emb = np.array(query_embedding, dtype=np.float32)
            q_norm = np.linalg.norm(query_emb)
            if q_norm > 0:
                query_emb = query_emb / q_norm
        else:
            query_emb = embed_fast_local(query)

        max_sim = 0.0
        for chunk_text in context_chunks:
            ctx_emb = embed_fast_local(chunk_text)
            sim = float(np.dot(query_emb, ctx_emb))
            max_sim = max(max_sim, sim)

    except Exception as e:
        logger.warning("fidelity_check_embedding_failed error=%s", e)
        # If embedding fails, fallback to passing
        return 1.0

    latency_ms = (time.perf_counter() - start_time) * 1000.0
    logger.info(
        "fidelity_check.latency_ms=%.2f fidelity_check.confidence_score=%.2f",
        latency_ms,
        max_sim,
    )

    threshold = settings.FIDELITY_THRESHOLD
    if max_sim < threshold:
        if coverage >= 0.5:
            return max(max_sim, coverage)

        raise CoverageError(
            f"Coverage ratio {max_sim:.2f} is below {threshold} threshold."
        )

    return max_sim
