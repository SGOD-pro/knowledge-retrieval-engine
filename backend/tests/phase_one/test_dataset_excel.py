from datetime import date, datetime, time, timedelta
from pathlib import Path
from zipfile import ZipFile

import openpyxl
import pytest

from src.phase1.datasets.excel import excel_sheets


FIXTURES = Path(__file__).resolve().parents[3] / "data" / "non_pdf_formats"


def _read_sheets(path):
    with excel_sheets(path) as sheets:
        return [(name, visibility, list(rows), reason) for name, visibility, rows, reason in sheets]


def _rewrite_part(source, destination, name, transform):
    with ZipFile(source) as original, ZipFile(destination, "w") as rewritten:
        for member in original.namelist():
            content = original.read(member)
            rewritten.writestr(member, transform(content) if member == name else content)


@pytest.mark.parametrize("extension", ["xlsx", "xlsm"])
def test_openxml_preserves_sparse_physical_rows_and_exact_cached_values(tmp_path, extension):
    source = tmp_path / "original.xlsx"
    path = tmp_path / f"source.{extension}"
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.title = "Observations"
    sheet.append([None, "", False, "#DIV/0!", 123, "=1+2", "=1+3", "=1/0", "=\"\""])
    sheet["A2"] = "=E1"
    sheet["A3"] = "=E2"
    sheet["C10000"] = "tail"
    sheet.row_dimensions[4].height = 12
    workbook.create_sheet("Hidden empty").sheet_state = "veryHidden"
    workbook.save(source)

    def alter(xml):
        return (
            xml.replace(b'ref="A1:I10000"', b'ref="A1"')
            .replace(b'<v>123</v>', b'<v>123.456789012345678901</v>')
            .replace(b'<f>1+2</f><v></v>', b'<f>1+2</f><v>300.000000000000000001</v>')
            .replace(b'r="H1"><f>1/0</f><v></v>', b'r="H1" t="e"><f>1/0</f><v>#DIV/0!</v>')
            .replace(b'r="I1"><f>""</f><v></v>', b'r="I1" t="str"><f>""</f><v></v>')
            .replace(b'<f>E1</f>', b'<f t="shared" si="0" ref="A2:A3">E1</f>')
            .replace(b'<f>E2</f>', b'<f t="shared" si="0"/>')
        )

    _rewrite_part(source, path, "xl/worksheets/sheet1.xml", alter)
    if extension == "xlsm":
        intermediate = tmp_path / "sheet-rewritten.xlsx"
        path.rename(intermediate)
        _rewrite_part(intermediate, path, "[Content_Types].xml", lambda xml: xml.replace(
            b"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml",
            b"application/vnd.ms-excel.sheet.macroEnabled.main+xml",
        ))
    parsed = _read_sheets(path)
    assert parsed[1] == ("Hidden empty", "very_hidden", [], None)
    name, visibility, rows, reason = parsed[0]
    assert (name, visibility, reason) == ("Observations", "visible", None)
    assert [number for number, _ in rows] == [1, 2, 3, 4, 10000]
    first = rows[0][1]
    assert [(cell.type, cell.value) for cell in first[:5]] == [
        ("null", None), ("string", ""), ("boolean", False), ("error", "#DIV/0!"),
        ("decimal", "123.456789012345678901"),
    ]
    assert (first[5].formula, first[5].value, first[5].raw, first[5].cache_status) == (
        "=1+2", "300.000000000000000001", "300.000000000000000001", "unverified",
    )
    assert (first[6].formula, first[6].type, first[6].value, first[6].cache_status) == (
        "=1+3", "null", None, "missing",
    )
    assert (first[7].type, first[7].value, first[7].cache_status) == ("error", "#DIV/0!", "unverified")
    assert (first[8].type, first[8].value, first[8].cache_status) == ("string", "", "unverified")
    assert [row[1][0].formula for row in rows[1:3]] == ["=E1", "=E2"]
    assert rows[3][1] == []
    assert [cell.value for cell in rows[4][1]] == [None, None, "tail"]


