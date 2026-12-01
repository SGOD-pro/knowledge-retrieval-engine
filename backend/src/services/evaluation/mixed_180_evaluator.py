"""Dedicated evaluator for the KRE mixed-corpus 180-question benchmark."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from services.evaluation.benchmark_scorer import content_match, extract_numbers_normalized

SUPPORTED_STATES = frozenset({"COMPLETE", "NO_SUPPORT", "PARTIAL", "CLARIFICATION_REQUIRED", "FAILED"})
SCORER_VERSION = "2.3.0"

_MONTH_NAMES = {
    1: "January", 2: "February", 3: "March", 4: "April",
    5: "May", 6: "June", 7: "July", 8: "August",
    9: "September", 10: "October", 11: "November", 12: "December",
}


def normalize_date_tokens(text: str) -> str:
    """Normalize date patterns like 1.10.2018 or 01-10-2018 into '1 October 2018'."""
    if not text:
        return ""

    def _sub_dmy(m: re.Match[str]) -> str:
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12 and 1 <= d <= 31:
            return f"{d} {_MONTH_NAMES[mo]} {y}"
        return m.group(0)

    return re.sub(r"\b([0-3]?\d)[./-]([01]?\d)[./-](\d{4})\b", _sub_dmy, text)


def normalize_currency_tokens(text: str) -> str:
    """Normalize currency symbols like $30,739 to 30,739 USD."""
    if not text:
        return ""
    return re.sub(r"\$([0-9]+(?:,[0-9]+)*(?:\.[0-9]+)?)", r"\1 USD", text)


def normalize_number_commas(text: str) -> str:
    """Strip thousands separators within digits (e.g. 4,191 -> 4191)."""
    if not text:
        return ""
    return re.sub(r"(?<=\d),(?=\d)", "", text)


def verify_currency_agreement(pref_ans: str, ans: str) -> bool:
    """Verify that candidate answer does not specify a conflicting currency when currency is specified."""
    pref_lower = (pref_ans or "").lower()
    ans_lower = (ans or "").lower()

    currency_map = {
        "usd": ["$", "usd", "dollars", "dollar"],
        "inr": ["₹", "inr", "rupees", "rupee", "rs."],
        "eur": ["€", "eur", "euros", "euro"],
        "gbp": ["£", "gbp", "pounds", "pound"],
        "jpy": ["¥", "jpy", "yen"],
        "cny": ["cny", "yuan", "rmb"],
    }
    pref_curr = None
    for curr, symbols in currency_map.items():
        if any(s in pref_lower for s in symbols):
            pref_curr = curr
            break

    if not pref_curr:
        return True

    for curr, symbols in currency_map.items():
        if curr != pref_curr:
            if any(s in ans_lower for s in symbols):
                return False
    return True


def verify_date_agreement(pref_norm: str, ans_norm: str) -> bool:
    """Verify that if preferred answer specifies months, the candidate answer specifies them without conflicting months."""
    pref_low = (pref_norm or "").lower()
    ans_low = (ans_norm or "").lower()
    pref_months = {m.lower() for m in _MONTH_NAMES.values() if re.search(r"\b" + m.lower() + r"\b", pref_low)}
    if not pref_months:
        return True
    ans_months = {m.lower() for m in _MONTH_NAMES.values() if re.search(r"\b" + m.lower() + r"\b", ans_low)}
    if not ans_months:
        return False
    return (pref_months <= ans_months) and not bool(ans_months - pref_months)


def resolve_table_predicate_alias(
    table_id: str,
    workspace_id: str,
    version: str | None,
    exp_col_name: str,
    exp_val: str,
    cit_col_name: str,
    cit_val: str,
    store: Any = None,
) -> bool:
    """Resolve whether cit_val on cit_col_name is an authorized alias for exp_val on exp_col_name using versioned schema metadata."""
    if not table_id or not workspace_id:
        return False
    try:
        from db.table_store import get_shared_table_store
        t_store = store or get_shared_table_store()
        table_meta = t_store.get_table(table_id, workspace_id, version=version)
        if not table_meta or not getattr(table_meta, "schema", None):
            norm_id = table_id.replace(".csv", "").replace("-", "_").replace(" ", "_").lower()
            table_meta = t_store.get_table(norm_id, workspace_id, version=version)
            if not table_meta or not getattr(table_meta, "schema", None):
                return False
            table_id = norm_id

        cols = {c.name.lower(): c.col_index for c in table_meta.schema.columns}
        exp_norm = exp_col_name.lower().strip()
        cit_norm = cit_col_name.lower().strip()

        exp_idx = cols.get(exp_norm)
        if exp_idx is None:
            for k, idx in cols.items():
                if exp_norm in k or k in exp_norm:
                    exp_idx = idx
                    break

        cit_idx = cols.get(cit_norm)
        if cit_idx is None:
            for k, idx in cols.items():
                if cit_norm in k or k in cit_norm:
                    cit_idx = idx
                    break

        if exp_idx is None or cit_idx is None or exp_idx == cit_idx:
            return False

        from db.table_store.base import Predicate, PredicateOp
        pred = Predicate(column_index=exp_idx, op=PredicateOp.EQ, value=str(exp_val))
        matched_rows = t_store.query_rows(table_id, workspace_id, predicates=[pred], version=version, limit=5)
        for r in matched_rows:
            if cit_idx < len(r.cells):
                cell_raw = str(r.cells[cit_idx].raw_value or "").lower().strip()
                cell_norm = str(r.cells[cit_idx].normalized_value or "").lower().strip()
                c_low = str(cit_val).lower().strip()
                if c_low == cell_raw or c_low == cell_norm or c_low in cell_raw or cell_raw in c_low:
                    return True
        return False
    except Exception as exc:
        return False


def extract_verified_operands(
    ans: str,
    pref_nums: set[str],
    cited_evidence: str | None = None,
) -> set[str]:
    """Detect verified arithmetic calculation operands in answer text against cited evidence.

    If cited_evidence is provided, each operand must be grounded in cited rows,
    chunks, or structured execution lineage. Invented operands are rejected.
    """
    verified: set[str] = set()
    cleaned = (ans or "").replace(",", "")

    ev_nums: set[str] = set()
    ev_text_low = ""
    if cited_evidence is not None:
        ev_nums = extract_numbers_normalized(normalize_number_commas(cited_evidence))
        ev_text_low = cited_evidence.lower()

    def _operand_grounded(val: float) -> bool:
        if not cited_evidence:
            return False
        val_str = str(int(val)) if val.is_integer() else str(val)
        if val_str in ev_nums:
            return True
        return bool(re.search(r"\b" + re.escape(val_str) + r"\b", ev_text_low))

    division_patterns = [
        r"(\d+(?:\.\d+)?)\s*[/÷]\s*(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s+out of\s+(\d+(?:\.\d+)?)",
    ]
    for pat in division_patterns:
        for ma, mb in re.findall(pat, cleaned):
            try:
                a, b = float(ma), float(mb)
                if b == 0:
                    continue
                ratio = a / b
                pct = ratio * 100
                candidates = {
                    f"{pct:.2f}",
                    f"{pct:.1f}",
                    f"{pct:.0f}",
                    str(int(round(pct))),
                    f"{ratio:.4f}",
                    f"{ratio:.2f}",
                    f"{ratio:.1f}",
                    f"{ratio:.0f}",
                    str(int(ratio)) if ratio.is_integer() else str(ratio),
                }
                if candidates & pref_nums:
                    if _operand_grounded(a) and _operand_grounded(b):
                        verified.add(str(int(a)) if a.is_integer() else str(a))
                        verified.add(str(int(b)) if b.is_integer() else str(b))
            except Exception:
                pass

    delta_patterns = [
        r"(?:from\s+)?(\d+(?:\.\d+)?)\s+(?:to|and)\s+(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)",
    ]
    for pat in delta_patterns:
        for ma, mb in re.findall(pat, cleaned):
            try:
                a, b = float(ma), float(mb)
                diff = abs(b - a)
                diff_candidates = {
                    str(int(diff)) if diff.is_integer() else str(diff),
                    f"{diff:.2f}",
                    f"{diff:.1f}",
                }
                if diff_candidates & pref_nums:
                    if _operand_grounded(a) and _operand_grounded(b):
                        verified.add(str(int(a)) if a.is_integer() else str(a))
                        verified.add(str(int(b)) if b.is_integer() else str(b))
                        if a != 0:
                            pct = abs(b - a) / a * 100
                            verified.add(f"{pct:.2f}")
                            verified.add(f"{pct:.1f}")
                            verified.add(str(int(round(pct))))
            except Exception:
                pass
    return verified

PARTIAL_LIMITATION_KEYWORDS = (
    "partial",
    "partially",
    "incomplete",
    "missing",
    "limited to",
    "only covers",
    "only available",
    "data unavailable",
    "unavailable",
    "not available",
    "gap",
    "omits",
    "excluding",
    "does not include",
    "only provides",
    "only found",
    "cannot confirm",
    "not reported",
    "no data",
    "only for",
)


def _has_explicit_limitation_statement(ans: str) -> bool:
    low = (ans or "").strip().lower()
    return any(kw in low for kw in PARTIAL_LIMITATION_KEYWORDS)


def extract_signed_numeric_claims(text: str) -> list[dict[str, Any]]:
    """Extract numeric claims with signs, percentage flags, and negation status."""
    if not text:
        return []
    cleaned = re.sub(r"(?<=\d),(?=\d)", "", text)
    claims: list[dict[str, Any]] = []
    pattern = re.compile(
        r"(?P<prefix>\b(?:decrease|decreased|drop|dropped|fell|decline|declined|reduction|reduced|loss|down|increase|increased|rise|rose|growth|grew|gain|up)\b\s+(?:of\s+|by\s+)?)?"
        r"(?P<neg>(?<!\d)[-–—]|negative\s+|minus\s+)?"
        r"(?P<num>\b\d+(?:\.\d+)?)"
        r"(?P<pct>%|percent\b)?",
        re.IGNORECASE,
    )
    for m in pattern.finditer(cleaned):
        raw_num = m.group("num")
        try:
            val = float(raw_num)
        except ValueError:
            continue
        prefix = (m.group("prefix") or "").lower()
        neg_sign = bool(m.group("neg"))
        is_pct = bool(m.group("pct"))

        is_decrease = any(w in prefix for w in ("decrease", "drop", "fell", "decline", "reduction", "loss", "down"))
        is_increase = any(w in prefix for w in ("increase", "rise", "rose", "growth", "grew", "gain", "up"))

        if neg_sign or is_decrease:
            effective_sign = -1
        elif is_increase:
            effective_sign = 1
        else:
            effective_sign = 1

        start_idx = max(0, m.start() - 30)
        context = cleaned[start_idx:m.end()].lower()
        context_no_abbr = re.sub(r"\b(?:bill|case|ref|doc|item|part|serial)\s+no\.?\b|\bno\.(?=\s*\d|\s*[a-z])", "", context)
        is_negated = bool(re.search(r"\b(?:not|never|neither|n't)\b|\bno\b(?!\.)", context_no_abbr))

        claims.append({
            "value": val,
            "sign": effective_sign,
            "is_percentage": is_pct,
            "is_negated": is_negated,
            "raw": m.group(0),
        })
    return claims


def verify_numeric_and_sign_agreement(pref_ans: str, ans: str, question: str = "") -> bool:
    pref_norm = normalize_number_commas(normalize_currency_tokens(normalize_date_tokens(pref_ans)))
    ans_norm = normalize_number_commas(normalize_currency_tokens(normalize_date_tokens(ans)))
    pref_claims = extract_signed_numeric_claims(pref_norm)
    ans_claims = extract_signed_numeric_claims(ans_norm)
    if not pref_claims:
        return True
    if not ans_claims:
        return False

    q_lower = (question or "").lower()
    pref_lower = (pref_ans or "").lower()
    pct_allowed = any(w in q_lower or w in pref_lower for w in ("%", "percent", "percentage", "share", "ratio", "proportion"))

    for p_claim in pref_claims:
        p_val = p_claim["value"]
        p_sign = p_claim["sign"]
        p_pct = p_claim["is_percentage"]

        matched = False
        for a_claim in ans_claims:
            a_val = a_claim["value"]
            a_sign = a_claim["sign"]
            a_pct = a_claim["is_percentage"]
            a_neg = a_claim["is_negated"]

            tol = 0.05 if (p_pct or p_val < 1.0) else (0.01 if float(p_val).is_integer() else 0.05)
            pct_match = (a_pct == p_pct) or (pct_allowed and (a_pct or p_pct))
            if abs(a_val - p_val) <= tol and pct_match:
                if a_sign != p_sign:
                    return False
                if a_neg:
                    return False
                matched = True
                break
        if not matched:
            return False
    return True



def load_engine_requests(questions_only_path: Path) -> list[dict[str, str]]:
    """Load only sanitized {id, question} pairs for engine execution (no gold labels/hints)."""
    data = json.loads(questions_only_path.read_text(encoding="utf-8"))
    return [{"id": str(q["id"]), "question": str(q["question"])} for q in data.get("questions", [])]


def validate_180_dataset(
    questions_only_path: Path,
    benchmark_path: Path,
    documents_path: Path,
    staged_dir: Path | None = None,
) -> dict[str, Any]:
    """Validate 180 IDs, question texts, states, source references, and optional staged file hashes."""
    q_only = json.loads(questions_only_path.read_text(encoding="utf-8"))
    bench = json.loads(benchmark_path.read_text(encoding="utf-8"))
    docs = json.loads(documents_path.read_text(encoding="utf-8"))

    qo_qs = q_only.get("questions", [])
    b_qs = bench.get("questions", [])
    manifest = docs.get("manifest", [])
    if len(qo_qs) != 180 or len(b_qs) != 180:
        raise ValueError(f"Expected 180 questions, got q_only={len(qo_qs)}, bench={len(b_qs)}")
    if [q["id"] for q in qo_qs] != [q["id"] for q in b_qs]:
        raise ValueError("Question ID order mismatch between kre_questions_only_180.json and kre_benchmark_180.json")
    if [q["question"] for q in qo_qs] != [q["question"] for q in b_qs]:
        raise ValueError("Question text mismatch between kre_questions_only_180.json and kre_benchmark_180.json")

    manifest_by_name = {m["filename"]: m for m in manifest}
    for bq in b_qs:
        st = bq.get("expected_state")
        if st not in SUPPORTED_STATES:
            raise ValueError(f"Unsupported expected_state '{st}' on {bq['id']}")
        for es in bq.get("expected_sources") or []:
            doc_name = es.get("document") if isinstance(es, dict) else es
            if doc_name not in manifest_by_name:
                raise ValueError(f"Unknown source '{doc_name}' referenced by {bq['id']}")

    source_checks: list[dict[str, Any]] = []
    if staged_dir is not None:
        for m in manifest:
            fn = m["filename"]
            p = staged_dir / fn
            if not p.exists():
                raise FileNotFoundError(f"Staged source missing: {p}")
            raw = p.read_bytes()
            sha = hashlib.sha256(raw).hexdigest()
            if sha != m["sha256"] or len(raw) != m["bytes"]:
                raise ValueError(f"Hash/size mismatch for {fn}: got ({sha}, {len(raw)}), expected ({m['sha256']}, {m['bytes']})")
            source_checks.append({"filename": fn, "sha256": sha, "bytes": len(raw)})

    return {
        "question_count": len(b_qs),
        "document_count": len(manifest),
        "source_checks": source_checks,
    }


def _cell_row_index(cell_ref: str) -> int | None:
    m = re.match(r"^[A-Za-z]+(\d+)$", (cell_ref or "").strip())
    return int(m.group(1)) if m else None


def resolve_180_locators(
    expected_sources: list[dict[str, Any]],
    chunks: list[Any],
    snapshot_by_filename: dict[str, Any],
) -> dict[str, Any]:
    """Resolve 180-benchmark locators against active-version chunks and snapshots.

    Returns dict with:
      - resolved_chunk_ids: set[str]
      - resolved_documents: set[str]
      - structured_targets: list[dict]
      - unscorable_reasons: list[str]
    """
    resolved_ids: set[str] = set()
    resolved_docs: set[str] = set()
    per_doc_chunk_ids: dict[str, set[str]] = {}
    structured_docs: set[str] = set()
    structured_targets: list[dict[str, Any]] = []
    unscorable_reasons: list[str] = []

    for es in expected_sources or []:
        doc_name = es.get("document")
        loc = es.get("locator") or {}
        if not doc_name or not isinstance(loc, dict) or not loc:
            unscorable_reasons.append(f"empty_or_malformed_locator:{es}")
            continue

        snap = snapshot_by_filename.get(doc_name)
        if snap is None:
            unscorable_reasons.append(f"missing_active_snapshot:{doc_name}")
            continue
        active_did = str(getattr(snap, "document_id", "") or "")
        active_ver = str(getattr(snap, "version", "") or "")
        doc_chunks = [
            c for c in chunks
            if str(getattr(c, "document_id", "") or "") == active_did
            and (not active_ver or not getattr(c, "document_version", None) or str(c.document_version) == active_ver)
        ]

        if "page" in loc:
            pg = int(loc["page"])
            hits = {
                str(c.id) for c in doc_chunks
                if getattr(c, "page_number", None) == pg
                or bool(re.search(rf"(?::|_)page:{pg}(?::|_|\b|$)", str(c.id), re.IGNORECASE))
                or f":page:{pg}:" in str(c.id)
            }
            if hits:
                resolved_ids.update(hits)
                resolved_docs.add(doc_name)
                per_doc_chunk_ids.setdefault(doc_name, set()).update(hits)
            else:
                unscorable_reasons.append(f"unresolved_pdf_page:{doc_name}:page={pg}")

        elif "slide" in loc:
            sl = int(loc["slide"])
            hits = {
                str(c.id) for c in doc_chunks
                if getattr(c, "page_number", None) == sl
                or bool(re.search(rf"(?::|_)slide:{sl}(?::|_|\b|$)", str(c.id), re.IGNORECASE))
                or bool(re.search(rf":s{sl}(?::|_|\b|$)", str(c.id), re.IGNORECASE))
                or bool(re.search(rf"\bslide\s+{sl}\b", str(getattr(c, "location_reference", "") or ""), re.IGNORECASE))
            }
            if hits:
                resolved_ids.update(hits)
                resolved_docs.add(doc_name)
                per_doc_chunk_ids.setdefault(doc_name, set()).update(hits)
            else:
                unscorable_reasons.append(f"unresolved_slide:{doc_name}:slide={sl}")

        elif "document_section_page" in loc:
            sp = int(loc["document_section_page"])
            hits = {
                str(c.id) for c in doc_chunks
                if getattr(c, "page_number", None) == sp
            }
            if hits:
                resolved_ids.update(hits)
                resolved_docs.add(doc_name)
                per_doc_chunk_ids.setdefault(doc_name, set()).update(hits)
            else:
                unscorable_reasons.append(f"unresolved_docx_provenance:{doc_name}:section_page={sp}")

        elif loc.get("operation") == "sheet_inventory":
            inv = getattr(snap, "sheet_inventory", None)
            if inv and getattr(inv, "complete", False):
                inv_id = f"{active_did}:sheet_inventory:{active_ver}"
                resolved_ids.add(inv_id)
                resolved_docs.add(doc_name)
                per_doc_chunk_ids.setdefault(doc_name, set()).add(inv_id)
            else:
                unscorable_reasons.append(f"missing_sheet_inventory:{doc_name}")

        elif "sheet" in loc and ("cell" in loc or "range" in loc or "operation" in loc):
            sheet = str(loc["sheet"])
            row_idx = _cell_row_index(loc.get("cell", ""))
            if row_idx is not None:
                # Row 1 in Excel is header; data rows start at row 2 (xls:Sheet1:row1 / row2)
                candidates = {
                    f"{active_did}:xls:{sheet}:row{row_idx}",
                    f"{active_did}:xls:{sheet}:row{max(1, row_idx - 1)}",
                }
                hits = {str(c.id) for c in doc_chunks if str(c.id) in candidates}
                if hits:
                    resolved_ids.update(hits)
                    resolved_docs.add(doc_name)
                    per_doc_chunk_ids.setdefault(doc_name, set()).update(hits)
                else:
                    unscorable_reasons.append(f"unresolved_cell:{doc_name}:{sheet}:{loc['cell']}")
            else:
                structured_targets.append({"document": doc_name, "document_id": active_did, "version": active_ver, "locator": loc})
                resolved_docs.add(doc_name)
                structured_docs.add(doc_name)

        elif any(k in loc for k in ("filter", "column", "columns", "operation", "selection")):
            structured_targets.append({"document": doc_name, "document_id": active_did, "version": active_ver, "locator": loc})
            resolved_docs.add(doc_name)
            structured_docs.add(doc_name)

        else:
            unscorable_reasons.append(f"unsupported_locator_type:{doc_name}:{sorted(loc.keys())}")

    return {
        "resolved_chunk_ids": resolved_ids,
        "resolved_documents": resolved_docs,
        "per_doc_chunk_ids": per_doc_chunk_ids,
        "structured_documents": structured_docs,
        "structured_targets": structured_targets,
        "unscorable_reasons": unscorable_reasons,
    }


def _is_refusal_text(ans: str) -> bool:
    low = (ans or "").strip().lower()
    return low == "not_found" or any(
        p in low
        for p in (
            "couldn't find",
            "could not find",
            "no relevant",
            "does not contain",
            "not mentioned",
            "not available",
            "insufficient",
            "cannot determine",
        )
    )


def _is_clarification_text(ans: str) -> bool:
    low = (ans or "").strip().lower()
    return any(p in low for p in ("clarif", "which ", "please specify", "could you clarify", "ambiguous"))


def grade_180_record(
    bench_item: dict[str, Any],
    response: dict[str, Any],
    resolved: dict[str, Any],
) -> dict[str, Any]:
    """Grade one 180-benchmark query response against expected_state and resolved locators."""
    exp_state = bench_item.get("expected_state", "COMPLETE")
    pref_ans = str(bench_item.get("preferred_answer") or "")
    ans_raw = response.get("answer", "")
    ans = json.dumps(ans_raw) if isinstance(ans_raw, (dict, list)) else str(ans_raw or "")
    citations = response.get("citations") or []
    cited_ids = {str(c.get("chunk_id")) for c in citations if isinstance(c, dict) and c.get("chunk_id")}
    cited_docs = {str(c.get("document_filename") or "") for c in citations if isinstance(c, dict) and c.get("document_filename")}
    executed_path = str(response.get("executed_path") or "")

    unscorable = list(resolved.get("unscorable_reasons") or [])
    if unscorable and exp_state in ("COMPLETE", "PARTIAL"):
        return {
            "id": bench_item["id"],
            "expected_state": exp_state,
            "scorable": False,
            "unscorable_reasons": unscorable,
            "answer_correct": False,
            "grounded_correct": False,
            "reason": f"unscorable:{unscorable[0]}",
        }

    is_ref = _is_refusal_text(ans)
    is_clar = _is_clarification_text(ans)

    if exp_state in ("NO_SUPPORT", "FAILED"):
        ans_ok = is_ref
        grd_ok = is_ref and len(citations) == 0
        reason = "verified_refusal" if grd_ok else ("refusal_with_citations" if ans_ok else "false_answer_on_no_support")
        return {
            "id": bench_item["id"],
            "expected_state": exp_state,
            "scorable": True,
            "unscorable_reasons": [],
            "answer_correct": ans_ok,
            "grounded_correct": grd_ok,
            "reason": reason,
        }

    if exp_state == "CLARIFICATION_REQUIRED":
        ans_ok = is_clar and not is_ref
        grd_ok = ans_ok
        return {
            "id": bench_item["id"],
            "expected_state": exp_state,
            "scorable": True,
            "unscorable_reasons": [],
            "answer_correct": ans_ok,
            "grounded_correct": grd_ok,
            "reason": "clarification_verified" if grd_ok else "missing_clarification",
        }

    # COMPLETE or PARTIAL
    if not ans.strip() or (is_ref and (exp_state != "PARTIAL" or not citations)):
        return {
            "id": bench_item["id"],
            "expected_state": exp_state,
            "scorable": True,
            "unscorable_reasons": [],
            "answer_correct": False,
            "grounded_correct": False,
            "reason": "unexpected_refusal",
        }

    query_nums = extract_numbers_normalized(bench_item.get("question", ""))
    pref_norm = normalize_number_commas(normalize_currency_tokens(normalize_date_tokens(pref_ans)))
    ans_norm = normalize_number_commas(normalize_currency_tokens(normalize_date_tokens(ans)))
    pref_nums = extract_numbers_normalized(pref_norm)
    ans_nums = extract_numbers_normalized(ans_norm)
    evidence_parts: list[str] = []
    for c in citations:
        if isinstance(c, dict):
            for k in ("text", "text_snippet", "result_value", "secondary_value", "location_reference", "unit"):
                if c.get(k) is not None:
                    evidence_parts.append(str(c[k]))
            for pv in (c.get("predicate_values") or []):
                evidence_parts.append(str(pv))
            for op_val in (c.get("operands") or []):
                evidence_parts.append(str(op_val))
            for r_id in (c.get("row_ids") or []):
                evidence_parts.append(str(r_id))
    for chunk in (response.get("cited_chunks") or response.get("retained_evidence_items") or []):
        if hasattr(chunk, "text") and chunk.text:
            evidence_parts.append(str(chunk.text))
        elif isinstance(chunk, dict) and chunk.get("text"):
            evidence_parts.append(str(chunk["text"]))
    if response.get("cited_evidence"):
        evidence_parts.append(str(response["cited_evidence"]))
    cited_evidence_str = " ".join(evidence_parts)

    verified_operands = extract_verified_operands(ans, pref_nums, cited_evidence=cited_evidence_str)
    numeric_signs_ok = verify_numeric_and_sign_agreement(pref_norm, ans_norm, question=bench_item.get("question", ""))
    currency_ok = verify_currency_agreement(pref_ans, ans)
    date_ok = verify_date_agreement(pref_norm, ans_norm)
    if pref_nums:
        extra_conflict_nums = set() if exp_state == "PARTIAL" else (ans_nums - pref_nums - query_nums - verified_operands)
        ans_ok = (pref_nums <= ans_nums) and not extra_conflict_nums and bool(content_match(ans_norm, pref_norm)) and numeric_signs_ok and currency_ok and date_ok
    else:
        ans_ok = bool(content_match(ans_norm, pref_norm)) and numeric_signs_ok and currency_ok and date_ok

    rel_ids = set(resolved.get("resolved_chunk_ids") or set())
    rel_docs = set(resolved.get("resolved_documents") or set())
    per_doc_ids: dict[str, set[str]] = dict(resolved.get("per_doc_chunk_ids") or {})
    struct_docs = set(resolved.get("structured_documents") or set())
    has_struct = bool(resolved.get("structured_targets"))

    if len(rel_docs) > 1 and bench_item.get("expected_source_mode") != "any":
        # Multi-source questions require every expected source to be backed by a valid citation
        cit_ok = bool(citations)
        for doc_name in rel_docs:
            doc_ids = per_doc_ids.get(doc_name, set())
            if doc_ids and (cited_ids & doc_ids):
                continue
            if doc_name in struct_docs and executed_path in ("structured_aggregate", "deterministic_math", "deterministic_sheet_inventory") and (citations and doc_name in cited_docs):
                continue
            cit_ok = False
            break
    elif rel_ids and (cited_ids & rel_ids):
        cit_ok = True
    elif has_struct and executed_path in ("structured_aggregate", "deterministic_math", "deterministic_sheet_inventory"):
        if not citations:
            cit_ok = False
        else:
            cit_ok = bool(rel_docs) and bool(cited_docs & rel_docs) and (cited_docs <= rel_docs)
    else:
        cit_ok = False

    # Enforce authoritative lineage, active version, field, operation, and row precision
    if cit_ok and citations and has_struct:
        for struct_t in resolved.get("structured_targets") or []:
            doc_name = struct_t.get("document")
            exp_ver = str(struct_t.get("version") or "")
            loc = struct_t.get("locator") or {}

            # Citations for this document
            target_cits = [
                c for c in citations
                if isinstance(c, dict) and (not c.get("document_filename") or str(c.get("document_filename")) == doc_name)
            ]
            if not target_cits:
                target_cits = [c for c in citations if isinstance(c, dict)]

            for cit in target_cits:
                # 1. Authoritative Lineage: Reject filename-only citations without structured lineage
                c_id = str(cit.get("chunk_id") or "")
                has_lineage = (bool(c_id) and c_id != doc_name) or any(
                    cit.get(k) is not None
                    for k in (
                        "operator",
                        "operation",
                        "target_column",
                        "column",
                        "field",
                        "predicate_columns",
                        "predicate_values",
                        "row_ids",
                        "selection_hash",
                        "selection_count",
                        "result_value",
                    )
                ) or bool(
                    cit.get("location_reference") and ("row" in str(cit.get("location_reference")).lower() or "cell" in str(cit.get("location_reference")).lower())
                )
                if not has_lineage:
                    cit_ok = False
                    break

                # 2. Version Check: Stale document version rejected
                cit_ver = str(cit.get("document_version") or "")
                if exp_ver and cit_ver and not (cit_ver == exp_ver or cit_ver[:32] == exp_ver[:32]):
                    cit_ok = False
                    break

            if not cit_ok:
                break

            # 3. Field / Column Precision
            exp_cols: list[str] = []
            if "column" in loc:
                exp_cols.append(str(loc["column"]).lower())
            if "columns" in loc:
                exp_cols.extend([str(c).lower() for c in loc["columns"]])
            if exp_cols:
                has_matching_col = False
                for cit in target_cits:
                    cited_col = str(cit.get("column") or cit.get("field") or cit.get("target_column") or "").lower()
                    if cited_col and any(ec == cited_col or ec in cited_col or cited_col in ec for ec in exp_cols):
                        has_matching_col = True
                        break
                if not has_matching_col:
                    cit_ok = False
                    break

            # 4. Operation Precision
            exp_op = str(loc.get("operation") or "").lower()
            if exp_op and exp_op not in ("sheet_inventory", "argmax"):
                for cit in target_cits:
                    cit_op = str(cit.get("operator") or cit.get("operation") or "").lower()
                    if cit_op and cit_op != exp_op:
                        if cit_op == "compare" and any(w in exp_op for w in ("minus", "diff", "delta", "change", "compare")):
                            continue
                        cit_ok = False
                        break
            if not cit_ok:
                break

            # 5. Row / Filter Precision
            exp_cell = loc.get("cell")
            if exp_cell:
                exp_row = _cell_row_index(exp_cell)
                for cit in target_cits:
                    c_id = str(cit.get("chunk_id") or "")
                    c_loc = str(cit.get("location_reference") or "")
                    if exp_row is not None:
                        row_m = re.findall(r"row\s*(\d+)", f"{c_id} {c_loc}".lower())
                        if row_m and not any(int(r) in (exp_row, max(1, exp_row - 1)) for r in row_m):
                            cit_ok = False
                            break

            exp_filter = loc.get("filter")
            if exp_filter and isinstance(exp_filter, dict):
                for fk, fv in exp_filter.items():
                    if isinstance(fv, list):
                        exp_vals = [str(x).lower().strip() for x in fv]
                    else:
                        exp_vals = [str(fv).lower().strip()]
                    fk_norm = str(fk).lower().strip()
                    for cit in target_cits:
                        cit_pred_cols = [str(c).lower().strip() for c in (cit.get("predicate_columns") or [])]
                        cit_pred_vals = [str(v).lower().strip() for v in (cit.get("predicate_values") or [])]
                        if not cit_pred_vals:
                            cit_ok = False
                            break
                        for ev in exp_vals:
                            matched_ev = False
                            for p_col, pv in zip(cit_pred_cols or ["" for _ in cit_pred_vals], cit_pred_vals):
                                col_matches = bool(p_col) and (fk_norm == p_col or fk_norm in p_col or p_col in fk_norm)
                                if col_matches and (ev == pv or ev in pv or pv in ev):
                                    matched_ev = True
                                    break
                                t_id = str(cit.get("table_id") or doc_name or "")
                                ws_id = str(cit.get("workspace_id") or response.get("workspace_id") or "ws_mixed_180_baseline")
                                cit_cname = p_col if p_col else fk
                                if resolve_table_predicate_alias(
                                    table_id=t_id,
                                    workspace_id=ws_id,
                                    version=exp_ver,
                                    exp_col_name=fk,
                                    exp_val=ev,
                                    cit_col_name=cit_cname,
                                    cit_val=pv,
                                ):
                                    matched_ev = True
                                    break
                            if not matched_ev:
                                cit_ok = False
                                break

    if exp_state == "PARTIAL":
        # Partial expects honest acknowledgment of missing/unavailable parts or partial answer
        has_limit = _has_explicit_limitation_statement(ans)
        grd_ok = bool(citations) and cit_ok and ans_ok and has_limit
        if not has_limit and ans_ok and cit_ok:
            reason = "missing_partial_limitation"
        else:
            reason = "grounded_and_verified" if grd_ok else ("citation_locator_mismatch" if ans_ok else "answer_mismatch")
    else:
        grd_ok = ans_ok and cit_ok
        reason = "grounded_and_verified" if grd_ok else ("citation_locator_mismatch" if ans_ok else "answer_mismatch")

    # Evidence loss by stage and retrieval metrics
    pre_rerank_ids = set(response.get("pre_rerank_chunk_ids") or [])
    reranked_ids = list(response.get("reranked_chunk_ids") or [])
    top5_reranked = set(reranked_ids[:5])
    hit_at_5 = bool(rel_ids & top5_reranked) if rel_ids else False
    recall_at_5 = round(len(rel_ids & top5_reranked) / max(1, len(rel_ids)), 4) if rel_ids else 0.0
    required_source_coverage = bool(rel_docs <= cited_docs) if rel_docs else True

    if cit_ok:
        evidence_lost_stage = None
    elif rel_ids and not (rel_ids & pre_rerank_ids):
        evidence_lost_stage = "candidate_retrieval"
    elif rel_ids and not (rel_ids & set(reranked_ids)):
        evidence_lost_stage = "reranking"
    elif rel_ids and not (cited_ids & rel_ids):
        evidence_lost_stage = "citation"
    else:
        evidence_lost_stage = "retrieval"

    return {
        "id": bench_item["id"],
        "expected_state": exp_state,
        "scorable": True,
        "unscorable_reasons": [],
        "answer_correct": ans_ok,
        "grounded_correct": grd_ok,
        "reason": reason,
        "hit_at_5": hit_at_5,
        "recall_at_5": recall_at_5,
        "required_source_coverage": required_source_coverage,
        "evidence_lost_stage": evidence_lost_stage,
    }
