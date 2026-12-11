"""Bounded OOXML sheet reader backed by openpyxl workbook metadata."""

import re
from collections.abc import Generator, Iterable, Iterator
from datetime import date, datetime, time, timedelta
from typing import BinaryIO
from xml.etree.ElementTree import Element, XMLPullParser
from xml.parsers import expat
from zipfile import ZipFile

from openpyxl.packaging.relationship import get_rels_path
from openpyxl.reader.excel import ExcelReader, _find_workbook_part
from openpyxl.styles.numbers import BUILTIN_FORMATS
from openpyxl.styles.stylesheet import apply_stylesheet
from openpyxl.utils.cell import coordinate_to_tuple
from openpyxl.utils.datetime import from_ISO8601
from openpyxl.xml.constants import ARC_CONTENT_TYPES, ARC_STYLE, SHARED_STRINGS

from .contracts import Cell
from .excel_formats import numeric_cell
from .excel_formulas import MAX_COLUMN, MAX_ROW, FormulaSources

_MIB = 1024 * 1024
_MAX_ARCHIVE_BYTES = 512 * _MIB
_MAX_METADATA_BYTES = 32 * _MIB
_MAX_ARCHIVE_MEMBERS = 10_000
_MAX_XML_ELEMENT_BYTES = _MIB
_MAX_ROW_XML_BYTES = 32 * _MIB
_MAX_ROW_ELEMENTS = 100_000
_MAX_XML_DEPTH = 64
_VISIBILITIES = {"visible": "visible", "hidden": "hidden", "veryHidden": "very_hidden"}
_SPREADSHEET_NAMESPACES = {"{http://schemas.openxmlformats.org/spreadsheetml/2006/main}",
                           "{http://purl.oclc.org/ooxml/spreadsheetml/main}"}
_XSTRING_ESCAPE = re.compile(r"_x([0-9a-fA-F]{4})_")
_SURROGATE = re.compile(r"[\ud800-\udfff]")
_NULL = Cell("null", None)

type _Rows = Iterator[tuple[int, list[Cell]]]
type _Sheets = Generator[tuple[str, str, _Rows, str | None], None, None]


class _XMLRoot(Exception):
    pass


def _guard_xml(archive: ZipFile, name: str, *, eager: bool = False) -> None:
    def reject_dtd(*_):
        raise ValueError("Excel XML DTDs are not supported")

    def found_root(*_):
        raise _XMLRoot

    if eager and archive.getinfo(name).file_size > _MAX_METADATA_BYTES:
        raise ValueError("Excel XML metadata exceeds the reader size limit")
    parser = expat.ParserCreate()
    parser.StartElementHandler = found_root
    parser.StartDoctypeDeclHandler = reject_dtd
    with archive.open(name) as stream:
        try:
            while chunk := stream.read(8192):
                if stream.tell() > _MAX_XML_ELEMENT_BYTES:
                    raise ValueError("Excel XML element exceeds the reader size limit")
                parser.Parse(chunk)
            parser.Parse(b"", True)
        except _XMLRoot:
            return


def _iso_cell(raw: str) -> Cell:
    if raw.startswith("P") and isinstance(from_ISO8601(raw), timedelta):
        return Cell("duration", raw, raw)
    if "T" in raw:
        datetime.fromisoformat(raw)
        return Cell("datetime", raw, raw)
    if ":" in raw:
        time.fromisoformat(raw)
        return Cell("time", raw, raw)
    date.fromisoformat(raw)
    return Cell("date", raw, raw)


def _xstring(parts: Iterable[str]) -> str:
    # Decode once per XML text token. An escaped underscore can introduce a
    # literal escape-like spelling, and runs can spell one across a boundary.
    value = "".join(_XSTRING_ESCAPE.sub(lambda match: chr(int(match[1], 16)), part) for part in parts)
    if _SURROGATE.search(value):
        return value.encode("utf-16-le", "surrogatepass").decode("utf-16-le")
    return value


