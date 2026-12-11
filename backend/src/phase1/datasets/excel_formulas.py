"""Source formula provenance for one OOXML worksheet stream."""

from bisect import bisect_right
from dataclasses import dataclass, replace
from xml.etree.ElementTree import Element

from openpyxl.formula.tokenizer import TokenizerError
from openpyxl.formula.translate import Translator, TranslatorError
from openpyxl.utils.cell import get_column_letter, range_boundaries

from .contracts import CacheStatus, Cell

MAX_ROW = 1_048_576
MAX_COLUMN = 16_384
_MAX_SHARED_FORMULA_CHARS = 1024 * 1024
_MAX_SHARED_FORMULA_GROUPS = 16_384
_MAX_ACTIVE_FORMULA_RANGES = 4096
_MAX_ACTIVE_RANGE_CHARS = 1024 * 1024
_RANGED_KINDS = {"array", "dataTable"}


@dataclass(frozen=True, slots=True)
class _FormulaSource:
    kind: str
    reference: str | None
    anchor: str
    attributes: tuple[tuple[str, str], ...]

    def attach(self, cell: Cell, expression: str | None, *, unresolved: bool = False) -> Cell:
        status: CacheStatus = "unavailable" if unresolved else "missing" if cell.type == "null" else "unverified"
        return replace(cell, formula=expression, cache_status=status, formula_kind=self.kind,
                       formula_ref=self.reference, formula_anchor=self.anchor, formula_attributes=self.attributes)


@dataclass(frozen=True, slots=True)
class _ActiveRange:
    first_column: int
    last_column: int
    last_row: int
    source: _FormulaSource
    chars: int


def _first_column(active: _ActiveRange) -> int:
    return active.first_column


class FormulaSources:
    """Track shared expressions and live array/data-table ranges without evaluating formulas."""

    def __init__(self) -> None:
        self._shared: dict[str, tuple[Translator, str, str | None]] = {}
        self._shared_chars = 0
        self._active: list[_ActiveRange] = []
        self._active_chars = 0
        self._first_expiry = MAX_ROW

    def start_row(self, row: int) -> None:
        if row > self._first_expiry:
            self._active = [active for active in self._active if active.last_row >= row]
            self._active_chars = sum(active.chars for active in self._active)
            self._first_expiry = min((active.last_row for active in self._active), default=MAX_ROW)

    def _add_range(self, source: _FormulaSource, reference: str, row: int, column: int, position: int) -> None:
        first_column, first_row, last_column, last_row = range_boundaries(reference)
        if (first_row != row or first_column != column or last_row is None or last_column is None
                or not row <= last_row <= MAX_ROW or not column <= last_column <= MAX_COLUMN):
            raise ValueError("Invalid Excel formula range")
        if position < len(self._active) and self._active[position].first_column <= last_column:
            raise ValueError("Overlapping Excel formula ranges")
        if last_row == row and last_column == column:
            return
        chars = sum(len(key) + len(value) for key, value in source.attributes)
        if len(self._active) >= _MAX_ACTIVE_FORMULA_RANGES or self._active_chars + chars > _MAX_ACTIVE_RANGE_CHARS:
            raise ValueError("Excel formula range tracking exceeds the reader size limit")
        self._active.insert(position, _ActiveRange(column, last_column, last_row, source, chars))
        self._active_chars += chars
        self._first_expiry = min(self._first_expiry, last_row)

    def annotate(self, cell: Cell, formula: Element | None, row: int, column: int, coordinate: str | None) -> Cell:
        position = bisect_right(self._active, column, key=_first_column)
        if position and self._active[position - 1].last_column >= column:
            if formula is not None:
                raise ValueError("Excel formula is inside another formula's range")
            return self._active[position - 1].source.attach(cell, None)
        if formula is None:
            return cell

        location = coordinate or f"{get_column_letter(column)}{row}"
        kind = formula.get("t", "normal")
        reference = formula.get("ref")
        source = _FormulaSource(kind, reference, location, tuple(sorted(formula.attrib.items())))
        expression = f"={formula.text}" if formula.text is not None else None
        if kind in _RANGED_KINDS:
            if reference is not None:
                self._add_range(source, reference, row, column, position)
        elif kind == "shared" and (index := formula.get("si")) is not None:
            expression, source = self._resolve_shared(index, expression, source)
        return source.attach(cell, expression, unresolved=expression is None and kind not in _RANGED_KINDS)

    def _resolve_shared(self, index: str, expression: str | None,
                        source: _FormulaSource) -> tuple[str | None, _FormulaSource]:
        if expression is not None:
            self._shared_chars += len(expression) + len(index) + len(source.reference or "")
            if self._shared_chars > _MAX_SHARED_FORMULA_CHARS or len(self._shared) >= _MAX_SHARED_FORMULA_GROUPS:
                raise ValueError("Excel shared formula translation exceeds the reader size limit")
            try:
                self._shared[index] = (Translator(expression, source.anchor), source.anchor, source.reference)
            except TokenizerError:
                pass  # Keep the source expression even if followers cannot be translated.
        elif index in self._shared:
            translator, anchor, ref = self._shared[index]
            try:
                expression = translator.translate_formula(source.anchor)
            except TranslatorError:
                pass
            source = replace(source, anchor=anchor, reference=source.reference or ref)
        return expression, source
