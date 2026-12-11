"""Read Excel source rows without recalculating formulas or trusting worksheet dimensions."""

from collections.abc import Generator, Iterator
from contextlib import closing, contextmanager
from dataclasses import replace
from pathlib import Path
from struct import error as StructError, unpack_from
from xml.parsers.expat import ExpatError
from zipfile import BadZipFile
from zlib import error as ZlibError

import xlrd
from openpyxl.reader.excel import ExcelReader
from openpyxl.utils.datetime import MAC_EPOCH, WINDOWS_EPOCH
from xlrd.biffh import BIFF_FIRST_UNICODE, XL_BOUNDSHEET, XL_EOF, unpack_string, unpack_unicode
from xlrd.compdoc import CompDocError

from .contracts import Cell
from .excel_formats import numeric_cell
from .excel_xml import openxml_sheets

__all__ = ["excel_sheets"]

_MIB = 1024 * 1024
_MAX_BIFF_BYTES = 32 * _MIB
_MAX_OPENXML_BYTES = 128 * _MIB
_BIFF_VISIBILITIES = ("visible", "hidden", "very_hidden")
_NULL = Cell("null", None)

# Parser libraries use distinct exceptions for invalid containers and record streams.
_PARSER_ERRORS = (
    BadZipFile, CompDocError, xlrd.XLRDError, ExpatError, SyntaxError, StructError, ZlibError,
    KeyError, IndexError, ArithmeticError, OSError, EOFError, NotImplementedError,
)

type _Rows = Iterator[tuple[int, list[Cell]]]
type _Sheets = Generator[tuple[str, str, _Rows, str | None], None, None]


def _xls_rows(sheet: xlrd.sheet.Sheet, workbook: xlrd.book.Book) -> _Rows:
    epoch = MAC_EPOCH if workbook.datemode else WINDOWS_EPOCH
    for row in range(sheet.nrows):
        values, kinds = sheet.row_values(row), sheet.row_types(row)
        if row not in sheet.rowinfo_map and not any(kinds):
            continue
        cells = []
        for column, (kind, value) in enumerate(zip(kinds, values, strict=True)):
            if kind == xlrd.XL_CELL_TEXT:
                cell = Cell("string", value)
            elif kind == xlrd.XL_CELL_BOOLEAN:
                cell = Cell("boolean", bool(value))
            elif kind == xlrd.XL_CELL_ERROR:
                cell = Cell("error", xlrd.error_text_from_code.get(value, f"BIFF error {value}"))
            elif kind in {xlrd.XL_CELL_NUMBER, xlrd.XL_CELL_DATE}:
                xf = workbook.xf_list[sheet.cell_xf_index(row, column)]
                fmt = workbook.format_map[xf.format_key].format_str
                raw = repr(value)
                # BIFF stores binary values without original typed decimal text.
                cell = replace(numeric_cell(raw.removesuffix(".0"), fmt, epoch), raw=raw)
            else:
                cell = _NULL
            cells.append(cell)
        yield row + 1, cells


def _xls_non_worksheets(workbook: xlrd.book.Book) -> dict[int, tuple[str, int, str]]:
    # xlrd has already validated the BIFF workbook globals and exposes worksheet
    # indexes, but it omits names and states of non-worksheet BOUNDSHEET records.
    result = {}
    offset, sheet_index = workbook.base, 0
    while offset < workbook.base + workbook.stream_len:
        code, length = unpack_from("<HH", workbook.mem, offset)
        start, offset = offset + 4, offset + 4 + length
        if code == XL_EOF:
            break
        if code == XL_BOUNDSHEET:
            data = workbook.mem[start:offset]
            visibility, kind = data[4], data[5]
            if kind:
                name = (unpack_unicode(data, 6, lenlen=1) if workbook.biff_version >= BIFF_FIRST_UNICODE
                        else unpack_string(data, 6, workbook.encoding, lenlen=1))
                result[sheet_index] = (name, visibility, "chartsheet" if kind == 2 else "unsupported_sheet")
            sheet_index += 1
    return result


def _xls_sheets(workbook: xlrd.book.Book) -> _Sheets:
    indexes = workbook._all_sheets_map or range(workbook.nsheets)
    unsupported = _xls_non_worksheets(workbook) if -1 in indexes else {}
    for ordinal, index in enumerate(indexes):
        if index == -1:
            name, visibility, reason = unsupported[ordinal]
            yield name, _BIFF_VISIBILITIES[visibility], iter(()), reason
            continue
        sheet = workbook.sheet_by_index(index)
        try:
            yield sheet.name, _BIFF_VISIBILITIES[sheet.visibility], _xls_rows(sheet, workbook), None
        finally:
            workbook.unload_sheet(index)


@contextmanager
def _source_errors() -> Iterator[None]:
    try:
        yield
    except _PARSER_ERRORS as exc:
        raise ValueError("Invalid Excel source container or records") from exc


def _checked_rows(rows: _Rows) -> Generator[tuple[int, list[Cell]], None, None]:
    with _source_errors():
        yield from rows


def _checked_sheets(sheets: _Sheets) -> _Sheets:
    with closing(sheets), _source_errors():
        for name, visibility, rows, reason in sheets:
            with closing(_checked_rows(rows)) as checked:
                yield name, visibility, checked, reason


@contextmanager
def excel_sheets(path: Path) -> Iterator[_Sheets]:
    """Yield sheets in workbook order, consuming each sheet's row stream before advancing."""
    legacy = path.suffix.lower() == ".xls"
    if path.stat().st_size > (_MAX_BIFF_BYTES if legacy else _MAX_OPENXML_BYTES):
        raise ValueError("Excel file exceeds the reader size limit")
    if legacy:
        with _source_errors():
            workbook = xlrd.open_workbook(path, on_demand=True, ragged_rows=True, formatting_info=True)
        with workbook, closing(_checked_sheets(_xls_sheets(workbook))) as sheets:
            yield sheets
    else:
        with path.open("rb") as stream:
            with _source_errors():
                reader = ExcelReader(stream, read_only=True, data_only=True, keep_vba=False, keep_links=False)
            with reader.archive, closing(_checked_sheets(openxml_sheets(reader))) as sheets:
                yield sheets