def _text_content(element: Element, namespace: str) -> str:
    tag = f"{namespace}t"
    return _xstring([element.findtext(tag, ""), *(run.findtext(tag, "") for run in element.findall(f"{namespace}r"))])


def _xlsx_value(reader: ExcelReader, element: Element, namespace: str, raw: str | None) -> Cell:
    data_type = element.get("t", "n")
    if data_type == "inlineStr":
        content = element.find(f"{namespace}is")
        return Cell("string", _text_content(content, namespace) if content is not None else "")
    if raw is None:
        return _NULL
    if data_type == "s":
        index = int(raw)
        if not 0 <= index < len(reader.shared_strings):
            raise ValueError("Excel shared string index is out of bounds")
        return Cell("string", reader.shared_strings[index])
    if data_type == "str":
        return Cell("string", _xstring((raw,)), raw)
    if data_type == "b" and raw in {"0", "1", "false", "true"}:
        return Cell("boolean", raw in {"1", "true"}, raw)
    if data_type == "e":
        return Cell("error", raw, raw)
    if data_type == "d":
        return _iso_cell(raw)
    if data_type == "n":
        styles = reader.wb._cell_styles
        index = int(element.get("s", "0"))
        if not 0 <= index < len(styles):
            raise ValueError("Excel cell style index is out of bounds")
        fmt_id = styles[index].numFmtId
        fmt = BUILTIN_FORMATS.get(fmt_id, "") if fmt_id < 164 else reader.wb._number_formats[fmt_id - 164]
        return numeric_cell(raw, fmt, reader.wb.epoch)
    raise ValueError("Unsupported Excel cell representation")


def _xlsx_row(reader: ExcelReader, element: Element, namespace: str, row_number: int,
              formulas: FormulaSources) -> list[Cell]:
    formulas.start_row(row_number)
    cells: list[Cell] = []
    for source in element.findall(f"{namespace}c"):
        coordinate = source.get("r")
        row, column = coordinate_to_tuple(coordinate) if coordinate else (row_number, len(cells) + 1)
        if row != row_number or not len(cells) < column <= MAX_COLUMN:
            raise ValueError("Invalid or out-of-order Excel cell coordinate")
        cells.extend([_NULL] * (column - len(cells) - 1))
        raw = source.findtext(f"{namespace}v")
        if raw == "" and source.get("t") != "str":
            raw = None
        cell = _xlsx_value(reader, source, namespace, raw)
        formula = source.find(f"{namespace}f")
        cells.append(formulas.annotate(cell, formula, row, column, coordinate))
    return cells


def _xml_events(stream: BinaryIO, record_depth: int) -> Iterator[tuple[str, Element]]:
    parser = XMLPullParser(events=("start", "end"))
    depth = element_bytes = row_bytes = row_elements = 0
    while chunk := stream.read(16 * 1024):
        element_bytes += len(chunk)
        if element_bytes > _MAX_XML_ELEMENT_BYTES:
            raise ValueError("Excel XML element exceeds the reader size limit")
        if row_bytes:
            row_bytes += len(chunk)
            if row_bytes > _MAX_ROW_XML_BYTES:
                raise ValueError("Excel XML record exceeds the reader size limit")
        parser.feed(chunk)
        for event, element in parser.read_events():
            element_bytes = 0
            if event == "start":
                depth += 1
                if depth > _MAX_XML_DEPTH:
                    raise ValueError("Excel XML nesting exceeds the reader limit")
                if depth == record_depth:
                    row_bytes, row_elements = len(chunk), 0
                if row_bytes:
                    row_elements += 1
                    if row_elements > _MAX_ROW_ELEMENTS:
                        raise ValueError("Excel XML record exceeds the reader element limit")
            else:
                if depth == record_depth:
                    row_bytes = 0
                depth -= 1
            yield event, element
    parser.close()