def test_openxml_preserves_temporal_kinds_and_explicit_numeric_units(tmp_path):
    path = tmp_path / "formats.xlsx"
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.append([date(2020, 1, 2), datetime(2020, 1, 2, 9, 15), time(9, 15), timedelta(hours=30),
                  0.125, 8.5, 2, 12])
    sheet["E1"].number_format = "0.00%"
    sheet["F1"].number_format = '0.00" kg"'
    sheet["G1"].number_format = '0"%"'
    sheet["H1"].number_format = "[$USD-409]#,##0.00"
    workbook.save(path)

    cells = _read_sheets(path)[0][2][0][1]
    assert [(cell.type, cell.value) for cell in cells[:4]] == [
        ("date", "2020-01-02"), ("datetime", "2020-01-02T09:15:00"), ("time", "09:15:00"),
        ("duration", "P1DT6H0M0S"),
    ]
    assert cells[0].raw == "43832"
    assert [(str(cell.value), cell.unit) for cell in cells[4:]] == [
        ("0.125", "%"), ("8.5", "kg"), ("2", None), ("12", "USD"),
    ]


def test_openxml_preserves_iso_date_time_offset_and_fractional_seconds(tmp_path):
    path = tmp_path / "timestamps.xlsx"
    source = tmp_path / "original.xlsx"
    workbook = openpyxl.Workbook(iso_dates=True)
    workbook.active.append([datetime(2020, 1, 2, 9, 15)])
    workbook.save(source)
    timestamp = "2020-01-02T09:15:00.123456+05:30"
    _rewrite_part(source, path, "xl/worksheets/sheet1.xml", lambda xml: xml.replace(
        b"2020-01-02T09:15:00", timestamp.encode(),
    ))

    cell = _read_sheets(path)[0][2][0][1][0]
    assert (cell.type, cell.value, cell.raw) == ("datetime", timestamp, timestamp)


def test_openxml_numeric_datetime_does_not_round_into_the_next_excel_day(tmp_path):
    path = tmp_path / "serial-boundary.xlsx"
    source = tmp_path / "original.xlsx"
    workbook = openpyxl.Workbook()
    workbook.active.append([59, 60])
    for cell in workbook.active[1]:
        cell.number_format = "yyyy-mm-dd hh:mm:ss"
    workbook.save(source)
    _rewrite_part(source, path, "xl/worksheets/sheet1.xml", lambda xml: xml.replace(
        b"<v>59</v>", b"<v>59.99999999999</v>",
    ).replace(b"<v>60</v>", b"<v>60.99999999999</v>"))

    cells = _read_sheets(path)[0][2][0][1]
    assert [(cell.type, cell.value, cell.raw) for cell in cells] == [
        ("datetime", "1900-02-28T23:59:59.999000", "59.99999999999"),
        ("datetime", "1900-02-29T23:59:59.999000", "60.99999999999"),
    ]


def test_openxml_decodes_escaped_strings_without_crossing_rich_text_runs(tmp_path):
    source = tmp_path / "original.xlsx"
    intermediate = tmp_path / "worksheet.xlsx"
    path = tmp_path / "escaped.xlsx"
    workbook = openpyxl.Workbook()
    workbook.active.append(["placeholder", "placeholder", "placeholder", "placeholder", "=\"\""])
    workbook.save(source)

    def change_sheet(xml):
        first = b'<c r="A1" t="inlineStr"><is><t>placeholder</t></is></c>'
        second = first.replace(b"A1", b"B1")
        third = first.replace(b"A1", b"C1")
        fourth = first.replace(b"A1", b"D1")
        return (xml.replace(first, b'<c r="A1" t="s"><v>0</v></c>')
                .replace(second, b'<c r="B1" t="s"><v>1</v></c>')
                .replace(third, b'<c r="C1" t="s"><v>2</v></c>')
                .replace(fourth, b'<c r="D1" t="inlineStr"><is><r><t>_x00</t></r><r><t>41_</t></r>'
                         b'<r><t> _x005F_x000D_ _xD83D__xDE00_</t></r></is></c>')
                .replace(b'<c r="E1"><f>""</f><v></v></c>',
                         b'<c r="E1" t="str"><f>""</f><v>cached_x000D_text</v></c>'))

    _rewrite_part(source, intermediate, "xl/worksheets/sheet1.xml", change_sheet)
    _rewrite_part(intermediate, path, "[Content_Types].xml", lambda xml: xml.replace(
        b"</Types>", b'<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-'
        b'officedocument.spreadsheetml.sharedStrings+xml"/></Types>',
    ))
    with ZipFile(path, "a") as archive:
        archive.writestr("xl/sharedStrings.xml", (
            b'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            b'<si><t>literal x005F_ marker</t></si><si><t>line_x000D_break</t></si>'
            b'<si><r><t>nul_x0000_char</t></r><r><t>_x005F_x0041_</t></r>'
            b'<rPh sb="0" eb="1"><t>phonetic</t></rPh></si></sst>'
        ))

    cells = _read_sheets(path)[0][2][0][1]
    assert [cell.value for cell in cells] == [
        "literal x005F_ marker", "line\rbreak", "nul\x00char_x0041_", "_x0041_ _x000D_ 😀", "cached\rtext",
    ]
    assert (cells[-1].formula, cells[-1].raw) == ('=""', "cached_x000D_text")


