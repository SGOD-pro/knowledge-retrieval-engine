"""Stream comma-delimited records while retaining their source lexemes."""

import csv
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterator

from .contracts import Cell

MAX_COLUMNS = 16_384
MAX_RECORD_CHARS = 4 * 1024 * 1024
_INTEGER = re.compile(r"[+-]?(?:0|[1-9][0-9]*)\Z")
_NUMBER = re.compile(r"[+-]?(?:(?:0|[1-9][0-9]*)(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
_TIMESTAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}.*\Z")


def _csv_cell(text: str) -> Cell:
    if _INTEGER.fullmatch(text):
        return Cell("integer", text.lstrip("+"), raw=text)
    percentage = text.endswith("%")
    numeric = text[:-1] if percentage else text
    if _NUMBER.fullmatch(numeric):
        try:
            number = Decimal(numeric)
            if percentage:
                sign, digits, exponent = number.as_tuple()
                number = Decimal((sign, digits, exponent - 2))
        except InvalidOperation:
            return Cell("string", text)
        return Cell("decimal", str(number), raw=text, unit="%" if percentage else None)
    if text.lower() in {"true", "false"}:
        return Cell("boolean", text.lower() == "true", raw=text)
    try:
        if _DATE.fullmatch(text):
            return Cell("date", date.fromisoformat(text).isoformat(), raw=text)
        if _TIMESTAMP.fullmatch(text):
            datetime.fromisoformat(text)
            return Cell("datetime", text, raw=text)
    except ValueError:
        return Cell("string", text)
    return Cell("string", text)


def csv_rows(path: Path, encoding: str) -> Iterator[tuple[int, list[Cell]]]:
    with path.open(encoding=encoding, newline="") as stream:
        remaining = MAX_RECORD_CHARS

        def lines() -> Iterator[str]:
            nonlocal remaining
            while line := stream.readline(remaining + 1):
                remaining -= len(line)
                if remaining < 0:
                    raise ValueError("CSV record exceeds the character limit")
                yield line

        reader = csv.reader(lines(), strict=True)
        while True:
            source_row = reader.line_num + 1
            remaining = MAX_RECORD_CHARS
            try:
                fields = next(reader)
            except StopIteration:
                return
            except csv.Error as exc:
                raise ValueError(f"Invalid CSV at source line {source_row}: {exc}") from exc
            if len(fields) > MAX_COLUMNS:
                raise ValueError(f"CSV record exceeds the column limit at source line {source_row}")
            yield source_row, [_csv_cell(field) for field in fields]