def _read_shared_strings(stream: BinaryIO) -> list[str]:
    strings: list[str] = []
    parents: list[Element] = []
    namespace = ""
    for event, element in _xml_events(stream, record_depth=2):
        if event == "start":
            if not parents:
                namespace = element.tag.removesuffix("sst")
                if namespace not in _SPREADSHEET_NAMESPACES:
                    raise ValueError("Invalid Excel shared string table root")
            parents.append(element)
        else:
            parents.pop()
            if len(parents) == 1:
                if element.tag == f"{namespace}si":
                    strings.append(_text_content(element, namespace))
                parents[0].remove(element)
    return strings


def _xlsx_rows(reader: ExcelReader, stream: BinaryIO) -> _Rows:
    formulas = FormulaSources()
    parents: list[Element] = []
    namespace = ""
    row_number = sheet_data = 0
    for event, element in _xml_events(stream, record_depth=3):
        if event == "start":
            if not parents:
                namespace = element.tag.removesuffix("worksheet")
                if namespace not in _SPREADSHEET_NAMESPACES:
                    raise ValueError("Invalid Excel worksheet root")
            if len(parents) == 1 and element.tag == f"{namespace}sheetData":
                sheet_data += 1
                if sheet_data > 1:
                    raise ValueError("Excel worksheet contains more than one sheet data element")
            parents.append(element)
            continue
        parents.pop()
        if len(parents) == 2 and parents[-1].tag == f"{namespace}sheetData" and element.tag == f"{namespace}row":
            number = int(element.get("r", str(row_number + 1)))
            if not row_number < number <= MAX_ROW:
                raise ValueError("Invalid or out-of-order Excel row coordinate")
            row_number = number
            cells = _xlsx_row(reader, element, namespace, number, formulas)
            parents[-1].remove(element)
            yield number, cells
        elif parents and (len(parents) < 3 or parents[2].tag != f"{namespace}row"):
            parents[-1].remove(element)
    if sheet_data == 0:
        raise ValueError("Excel worksheet is missing its sheet data element")


def openxml_sheets(reader: ExcelReader) -> _Sheets:
    archive = reader.archive
    entries = archive.infolist()
    if len(entries) > _MAX_ARCHIVE_MEMBERS or sum(part.file_size for part in entries) > _MAX_ARCHIVE_BYTES:
        raise ValueError("Excel archive exceeds the reader size limit")
    if any(part.flag_bits & 1 for part in entries):
        raise ValueError("Encrypted Excel archive members are not supported")
    names = set(archive.namelist())
    if len(names) != len(entries):
        raise ValueError("Excel archive contains duplicate members")
    _guard_xml(archive, ARC_CONTENT_TYPES, eager=True)
    reader.read_manifest()
    workbook_name = _find_workbook_part(reader.package).PartName.lstrip("/")
    strings = reader.package.find(SHARED_STRINGS)
    eager_parts = [workbook_name, get_rels_path(workbook_name), ARC_STYLE]
    for name in eager_parts:
        if name in names:
            _guard_xml(archive, name, eager=True)
    if strings is not None:
        name = strings.PartName.lstrip("/")
        _guard_xml(archive, name, eager=True)
        with archive.open(name) as stream:
            reader.shared_strings = _read_shared_strings(stream)
    reader.read_workbook()
    apply_stylesheet(archive, reader.wb)
    # Read the catalog directly because the standard reader dereferences chart drawings
    # and silently skips missing worksheet parts before the caller can record coverage.
    for sheet in reader.parser.sheets:
        rel = reader.parser.rels[sheet.id]
        visibility = _VISIBILITIES[sheet.state]
        kind = rel.Type.rsplit("/", 1)[-1]
        if kind != "worksheet":
            yield sheet.name, visibility, iter(()), "chartsheet" if kind == "chartsheet" else "unsupported_sheet"
            continue
        if rel.TargetMode == "External" or rel.target not in names:
            raise ValueError("Excel worksheet data is missing")
        _guard_xml(archive, rel.target)
        with archive.open(rel.target) as stream:
            yield sheet.name, visibility, _xlsx_rows(reader, stream), None
