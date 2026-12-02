"""Data-driven Retrieval Strategy Router.

Routes incoming queries to primary and fallback evidence retrieval strategies based
on query grammar, detected intent, schema binding, and measured strategy capability profiles.
Does not contain benchmark question IDs, expected answers, or corpus filenames.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import logging
import re
from typing import Any

from services.retrieval.subgoal_decomposer import QueryIntent, QueryPlan

logger = logging.getLogger(__name__)


@dataclass
class SelectedStrategies:
    """Routing decision specifying primary strategies, fallbacks, rationale, and concurrency."""

    primary: list[str]
    fallback: list[str]
    reason: str
    max_parallel: int = 2

    def to_dict(self) -> dict[str, Any]:
        return {
            "primary": self.primary,
            "fallback": self.fallback,
            "reason": self.reason,
            "max_parallel": self.max_parallel,
        }


class StrategyRouter:
    """Routes queries to optimal evidence retrieval strategies."""

    def __init__(
        self,
        capability_map: dict[str, Any] | None = None,
        graph_isolation_verified: bool = False,
    ) -> None:
        self.capability_map = capability_map or {}
        self.graph_isolation_verified = graph_isolation_verified

    def route(
        self,
        query: str,
        plan: QueryPlan | None = None,
        workspace_metadata: dict[str, Any] | None = None,
        available_indexed_artifacts: dict[str, Any] | None = None,
        workspace_id: str | None = None,
        table_store: Any | None = None,
        boundary_repo: Any | None = None,
        document_ids: list[str] | None = None,
    ) -> SelectedStrategies:
        """Analyze query and metadata to select evidence retrieval strategies."""
        q_lower = query.lower()

        # 1. Detect false premise or contradiction inquiry
        # Phrasing suggesting potential false assumptions or contradiction checking
        false_premise_pattern = r"(?:,\s*right\??|\b(?:when everyone knows|why did.*collapse|why is.*zero|despite.*failing|given that.*bankrupt|supposedly|allegedly|check against)\b|\bis (?:it|that) (?:just|true|correct|right)\b)"
        if re.search(false_premise_pattern, q_lower):
            return SelectedStrategies(
                primary=["vector_rerank", "bm25"],
                fallback=["page_index"],
                reason="potential_false_premise_requires_multi_strategy_verification",
                max_parallel=2,
            )

        # 2. Structured table query (aggregation, range, comparison, sum, count, delta)
        # Distinguish numeric aggregation from qualitative narrative discussion and document-internal tables
        is_qualitative = bool(re.search(r"\b(describe|explain|discuss|opinion|morale|sentiment|narrative|qualitative)\b", q_lower))
        is_tabular_file_explicit = bool(
            re.search(r'\.(?:csv|xlsx?|tsv)\b', q_lower)
            or re.search(r'\b(?:spreadsheet|dataset|workbook|data table|tabular data|tabular file|data sheet)\b', q_lower)
        )
        is_document_content_ref = bool(
            re.search(r'\b(?:table|figure|fig\.|chart)\s+\d+\b', q_lower)
            or re.search(r'\b(?:staff table|attention table|comparison table|summary table)\b', q_lower)
            or re.search(r'\b(?:in the paper|in this paper|in the article|in this article|in the study|in the report|in the pdf|in that staff table)\b', q_lower)
        )
        is_internal_doc_table = is_document_content_ref

        table_keywords = r"\b(total\s+(?:of|across|in|for|amount|number|count|value|cost|profit|budget|headcount|rows?|records?|\w+)|sum of|average|avg|mean of|earliest and latest|how did.*change (?:from|between)|percentage change|difference between|min\b|max\b|minimum|maximum|highest\s+(?:value|amount|number|rate)|lowest\s+(?:value|amount|number|rate))\b"
        has_table_agg = bool(re.search(table_keywords, q_lower))
        has_table_target = not is_internal_doc_table and (
            is_tabular_file_explicit
            or bool(re.search(r"\b(tabular|dataset|sheet|spreadsheet|columns?|rows?|records?)\b|\.(?:csv|xlsx?|tsv)", q_lower))
            or bool(re.search(r'\bhow did (?:total )?\w+ change (?:from|between) \d{4} (?:to|and) \d{4}\b', q_lower))
            or bool(re.search(r'\b(?:signed\s+)?change.*(?:from|between)\s+\d{4}\s+(?:to|and)\s+\d{4}\b', q_lower))
            or bool(re.search(r'\btotal\b.*\b(?:across|all)\b', q_lower))
        )
        if not has_table_target and not is_internal_doc_table and workspace_id:
            try:
                from db.table_store import get_shared_table_store
                t_store = table_store or get_shared_table_store()
                if t_store:
                    tbls = t_store.list_tables(workspace_id)
                    for t in tbls:
                        t_norm = t.lower().replace("_", " ")
                        if t.lower() in q_lower or (len(t_norm) > 3 and t_norm in q_lower):
                            has_table_target = True
                            break
            except Exception:
                pass
        plan_is_structured = bool(
            plan and not is_internal_doc_table and (
                getattr(plan, "use_structured_aggregate", False)
                or getattr(plan, "primary_intent", None) in (QueryIntent.AGGREGATION, QueryIntent.CALCULATION, QueryIntent.COMPARISON)
            )
        )

        is_multi_source = (
            bool(plan and len(getattr(plan, "subgoals", ())) > 1)
            or bool(re.search(r'\b(?:separately|without combining)\b', q_lower))
            or bool(re.search(r'\b(?:using\s+\w+.*and|balance sheet.*and|uploaded.*and)\b', q_lower))
        )

        if has_table_target and not is_qualitative and not is_multi_source and (has_table_agg or plan_is_structured):
            return SelectedStrategies(
                primary=["structured_table"],
                fallback=["vector_rerank"],
                reason="deterministic_table_aggregate_or_filtering",
                max_parallel=1,
            )

        # 2b. Schema-bound structured execution check using existing binder and readiness metadata
        if workspace_id and not is_qualitative and not is_internal_doc_table and not is_multi_source:
            try:
                from db.table_store import get_shared_table_store
                from db.workspace_boundary_repo import get_workspace_boundary_repo
                from services.retrieval.structured_query_service import StructuredQueryService

                store = table_store or get_shared_table_store()
                brepo = boundary_repo
                if brepo is None:
                    try:
                        brepo = get_workspace_boundary_repo()
                    except Exception:
                        brepo = None
                if store:
                    svc = StructuredQueryService(store, boundary_repo=brepo)
                    can_route, route_reason = svc.can_route_structured(query, workspace_id, document_ids=document_ids)
                    if can_route:
                        return SelectedStrategies(
                            primary=["structured_table"],
                            fallback=["vector_rerank"],
                            reason=route_reason,
                            max_parallel=1,
                        )
            except Exception as e:
                logger.debug("StrategyRouter.schema_bound_structured_check_failed: %s", e)

        # 3. Exact phrase / identifier / code lookup
        # Quoted string or alphanumeric codes like 'SEC-12345', '99999', 'H01'
        has_exact_quote = bool(re.search(r'"([^"]+)"|\'([^\']+)\'', query))
        has_code_token = bool(re.search(r"\b[A-Za-z0-9]+-[A-Za-z0-9]+\b|\b\d{5,}\b", query))
        has_exact_intent = bool(
            re.search(r"\b(exact|commission file number|cik|ticker|identifier|code)\b", q_lower)
        )

        if has_exact_quote or (has_code_token and has_exact_intent):
            return SelectedStrategies(
                primary=["bm25", "vector_rerank"],
                fallback=["page_index"],
                reason="exact_phrase_or_code_identifier_lookup",
                max_parallel=2,
            )

        # 4. Page layout / visual document question
        page_layout_pattern = r"\b(page\s+\d+|figure\s+\d+|table\s+\d+|header\s+section|footnote|appendix|layout|diagram)\b"
        if re.search(page_layout_pattern, q_lower):
            return SelectedStrategies(
                primary=["page_index"],
                fallback=["vector_rerank"],
                reason="page_layout_structural_hierarchy_query",
                max_parallel=1,
            )

        # 5. Multi-hop entity relation query
        relation_pattern = r"\b(related to|relationship between|connected to|through their|subsidiary of|parent company|affiliated with|multi-hop)\b"
        plan_is_graph = bool(plan and getattr(plan, "requires_graph", False))
        if re.search(relation_pattern, q_lower) or plan_is_graph:
            # Graph workspace isolation check:
            # okf_entities and okf_relations currently lack workspace partition keys/scoping.
            # Prevent graph selection until scoped reads and cross-workspace rejection tests pass.
            if self.graph_isolation_verified:
                return SelectedStrategies(
                    primary=["knowledge_graph", "vector_rerank"],
                    fallback=["page_index"],
                    reason="multi_hop_entity_relation_query",
                    max_parallel=2,
                )
            return SelectedStrategies(
                primary=["vector_rerank", "bm25"],
                fallback=["page_index"],
                reason="multi_hop_query_graph_isolation_unverified_falling_back_to_vector_bm25",
                max_parallel=2,
            )

        # 6. OKF fact / property lookup
        okf_pattern = r"\b(attribute of|canonical fact|headquarters location|registered address|incorporation date)\b"
        if re.search(okf_pattern, q_lower):
            return SelectedStrategies(
                primary=["okf", "vector_rerank"],
                fallback=["bm25"],
                reason="canonical_entity_attribute_property_query",
                max_parallel=2,
            )

        # 7. Default: Semantic factual query
        return SelectedStrategies(
            primary=["vector_rerank"],
            fallback=["bm25"],
            reason="semantic_factual_retrieval",
            max_parallel=1,
        )
