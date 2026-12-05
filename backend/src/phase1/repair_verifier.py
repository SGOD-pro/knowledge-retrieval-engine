"""Independent source-only verification and deterministic table recovery."""

from collections.abc import Callable
import re

from phase1.positional_formula import extracted_equations, proposal_equations
from phase1.publication_tables import markdown_tables
from phase1.repair_models import RepairPatch

__all__ = [
    "verify_source_patch",
]

_NUMBER_TOKEN = re.compile(r"\b\d+(?:\.\d+)?\b")
_FORMULA_OPS = re.compile(r"(?:\\(?:sum|prod|frac|sqrt|le|ge|neq|approx|times|cdot)|[+\-*/=^_<>])")
_WORD_TOKEN = re.compile(r"[A-Za-z0-9]{2,}")


def _extract_table_cells(replacement: str) -> list[str] | None:
    lines = replacement.splitlines()
    active = dict(enumerate(lines))
    tables = markdown_tables(lines, active)
    if len(tables) != 1:
        return None
    table = tables[0]
    cells: list[str] = []
    for h in table.headers:
        if isinstance(h, list):
            cells.extend(str(c.get("text", "")).strip() for c in h if isinstance(c, dict))
        elif isinstance(h, dict):
            cells.append(str(h.get("text", "")).strip())
        else:
            cells.append(str(h).strip())
    for row in table.rows:
        for cell in row:
            val = cell.get("text", "") if isinstance(cell, dict) else str(cell)
            cells.append(str(val).strip())
    return [c for c in cells if c]


def verify_source_patch(
    patch: RepairPatch,
    original: str,
    *,
    expected_target_id: str,
    expected_workspace_id: str,
    expected_source_version: str,
    independent_source_text: str = "",
    custom_verifier: Callable[[RepairPatch, str], bool] | None = None,
) -> tuple[bool, str | None]:
    """Verify scope, source version, format, and source-only grounding (ignoring model evidence_text)."""
    if patch.target_id != expected_target_id:
        return False, "target_id_mismatch"
    if patch.workspace_id != expected_workspace_id or patch.source_version != expected_source_version:
        return False, "scope_or_version_mismatch"
    if not patch.replacement.strip():
        return False, "empty_replacement"

    if custom_verifier is not None and not custom_verifier(patch, original):
        return False, "custom_verifier_rejected"

    # Never trust model-supplied evidence_text; ground strictly against original + independent PDF text.
    source_pool = original if (patch.kind == "table" and original.strip()) else f"{original}\n{independent_source_text}".strip()
    source_nums = set(_NUMBER_TOKEN.findall(source_pool))
    num_target = " ".join(_extract_table_cells(patch.replacement) or ()) if patch.kind == "table" else patch.replacement
    new_nums = set(_NUMBER_TOKEN.findall(num_target))
    if patch.kind != "missing_page":
        for num in new_nums:
            if num not in source_nums and num not in source_pool:
                return False, "ungrounded_numeric_value"

    if patch.kind == "formula" and original.strip():
        equations = extracted_equations(original)
        if equations and proposal_equations(patch.replacement) == equations:
            return True, None
        # Verify key formula symbols/operators appear in the same relative order (reject rearranged terms).
        orig_seq = re.findall(r"PE|sin|cos|softmax|Concat|LayerNorm|FFN", original)
        rep_seq = re.findall(r"PE|sin|cos|softmax|Concat|LayerNorm|FFN", patch.replacement)
        it = iter(rep_seq)
        if orig_seq and not all(tok in it for tok in orig_seq):
            return False, "formula_order_mismatch"
        orig_ops = _FORMULA_OPS.findall(original)
        rep_ops = _FORMULA_OPS.findall(patch.replacement)
        if orig_ops:
            op_it = iter(rep_ops)
            if not all(op in op_it for op in orig_ops):
                return False, "formula_operator_mismatch"
        if equations:
            return False, "formula_structure_mismatch"

    if patch.kind == "table":
        cells = _extract_table_cells(patch.replacement)
        if not cells:
            return False, "invalid_table_format"
        if source_pool.strip():
            norm_pool = re.sub(r"\s+", "", source_pool)
            pos = 0
            for cell in cells:
                norm_cell = re.sub(r"\s+", "", cell)
                if not norm_cell:
                    continue
                found = norm_pool.find(norm_cell, pos)
                if found == -1:
                    found = norm_pool.find(norm_cell)
                if found == -1:
                    return False, "ungrounded_table_cell"
                pos = found + len(norm_cell)

    if patch.kind == "paragraph" and original.strip():
        orig_words = [w.lower() for w in _WORD_TOKEN.findall(original)]
        rep_words = [w.lower() for w in _WORD_TOKEN.findall(patch.replacement)]
        it = iter(rep_words)
        if orig_words and not all(w in it for w in orig_words):
            return False, "paragraph_content_loss"

    if patch.kind in ("heading", "formula", "key_value") and original.strip():
        orig_tokens = {t.lower() for t in _WORD_TOKEN.findall(original)}
        rep_tokens = {t.lower() for t in _WORD_TOKEN.findall(patch.replacement)}
        if orig_tokens and not (orig_tokens & rep_tokens):
            return False, "ungrounded_text_rewrite"

    return True, None
