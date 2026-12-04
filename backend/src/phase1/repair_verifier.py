"""Independent source-only verification and deterministic table recovery."""

from collections.abc import Callable
import re

from phase1.positional_formula import extracted_equations, proposal_equations
from phase1.repair_models import RepairPatch

__all__ = [
    "verify_source_patch",
]

_NUMBER_TOKEN = re.compile(r"\b\d+(?:\.\d+)?\b")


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
    new_nums = set(_NUMBER_TOKEN.findall(patch.replacement))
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
        if equations:
            return False, "formula_structure_mismatch"

    if patch.kind == "table":
        lines = [ln.strip() for ln in patch.replacement.splitlines() if ln.strip()]
        has_pipe = any(ln.startswith("|") and "|" in ln[1:] for ln in lines)
        has_sep = any(re.fullmatch(r"\|[\s:\-|]+\|", ln) for ln in lines)
        if not (has_pipe and has_sep):
            return False, "invalid_table_format"

    if patch.kind in ("heading", "formula", "key_value") and original.strip():
        orig_tokens = {t.lower() for t in re.findall(r"[A-Za-z0-9]{2,}", original)}
        rep_tokens = {t.lower() for t in re.findall(r"[A-Za-z0-9]{2,}", patch.replacement)}
        if orig_tokens and not (orig_tokens & rep_tokens):
            return False, "ungrounded_text_rewrite"

    return True, None
