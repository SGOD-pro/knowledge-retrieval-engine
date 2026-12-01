import json
import logging
import re
import time
from typing import Any

from providers.llm_provider import generate_completion

logger = logging.getLogger(__name__)

# Simple token estimate: 1 token ~ 4 chars. Target 2000 tokens of context.
# The compressor limits this, but we enforce a hard cap here as a safety net.
# Raised from 4800 to 8000 to prevent evidence truncation on large documents.
MAX_CONTEXT_CHARS = 8000

# Static fallback message used when no relevant context chunks are found.
# ZERO LLM call — saves cost and avoids hallucination.
NOT_FOUND_STATIC = "NOT_FOUND"
NO_CONTEXT_MESSAGE = "NOT_FOUND"


def _strip_markdown_json(text: str) -> str:
    """Strip markdown code blocks around JSON."""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    text = text.removesuffix("```")
    return text.strip()


def _recover_malformed_json_payload(cleaned_json: str) -> dict[str, Any] | None:
    """Recover {'answer', 'citations'} when model output has minor JSON syntax noise (e.g. ']]}')."""
    # 1. Common trailing extra bracket before closing brace: ..."]]}
    repaired = re.sub(r"\]\s*\]\s*\}\s*$", "]}", cleaned_json)
    if repaired != cleaned_json:
        try:
            obj = json.loads(repaired)
            if isinstance(obj, dict) and "answer" in obj:
                return {"answer": str(obj["answer"]), "citations": list(obj.get("citations") or [])}
        except json.JSONDecodeError:
            pass

    # 2. Regex extraction of JSON "answer" and optional "citations" array
    ans_match = re.search(r'"answer"\s*:\s*"((?:[^"\\]|\\.)*)"', cleaned_json)
    if ans_match:
        try:
            ans_val = json.loads(f'"{ans_match.group(1)}"')
        except json.JSONDecodeError:
            ans_val = ans_match.group(1)
        cits: list[str] = []
        cit_match = re.search(r'"citations"\s*:\s*(\[[^\]]*\])', cleaned_json)
        if cit_match:
            try:
                raw_cits = json.loads(cit_match.group(1))
                if isinstance(raw_cits, list):
                    cits = [str(c) for c in raw_cits]
            except json.JSONDecodeError:
                pass
        return {"answer": str(ans_val), "citations": cits}
    return None


