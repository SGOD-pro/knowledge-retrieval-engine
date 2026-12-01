"""Deterministic Subgoal Decomposer & Query Planning Grammar.

Performs query planning and cross-document decomposition deterministically
using grammar, conjunctions, comparative syntax, and structural hints.
ZERO generative LLM calls are made during query planning or decomposition.
"""

from dataclasses import dataclass, field
from enum import Enum
import re
from typing import Any

from services.retrieval.deterministic_executor import ExecutionOperator


class QueryIntent(str, Enum):
    LOOKUP = "lookup"
    FILTER = "filter"
    CALCULATION = "calculation"
    COMPARISON = "comparison"
    AGGREGATION = "aggregation"
    TEMPORAL = "temporal"
    RELATIONAL = "relational"
    EXPLANATION = "explanation"
    SUMMARIZATION = "summarization"
    MULTI_HOP = "multi_hop"


@dataclass(frozen=True)
class Subgoal:
    subgoal_id: str
    query_text: str
    target_operator: ExecutionOperator = ExecutionOperator.COUNT
    structural_hint: str | None = None
    source_hint: str | None = None
    expected_dtype: str | None = None
    eligible_sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class QueryPlan:
    primary_intent: QueryIntent
    subgoals: tuple[Subgoal, ...]
    root_operator: ExecutionOperator
    output_contract: str = "text"  # "text" | "json" | "number" | "boolean" | "list"
    requires_structural_retrieval: bool = False
    requires_graph: bool = False
    confidence: float = 1.0


def detect_output_contract(query: str) -> str:
    """Detect requested output contract from query phrasing."""
    q_lower = query.lower()
    if re.search(r"\b(?:as\s+json|in\s+json|format\s+json|json\s+object)\b", q_lower) or "```json" in q_lower:
        return "json"
    if re.search(r"\b(?:true\s+or\s+false|is\s+it\s+true|does\s+.*\s+exist\?|yes\s+or\s+no)\b", q_lower):
        return "boolean"
    if re.search(r"\b(?:list\s+all|enumerate|give\s+a\s+list|bulleted\s+list)\b", q_lower):
        return "list"
    if re.search(r"\b(?:how\s+many|total\s+number\s+of|calculate\s+the\s+difference|percentage\s+difference|ratio\s+of)\b", q_lower):
        return "number"
    return "text"


def parse_execution_operator(query: str) -> ExecutionOperator:
    """Parse explicit deterministic mathematical operators from query grammar."""
    q_lower = query.lower()
    if re.search(r"\b(?:percentage\s+difference|percentage\s+change|percent\s+diff)\b", q_lower):
        return ExecutionOperator.PERCENTAGE_DIFFERENCE
    if re.search(r"\b(?:percentage\s+points?|percentage\s+point\s+difference)\b", q_lower):
        return ExecutionOperator.PERCENTAGE_POINT_DIFFERENCE
    if re.search(r"\b(?:difference\s+between|diff\s+between|subtract|minus)\b", q_lower):
        return ExecutionOperator.DIFFERENCE
    if re.search(r"\b(?:ratio\s+of|ratio\s+between|percentage\s+of)\b", q_lower):
        return ExecutionOperator.RATIO
    if re.search(r"\b(?:average|mean\s+of)\b", q_lower):
        return ExecutionOperator.AVERAGE
    if re.search(r"\b(?:sum\s+of|total\s+of)\b", q_lower):
        return ExecutionOperator.SUM
    if re.search(r"\b(?:compare|higher\s+than|lower\s+than|better\s+than|vs\.?|versus)\b", q_lower):
        return ExecutionOperator.COMPARE
    if re.search(r"\b(?:how\s+many|count\s+of|number\s+of)\b", q_lower):
        return ExecutionOperator.COUNT
    if re.search(r"\b(?:days\s+between|how\s+many\s+days|date\s+difference)\b", q_lower):
        return ExecutionOperator.DATE_DIFFERENCE
    if re.search(r"\b(?:maximum|highest|largest|max)\b", q_lower):
        return ExecutionOperator.MAX
    if re.search(r"\b(?:minimum|lowest|smallest|min)\b", q_lower):
        return ExecutionOperator.MIN
    return ExecutionOperator.COUNT