@pytest.mark.parametrize("active_range_limit", [None, 1])
def test_openxml_preserves_array_and_datatable_range_provenance(tmp_path, monkeypatch, active_range_limit):
    source = tmp_path / "original.xlsx"
    path = tmp_path / "ranged-formulas.xlsx"
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    sheet.append(["=SUM(D1:D3)", "=1", 17])
    sheet.append([11, 12, 18])
    sheet.append([None, 13, 19])
    sheet.append([14, 15, 20])
    workbook.save(source)

    def change_sheet(xml):
        return (xml.replace(b'<f>SUM(D1:D3)</f><v></v>', b'<f t="array" ref="A1:A3">SUM(D1:D3)</f><v>10</v>')
                .replace(b'<f>1</f><v></v>', b'<f t="dataTable" ref="B1:B3" r1="D1" dt2D="0"/><v>20</v>')
                .replace(b'<row r="3">', b'<row r="3"><c r="A3"/>'))

    _rewrite_part(source, path, "xl/worksheets/sheet1.xml", change_sheet)
    if active_range_limit is not None:
        from src.phase1.datasets import excel_formulas

        monkeypatch.setattr(excel_formulas, "_MAX_ACTIVE_FORMULA_RANGES", active_range_limit)
        with pytest.raises(ValueError, match="formula range tracking"):
            _read_sheets(path)
        return
    rows = _read_sheets(path)[0][2]
    array, table, unrelated = rows[0][1]
    assert (array.formula, array.formula_kind, array.formula_ref, array.formula_anchor, array.cache_status) == (
        "=SUM(D1:D3)", "array", "A1:A3", "A1", "unverified",
    )
    assert (table.formula, table.formula_kind, table.formula_ref, table.formula_anchor, table.cache_status) == (
        None, "dataTable", "B1:B3", "B1", "unverified",
    )
    assert dict(table.formula_attributes) == {"t": "dataTable", "ref": "B1:B3", "r1": "D1", "dt2D": "0"}
    assert unrelated.cache_status is None
    assert [(cell.formula_kind, cell.formula_anchor, cell.cache_status) for _, cells in rows[1:3] for cell in cells[:2]] == [
        ("array", "A1", "unverified"), ("dataTable", "B1", "unverified"),
        ("array", "A1", "missing"), ("dataTable", "B1", "unverified"),
    ]
    assert [cell.formula for row in rows[1:3] for cell in row[1][:2]] == [None] * 4
    assert all(cell.cache_status is None for cell in rows[3][1])


def test_openxml_reports_hidden_chart_without_treating_it_as_a_worksheet(tmp_path):
    path = tmp_path / "chart.xlsx"
    workbook = openpyxl.Workbook()
    workbook.active.append(["first"])
    workbook.create_chartsheet("Chart").sheet_state = "hidden"
    workbook.create_sheet("Last").append(["last"])
    workbook.save(path)

    sheets = _read_sheets(path)
    assert [sheet[0] for sheet in sheets] == ["Sheet", "Chart", "Last"]
    assert sheets[1] == ("Chart", "hidden", [], "chartsheet")


def test_openxml_rejects_doctypes_in_consumed_worksheet_xml(tmp_path):
    source = tmp_path / "original.xlsx"
    path = tmp_path / "dtd.xlsx"
    workbook = openpyxl.Workbook()
    workbook.active.append(["ordinary"])
    workbook.save(source)
    _rewrite_part(source, path, "xl/worksheets/sheet1.xml", lambda xml: b"<!DOCTYPE worksheet>" + xml)

    with pytest.raises(ValueError, match="DTD"):
        _read_sheets(path)