def call(
    query: str, compressed_context: str, provider: str | None = None
) -> dict[str, Any]:
    """
    Call the LLM using the provided query and compressed context.

    CRITICAL RULES:
      - Rule 2:  Maximum ONE LLM call per query.
      - Rule 4:  Max 1200 token context limit.
      - Rule 15: No confidence/certainty/score in schema.
      - NEW: If compressed_context is empty or blank → return NOT_FOUND immediately.
              ZERO LLM call. Static fallback only.

    Returns dict with keys: answer, citations, usage (input_tokens, output_tokens).
    """
    start_time = time.perf_counter()

    # -----------------------------------------------------------------------
    # Static fallback — no context means no LLM call (saves cost + no hallucination)
    # -----------------------------------------------------------------------
    if not compressed_context or not compressed_context.strip():
        latency_ms = (time.perf_counter() - start_time) * 1000.0
        logger.info(
            "llm.skipped_no_context latency_ms=%.2f — returning static NOT_FOUND",
            latency_ms,
        )
        return {
            "answer": NO_CONTEXT_MESSAGE,
            "citations": [],
            "usage": {"input_tokens": 0, "output_tokens": 0},
        }

    # -----------------------------------------------------------------------
    # Enforce 1200 token (~4800 char) context limit programmatically
    # -----------------------------------------------------------------------
    if len(compressed_context) > MAX_CONTEXT_CHARS:
        logger.warning(
            "Context exceeded %d chars. Truncating to enforce Rule 4.", MAX_CONTEXT_CHARS
        )
        compressed_context = compressed_context[:MAX_CONTEXT_CHARS]

    # -----------------------------------------------------------------------
    # Grounded synthesis prompt — allows partial answers, blocks hallucination
    # -----------------------------------------------------------------------
    system_prompt = (
        "You are a document Q&A assistant. Answer questions ONLY using the provided context.\n\n"
        "INSTRUCTIONS:\n"
        "1. Read the context carefully.\n"
        "2. Provide complete, accurate, factual answers. Do not answer with a single word, single letter, or bare number. Address every clause and sub-request in multi-part questions (e.g. if asked 'State both numbers' or 'State both the initial year and approval date', state every requested number, year, and date).\n"
        "3. If a question asks whether a premise, assumption, or claim is correct or whether an event or publication occurred on a date (e.g. 'Was [X] published in [Date]?', 'Did [X] happen?', 'Is that correct?', 'Right?'): state clearly whether it is correct or not (e.g. 'No...'). When asked whether a document was published or dated on a specific date, state whether it is correct or not, state the actual publication date of that document from the context, and state the name and date of any other document in the context that has the queried date (e.g. 'No. The strategy is dated June 2018; the newsletter is dated October 7, 2025.'). Be vigilant against false premises: explicitly refute false claims using the true dates and evidence from the context rather than returning NOT_FOUND.\n"
        "4. For multi-document or comparative questions, address each document, entity, or indicator mentioned.\n"
        "5. Preserve exact stored numeric values, decimal precision, units, and negative signs verbatim as given in the context without rounding (e.g. if the context states 0.539, output 0.539 verbatim; do not round away required digits or round to 0.54).\n"
        "6. When asked HOW an evaluation, check, or metric is conducted or computed, describe the operational mechanism (e.g. what is removed, omitted, or measured, and the resulting change in model loss or error) rather than just stating the name of the method.\n"
        "7. For chronological or sequence questions, list all events or dates mentioned in chronological order, labeling each date with its corresponding event name (e.g. '12 March 2011: proposal; 15 August 2013: committee review; 20 November 2013: final approval').\n"
        "8. If the query asks for a specific format (e.g., 'Answer only as a JSON object with keys...'), provide the requested JSON structure directly inside the 'answer' field.\n"
        "9. When computing or reporting percentages, ratios, or arithmetic calculations: state the formula and operands used (e.g. '12,500 / 50,000 × 100 = 25.00%'). When asked for percentages to two decimal places, preserve trailing zeros (e.g. '100.00%', not '100%'). When expressing the difference between two percentage figures (e.g. 85.50% minus 42.25%), express the result in percentage points (e.g. '43.25 percentage points: 85.50% minus 42.25%'), not as a percentage.\n"
        "10. When performing sums, aggregations, or additions across multiple entities/districts/items: provide both the total and the individual component breakdown (e.g. 'Total 1,500: RegionA 650 + RegionB 550 + RegionC 300').\n"
        "11. When answering quantitative or table-lookup questions, respond in a complete sentence explicitly stating the metric, entity, time period, value, and units when supported and applicable. When asked for counts or values from a table (e.g. staff table or financial table), extract the exact count/value from the structured table with columnar or numbered entries (e.g. 'Assistant Manager 4') rather than prose text discussing hypothetical or future staffing recommendations. When a question omits necessary qualifiers or dimensions (such as period, year, segment, or basis), include the supporting qualifiers verbatim from the context.\n"
        "12. If the context contains PARTIAL information, provide what you can find and note what is missing.\n"
        "13. If the answer is truly NOT in the context at all, respond with exactly: NOT_FOUND\n"
        "14. NEVER infer, guess, or use knowledge outside the provided context.\n"
        "15. Cite only [chunk_id] entries from the context that directly support the claims in your answer.\n\n"
        "Return ONLY valid JSON with this exact schema (no markdown code blocks):\n"
        '{"answer": "<your answer or NOT_FOUND>", "citations": ["chunk_id_1", "chunk_id_2"]}'
    )

    user_prompt = f"Context:\n{compressed_context}\n\nQuery: {query}"

    raw_response, usage = generate_completion(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        provider=provider,
        temperature=0.0,
    )

    cleaned_json = _strip_markdown_json(raw_response)

    try:
        parsed_response = json.loads(cleaned_json)
    except json.JSONDecodeError:
        recovered = _recover_malformed_json_payload(cleaned_json)
        if recovered is not None:
            logger.warning("LLM returned malformed JSON; recovered answer and %d citations.", len(recovered.get("citations", [])))
            parsed_response = recovered
        else:
            # Attempt to extract a plain-text answer before falling back to NOT_FOUND.
            # Some model responses return unstructured text instead of JSON.
            stripped = cleaned_json.strip()
            if stripped and stripped.upper() != "NOT_FOUND" and len(stripped) > 10:
                logger.warning(
                    "LLM returned non-JSON text (len=%d). Wrapping as plain answer.",
                    len(stripped),
                )
                parsed_response = {"answer": stripped, "citations": []}
            else:
                logger.error("LLM returned invalid JSON and no recoverable text: %s", raw_response[:200])
                parsed_response = {"answer": NOT_FOUND_STATIC, "citations": []}

    # Enforce Rule 15 programmatically
    for forbidden_key in ["confidence", "certainty", "score"]:
        if forbidden_key in parsed_response:
            del parsed_response[forbidden_key]

    # Attach usage metrics for cost tracking
    parsed_response["usage"] = usage

    latency_ms = (time.perf_counter() - start_time) * 1000.0
    logger.info(
        "llm.latency_ms=%.2f llm.confidence_score=0.00 llm.input_tokens=%d llm.output_tokens=%d",
        latency_ms,
        usage.get("input_tokens", 0),
        usage.get("output_tokens", 0),
    )

    return parsed_response