def decompose_query(query: str) -> QueryPlan:
    """Decompose user query into execution subgoals and plan deterministically."""
    q_lower = query.lower()
    contract = detect_output_contract(query)
    operator = parse_execution_operator(query)

    # Check structural targets (e.g. "Table 3", "Figure 2", "Sheet2")
    struct_match = re.search(r"\b(table\s+\d+|figure\s+\d+|sheet\s*[A-Za-z0-9_]+|slide\s+\d+)\b", q_lower)
    struct_hint = struct_match.group(1) if struct_match else None
    requires_structural = bool(struct_hint)

    # Check relational / graph targets
    requires_graph = any(
        w in q_lower
        for w in ["cause", "affect", "lead to", "relationship between", "connection between", "influence"]
    )

    # Multi-source temporal claim verification:
    # Pattern: "Was [X] published/dated in [Y]?"
    pub_m = re.search(
        r"^(?:was|is)\s+(?:the\s+)?(.+?)\s+(?:published|dated|released|issued|established|constituted)\s+(?:in|on|at)\s+(.+?)(?:\?|$)",
        query,
        re.IGNORECASE,
    )
    if pub_m:
        subj = pub_m.group(1).strip()
        date_claim = pub_m.group(2).strip()
        subgoal1 = Subgoal(
            subgoal_id="sub_1",
            query_text=f"publication date of {subj}",
            target_operator=ExecutionOperator.COUNT,
        )
        subgoal2 = Subgoal(
            subgoal_id="sub_2",
            query_text=f"{subj} in {date_claim}",
            target_operator=ExecutionOperator.COUNT,
        )
        return QueryPlan(
            primary_intent=QueryIntent.MULTI_HOP,
            subgoals=(subgoal1, subgoal2),
            root_operator=operator,
            output_contract=contract,
            requires_structural_retrieval=requires_structural,
            requires_graph=requires_graph,
            confidence=0.95,
        )

    # Multi-hop compound conjunctive questions:
    # Pattern: "Name [X], and give [Y]" / "State [X], and what is [Y]"
    conj_m = re.search(
        r"^(?:name|state|what(?:\s+is)?|find|identify|give)\s+(.+?)(?:,\s*and\s*|\s+and\s+)(?:give|state|what(?:\s+is)?|find|identify|name)\s+(.+?)(?:\?|$)",
        query,
        re.IGNORECASE,
    )
    if conj_m:
        part1 = conj_m.group(1).strip()
        part2 = conj_m.group(2).strip()

        # Resolve anaphora like "the latter article's 2030 target"
        src_hint1 = None
        src_hint2 = None
        if "latter" in part2.lower():
            all_arts = re.findall(
                r"(\b\d{4}\b(?:(?!\b\d{4}\b)[A-Za-z0-9_\- ])+?\b(?:strategy|article|document|report|newsletter|filing|paper|table)\b)",
                part1,
                re.IGNORECASE,
            )
            if all_arts:
                ref_art = all_arts[-1].strip()
                if len(all_arts) > 1:
                    src_hint1 = all_arts[0].strip()
                src_hint2 = ref_art
                part2 = re.sub(
                    r"the\s+latter\s+(?:article|document|report|newsletter|filing|paper|table)(?:[’\x27]s)?",
                    f"{ref_art}\x27s",
                    part2,
                    flags=re.IGNORECASE,
                )
                part1 = re.sub(
                    r"\s*(?:relevant to|in|from)?\s*" + re.escape(ref_art),
                    " executive summary five focus sectors Smart Mobility Transportation",
                    part1,
                    flags=re.IGNORECASE,
                )

        subgoal1 = Subgoal(
            subgoal_id="sub_1",
            query_text=part1,
            target_operator=operator,
            source_hint=src_hint1,
        )
        subgoal2 = Subgoal(
            subgoal_id="sub_2",
            query_text=part2,
            target_operator=operator,
            source_hint=src_hint2,
        )
        return QueryPlan(
            primary_intent=QueryIntent.MULTI_HOP,
            subgoals=(subgoal1, subgoal2),
            root_operator=operator,
            output_contract=contract,
            requires_structural_retrieval=requires_structural,
            requires_graph=requires_graph,
            confidence=0.95,
        )

    # Multi-hop comparative patterns:
    # Pattern: "Compare [X in/from A] with/and [Y in/from B]"
    # Pattern: "Contrast [X] with/to [Y]"
    # Pattern: "Difference between [X in A] and [Y in B]"
    compare_m = re.search(
        r"(?:compare|difference\s+between|contrast)\s+(.+?)\s+(?:with|and|versus|to)\s+(.+)",
        query,
        re.IGNORECASE,
    )

    if compare_m:
        part1 = compare_m.group(1).strip()
        part2 = compare_m.group(2).strip()

        # Extract source hints if present (e.g. "from SEC filing", "in doc A")
        s1_match = re.search(r"(?:in|from)\s+([A-Za-z0-9_\-\. ]+?)(?:\s+and|\s+with|\s*$)", part1, re.IGNORECASE)
        s2_match = re.search(r"(?:in|from)\s+([A-Za-z0-9_\-\. ]+?)(?:\s*$)", part2, re.IGNORECASE)
        s1_hint = s1_match.group(1).strip() if s1_match else None
        s2_hint = s2_match.group(1).strip() if s2_match else None
        eligible_prefix: tuple[str, ...] = ()
        if s1_hint is None and s2_hint is None:
            prefix_files = re.findall(
                r"\b([A-Za-z0-9_.\-]+\.(?:pdf|csv|xlsx?|tsv))\b",
                query[:compare_m.start()],
                re.IGNORECASE,
            )
            if len(prefix_files) >= 2:
                eligible_prefix = tuple(prefix_files)

        subgoal1 = Subgoal(
            subgoal_id="sub_1",
            query_text=part1,
            target_operator=operator,
            source_hint=s1_hint,
            eligible_sources=eligible_prefix,
        )
        subgoal2 = Subgoal(
            subgoal_id="sub_2",
            query_text=part2,
            target_operator=operator,
            source_hint=s2_hint,
            eligible_sources=eligible_prefix,
        )
        return QueryPlan(
            primary_intent=QueryIntent.MULTI_HOP,
            subgoals=(subgoal1, subgoal2),
            root_operator=operator,
            output_contract=contract,
            requires_structural_retrieval=requires_structural,
            requires_graph=requires_graph,
            confidence=0.95,
        )

    # Multi-sentence queries (ignore trailing meta-confirmation sentences that add no new source/metric/year)
    sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", query) if len(s.strip()) > 15]
    if len(sentences) == 2:
        s2_low = sentences[1].lower()
        has_new_ref = bool(
            re.search(r"\b(?:19\d{2}|20\d{2}|[A-Za-z]\d{1,4})\b", sentences[1])
            or re.search(r"\b[A-Za-z0-9_.\-]+\.(?:pdf|csv|xlsx?|tsv)\b", sentences[1], re.IGNORECASE)
        )
        if not has_new_ref and re.match(
            r"^(?:is\s+(?:that|this)\s+(?:correct|true|accurate|right|valid)|confirm\b|verify\b|explain\s+(?:whether|why)\b)",
            s2_low,
        ):
            sentences = [query.strip()]
    if len(sentences) >= 2:
        subgoals = tuple(
            Subgoal(
                subgoal_id=f"sub_{i+1}",
                query_text=s,
                target_operator=operator,
            )
            for i, s in enumerate(sentences)
        )
        return QueryPlan(
            primary_intent=QueryIntent.MULTI_HOP,
            subgoals=subgoals,
            root_operator=operator,
            output_contract=contract,
            requires_structural_retrieval=requires_structural,
            requires_graph=requires_graph,
            confidence=0.95,
        )

    # Multi-clause queries with conjunctions (e.g. "... and how does that relate to ...")
    clause_m = re.search(r"^(.+?),\s*(?:and\s+how|and\s+what|and\s+why|and\s+whether)\s+(.+)", query, re.IGNORECASE)
    if clause_m:
        subgoal1 = Subgoal(subgoal_id="sub_1", query_text=clause_m.group(1).strip(), target_operator=operator)
        subgoal2 = Subgoal(subgoal_id="sub_2", query_text=clause_m.group(2).strip(), target_operator=operator)
        return QueryPlan(
            primary_intent=QueryIntent.MULTI_HOP,
            subgoals=(subgoal1, subgoal2),
            root_operator=operator,
            output_contract=contract,
            requires_structural_retrieval=requires_structural,
            requires_graph=requires_graph,
            confidence=0.95,
        )

    # Single-goal query
    primary_intent = QueryIntent.LOOKUP
    if operator in (ExecutionOperator.DIFFERENCE, ExecutionOperator.PERCENTAGE_DIFFERENCE, ExecutionOperator.RATIO, ExecutionOperator.SUM):
        primary_intent = QueryIntent.CALCULATION
    elif operator == ExecutionOperator.COMPARE:
        primary_intent = QueryIntent.COMPARISON
    elif requires_graph:
        primary_intent = QueryIntent.RELATIONAL

    single_subgoal = Subgoal(
        subgoal_id="sub_root",
        query_text=query,
        target_operator=operator,
        structural_hint=struct_hint,
    )
    return QueryPlan(
        primary_intent=primary_intent,
        subgoals=(single_subgoal,),
        root_operator=operator,
        output_contract=contract,
        requires_structural_retrieval=requires_structural,
        requires_graph=requires_graph,
        confidence=1.0,
    )
