"""Shared formatting semantics for binary and XML Excel cells."""

import re
from datetime import date, datetime, time, timedelta
from decimal import ROUND_FLOOR, Context, Decimal, InvalidOperation, localcontext
from functools import lru_cache
from typing import Literal

from openpyxl.styles.numbers import is_date_format, is_timedelta_format
from openpyxl.utils.datetime import WINDOWS_EPOCH, from_excel

from .contracts import Cell

_FORMAT_TOKEN = re.compile(r'"[^"]*"|\\.|_.|\*.|\[[^\]]*\]|.')
_CURRENCY_TOKEN = re.compile(r"\[\$([A-Z]{3})(?:-[0-9A-Fa-f]+)?\]")
_UNIT_LITERALS = frozenset(
    "g kg mg µg lb oz m cm mm km ft in mi s ms min h L mL Hz kHz MHz W kW Wh kWh Pa kPa bar °C °F".split()
)
_INTEGER_TOKEN = re.compile(r"[+-]?[0-9]+\Z")
_MILLISECONDS_PER_DAY = 86_400_000

type _TemporalKind = Literal["date", "datetime", "time", "duration"]


@lru_cache(maxsize=1024)
def _format_kind(number_format: str) -> tuple[_TemporalKind | None, str | None]:
    sections: list[list[str]] = [[]]
    for token in _FORMAT_TOKEN.findall(number_format):
        if token == ";":
            sections.append([])
        else:
            sections[-1].append(token)
    first = "".join(token for token in sections[0] if len(token) == 1).lower()
    if is_timedelta_format(number_format):
        return "duration", None
    if is_date_format(number_format):
        date = any(token in first for token in "dy")
        clock = any(token in first for token in "hs") or "am/pm" in first
        return ("datetime" if date and clock else "time" if clock else "date"), None

    units: list[str | None] = []
    for section in sections[:3]:
        found = set()
        for token in section:
            if token == "%":
                found.add(token)
            elif currency := _CURRENCY_TOKEN.fullmatch(token):
                found.add(currency[1])
            elif token.startswith('"') and (literal := token[1:-1].strip()) in _UNIT_LITERALS:
                found.add(literal)
        units.append(found.pop() if len(found) == 1 else None)
    return None, units[0] if len(set(units)) == 1 else None


def _temporal_cell(kind: _TemporalKind, value: date | time | timedelta, raw: str) -> Cell:
    if isinstance(value, timedelta):
        sign = "-" if value < timedelta(0) else ""
        magnitude = abs(value)
        hours, remainder = divmod(magnitude.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        fraction = f".{magnitude.microseconds:06}".rstrip("0") if magnitude.microseconds else ""
        return Cell("duration", f"{sign}P{magnitude.days}DT{hours}H{minutes}M{seconds}{fraction}S", raw)
    if isinstance(value, datetime):
        value = value.date() if kind == "date" else value.time() if kind == "time" else value
    return Cell(kind, value.isoformat(), raw)


def _serial_calendar(kind: Literal["date", "datetime", "time"], number: Decimal, epoch: datetime, raw: str) -> Cell:
    day = number.to_integral_value(rounding=ROUND_FLOOR)
    # Keep the source's calendar day independent of fractional-second conversion.
    # Retain the exact serial in raw when its precision exceeds a millisecond.
    with localcontext(Context(prec=40)):
        millis = int(((number - day) * _MILLISECONDS_PER_DAY).to_integral_value())
    clock = (datetime.min + timedelta(milliseconds=min(millis, _MILLISECONDS_PER_DAY - 1))).time()
    if kind == "time":
        return Cell(kind, clock.isoformat(), raw)
    if day == 60 and epoch == WINDOWS_EPOCH:
        day_text = "1900-02-29"  # Excel's 1900 calendar contains this fictitious day.
    else:
        base = from_excel(float(day), epoch)
        if isinstance(base, time):
            base = epoch + (timedelta(days=1) if epoch == WINDOWS_EPOCH else timedelta(0))
        day_text = base.date().isoformat()
    return Cell(kind, day_text if kind == "date" else f"{day_text}T{clock.isoformat()}", raw)


def numeric_cell(raw: str, number_format: str, epoch: datetime) -> Cell:
    try:
        number = Decimal(raw)
    except InvalidOperation as exc:
        raise ValueError("Invalid Excel numeric cell") from exc
    if not number.is_finite():
        raise ValueError("Invalid non-finite Excel numeric cell")
    if len(number_format) > 4096:
        raise ValueError("Excel number format exceeds the reader size limit")
    kind, unit = _format_kind(number_format)
    if kind == "duration":
        return _temporal_cell(kind, from_excel(float(number), epoch, timedelta=True), raw)
    if kind:
        return _serial_calendar(kind, number, epoch, raw)
    return Cell("integer" if _INTEGER_TOKEN.fullmatch(raw) else "decimal", raw, raw, unit)