def test_repository_xls_preserves_complete_district_sheet_and_two_empty_sheets():
    sheets = _read_sheets(FIXTURES / "NFHS_5_India_Districts_Factsheet_Data.xls")
    assert [sheet[0] for sheet in sheets] == ["Sheet1", "Sheet2", "Sheet3"]
    assert all(sheet[1] == "visible" for sheet in sheets)
    assert sheets[1:] == [("Sheet2", "visible", [], None), ("Sheet3", "visible", [], None)]
    rows = sheets[0][2]
    assert len(rows) == 708
    assert rows[-1][0] == 708
    assert rows[1][1][0].value == "Nicobars"
    assert (rows[1][1][5].type, rows[1][1][5].value) == ("decimal", "78.01")


def test_biff_catalog_preserves_hidden_nonworksheet_identity(tmp_path):
    source = (FIXTURES / "NFHS_5_India_Districts_Factsheet_Data.xls").read_bytes()
    boundsheet = b"\x85\x00\x0e\x00\xfe\x65\x0b\x00\x00\x00\x06\x00Sheet2"
    declared_hidden_chart = boundsheet[:8] + b"\x01\x02" + boundsheet[10:]
    assert source.count(boundsheet) == 1
    path = tmp_path / "chart.xls"
    path.write_bytes(source.replace(boundsheet, declared_hidden_chart))

    sheets = _read_sheets(path)
    assert [sheet[0] for sheet in sheets] == ["Sheet1", "Sheet2", "Sheet3"]
    assert sheets[1] == ("Sheet2", "hidden", [], "chartsheet")


def test_openxml_rejects_a_worksheet_without_a_sheet_data_element(tmp_path):
    source = tmp_path / "original.xlsx"
    path = tmp_path / "missing-data.xlsx"
    workbook = openpyxl.Workbook()
    workbook.save(source)
    _rewrite_part(source, path, "xl/worksheets/sheet1.xml", lambda xml: xml.replace(b"<sheetData></sheetData>", b""))

    with pytest.raises(ValueError, match="sheet data"):
        _read_sheets(path)


def test_openxml_rejects_an_oversized_single_cell_text_node(tmp_path):
    source = tmp_path / "original.xlsx"
    path = tmp_path / "oversized-cell.xlsx"
    workbook = openpyxl.Workbook()
    workbook.active.append(["ordinary"])
    workbook.save(source)
    _rewrite_part(source, path, "xl/worksheets/sheet1.xml", lambda xml: xml.replace(b"ordinary", b"a" * 2**21))

    with pytest.raises(ValueError, match="XML element"):
        _read_sheets(path)


@pytest.mark.parametrize("suffix", ["xlsx", "xls"])
def test_invalid_excel_container_is_a_value_error(tmp_path, suffix):
    path = tmp_path / f"invalid.{suffix}"
    if suffix == "xlsx":
        with ZipFile(path, "w") as container:
            container.writestr("unrelated.txt", "ordinary")
    else:
        path.write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 512)
    with pytest.raises(ValueError):
        _read_sheets(path)


def test_openxml_bounds_shared_formula_translation_state(tmp_path, monkeypatch):
    from src.phase1.datasets import excel_formulas

    monkeypatch.setattr(excel_formulas, "_MAX_SHARED_FORMULA_GROUPS", 1)
    path = tmp_path / "limited.xlsx"
    source = tmp_path / "original.xlsx"
    workbook = openpyxl.Workbook()
    workbook.active.append(["=A8", "=B8"])
    workbook.save(source)
    _rewrite_part(source, path, "xl/worksheets/sheet1.xml", lambda xml: xml.replace(
        b"<f>A8</f>", b'<f t="shared" si="0" ref="A1:A2">A8</f>',
    ).replace(b"<f>B8</f>", b'<f t="shared" si="1" ref="B1:B2">B8</f>'))

    with pytest.raises(ValueError, match="shared formula translation"):
        _read_sheets(path)


def test_repository_xlsx_preserves_all_ten_sheets():
    sheets = _read_sheets(FIXTURES / "sample.xlsx")
    assert [name for name, *_ in sheets] == [f"Sheet{index}" for index in range(1, 11)]
    assert [row[0][0] for _, _, row, _ in sheets] == [1] * 10
    assert str(sheets[-1][2][0][1][1].value) == "100"
