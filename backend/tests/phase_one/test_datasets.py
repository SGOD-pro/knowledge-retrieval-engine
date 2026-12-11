import json
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256

import pytest
import yaml

from phase1.datasets import extract_dataset, load_dataset


def test_csv_keeps_ragged_records_and_exact_typed_values(tmp_path):
    source = tmp_path / "unseen.csv"
    source.write_text(
        'Name,Reading,Reading,Code,Percent\n'
        'Alice,1234567890.12345678901234567890,9007199254740993,001,12.5%\n'
        '"Bob\nSmith",,,true\n'
        ',3,4,,10%\n',
        encoding="utf-8",
    )
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                               header_policy="first_row")
    manifest = artifact.manifest
    sheet = manifest.sheets[0]
    rows = list(artifact.iter_records(sheet.sheet_id))
    assert [(row.source_row, row.kind) for row in rows] == [(1, "header"), (2, "record"), (3, "record"), (5, "record")]
    assert [column.name for column in sheet.columns] == ["Name", "Reading", "Reading", "Code", "Percent"]
    assert artifact.ordered_blocks()[0]["headers"] == ["Name", "Reading", "Reading", "Code", "Percent"]
    assert "Name" in artifact.markdown
    assert len({column.column_id for column in sheet.columns}) == 5
    assert len({row.row_id for row in rows}) == 4
    assert rows[1].cells[1].value == "1234567890.12345678901234567890"
    assert rows[1].cells[2].value == "9007199254740993"
    assert rows[1].cells[3].type == "string"
    assert rows[1].cells[4].value == "0.125"
    assert rows[2].cells[1].value == ""
    assert len(rows[2].cells) == 4
    assert rows[2].cells[3].value is True
    assert sheet.columns[4].null_count == 1
    assert sheet.columns[1].empty_string_count == 1
    assert sheet.columns[4].units == ("%",)
    assert sheet.row_count == 3
    assert sheet.record_count == 4
    assert sheet.header_detection == "confirmed"
    assert sheet.coverage == "complete"
    assert manifest.source_sha256 == sha256(source.read_bytes()).hexdigest()
    assert "Alice" not in artifact.markdown
    frontmatter = yaml.safe_load(artifact.markdown.split("---\n", 2)[1])
    assert frontmatter["type"] == "Dataset"
    assert frontmatter["x-kre-manifest"] == "dataset.json"
    okf_index = (artifact.directory / "index.md").read_text(encoding="utf-8")
    assert yaml.safe_load(okf_index.split("---\n", 2)[1]) == {"okf_version": "0.3"}
    assert "[Dataset descriptor](dataset.md)" in okf_index

    source.rename(tmp_path / "original-source.dat")
    restored = load_dataset(artifact.directory, workspace_id="ws", document_id="doc",
                            source_version=manifest.source_version)
    assert restored.manifest == manifest
    assert list(restored.iter_records(sheet.sheet_id)) == rows


def test_csv_ambiguous_header_retains_all_records_and_sample_serialization_is_safe(tmp_path):
    source = tmp_path / "unseen.csv"
    source.write_text('"<script>alert(1)</script>","---","[click](https://example.invalid)"\nA,B,C\n')
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                               include_samples=True)
    sheet = artifact.manifest.sheets[0]
    assert sheet.header_row is None
    assert sheet.row_count == 2
    assert [row.cells[0].value for row in artifact.iter_records(sheet.sheet_id)] == [
        "<script>alert(1)</script>", "A",
    ]
    assert "## Authorized sample rows" in artifact.markdown
    assert "\n<script" not in artifact.markdown
    assert "\n[click]" not in artifact.markdown
    assert artifact.markdown.count("\n---\n") == 1


def test_source_title_keeps_yaml_valid_for_control_characters(tmp_path):
    source = tmp_path / "report\x7f\x85\u2028🌱.csv"
    source.write_text("name,n\ntest,1\n", encoding="utf-8")
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc")
    yml = artifact.markdown.split("---\n", 2)[1]
    assert yaml.safe_load(yml)["title"] == source.name


def test_descriptor_withholds_inferred_labels_that_could_be_data(tmp_path):
    source = tmp_path / "headerless.csv"
    source.write_text("Jane Patient,pending\nJohn Patient,17\n", encoding="utf-8")
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc")
    sheet = artifact.manifest.sheets[0]
    assert sheet.header_row is None
    assert sheet.row_count == 2 and sheet.record_count == 2
    assert sheet.header_detection == "inferred"
    assert sheet.coverage == "partial" and artifact.manifest.coverage == "partial"
    assert "header_uncertain" in sheet.limitations
    assert "Jane Patient" not in artifact.markdown
    assert artifact.ordered_blocks()[0]["headers"] == ["Column 1", "Column 2"]
    rows = list(artifact.iter_records(sheet.sheet_id))
    assert [(r.source_row, r.kind) for r in rows] == [(1, "record"), (2, "record")]
    assert rows[0].cells[0].value == "Jane Patient"
    authorized = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                                 include_samples=True)
    assert "Jane Patient" in authorized.markdown and authorized.directory != artifact.directory
    assert authorized.ordered_blocks()[0]["headers"] == ["Column 1", "Column 2"]


def test_same_version_retry_and_workspace_isolation(tmp_path):
    source = tmp_path / "records.csv"
    source.write_text("name,n\nA,1\nB,2\n")
    out = tmp_path / "out"

    def extract(workspace):
        return extract_dataset(source, out, workspace_id=workspace, document_id="same", source_version="v1")

    with ThreadPoolExecutor(max_workers=3) as pool:
        first, retry, other = list(pool.map(extract, ("tenant-a", "tenant-a", "tenant-b")))
    assert first.directory == retry.directory
    assert first.manifest == retry.manifest
    assert first.markdown == retry.markdown
    assert first.manifest.dataset_id != other.manifest.dataset_id
    assert first.directory != other.directory
    independent = extract_dataset(source, tmp_path / "independent", workspace_id="tenant-a", document_id="same",
                                  source_version="v1")
    for file in first.directory.iterdir():
        assert file.read_bytes() == (independent.directory / file.name).read_bytes()
    with pytest.raises(ValueError, match="identity"):
        load_dataset(first.directory, workspace_id="tenant-b", document_id="same", source_version="v1")

    slab = first.directory / first.manifest.sheets[0].records_path
    with slab.open("ab") as stream:
        stream.write(b"{}\n")
    with pytest.raises(ValueError, match="integrity"):
        load_dataset(first.directory, workspace_id="tenant-a", document_id="same", source_version="v1")


@pytest.mark.parametrize("contents", [b'a,b\n1,"unterminated\n', b"a,b\nlate\x00data,2\n"])
def test_invalid_csv_never_publishes_a_manifest(tmp_path, contents):
    source = tmp_path / "bad.csv"
    source.write_bytes(contents)
    out = tmp_path / "out"
    with pytest.raises(ValueError):
        extract_dataset(source, out, workspace_id="ws", document_id="doc")
    assert list(out.rglob("dataset.json")) == []


def test_source_integrity_and_empty_csv_records(tmp_path):
    source = tmp_path / "sparse.csv"
    source.write_bytes(b"a,reading\nA,1\n\nB,2\n")
    out = tmp_path / "out"
    with pytest.raises(ValueError, match="source digest"):
        extract_dataset(source, out, workspace_id="ws", document_id="doc", expected_sha256="0" * 64)
    artifact = extract_dataset(source, out, workspace_id="ws", document_id="doc", header_policy="first_row")
    sheet = artifact.manifest.sheets[0]
    assert sheet.row_count == 3
    assert sheet.columns[1].null_count == 1
    assert len((artifact.directory / "dataset.json").read_bytes()) < 8192
    assert json.loads((artifact.directory / "dataset.json").read_bytes())["schema_version"] == 2


def test_expanded_record_budget_fails_before_publication(tmp_path, monkeypatch):
    from phase1.datasets import profile

    monkeypatch.setattr(profile, "_MAX_EXPANDED_ROW_CHARS", 20)
    source = tmp_path / "expanded.csv"
    source.write_text("letter,number\na,12345678901234567890\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Expanded dataset row"):
        extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc")
    assert list((tmp_path / "out").rglob("dataset.json")) == []


def test_csv_header_can_be_supported_beyond_the_first_ragged_row(tmp_path):
    source = tmp_path / "ragged-start.csv"
    source.write_text("code,value,unit\na,1\nb,2,m\n", encoding="utf-8")
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                               header_policy="first_row")
    sheet = artifact.manifest.sheets[0]
    assert sheet.header_row == 1 and sheet.row_count == 2 and sheet.record_count == 3
    assert sheet.columns[2].name == "unit" and sheet.columns[2].null_count == 1


def test_workbook_manifest_retains_formulas_nulls_and_empty_sheets(tmp_path):
    from openpyxl import Workbook

    source = tmp_path / "new.xlsx"
    workbook = Workbook()
    workbook.active.append(["Name", "Amount", "Optional", "Derived"])
    workbook.active.append(["A", 2, None, "=B2*10"])
    workbook.active.append(["B", 3, "", "=B3*10"])
    workbook.create_sheet("Unpopulated").sheet_state = "hidden"
    workbook.save(source)
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                               include_samples=True, header_policy="first_row")
    populated, empty = artifact.manifest.sheets
    assert populated.formula_availability == "source_metadata"
    assert populated.formula_cells == populated.formula_cache_missing == 2
    assert populated.formula_cache_unverified == 0
    assert populated.columns[2].null_count == populated.columns[2].empty_string_count == 1
    assert empty.visibility == "hidden" and empty.row_count == 0 and empty.coverage == "complete"
    data = list(artifact.iter_records(populated.sheet_id))
    assert data[1].cells[3].formula == "=B2*10"
    assert data[1].cells[3].value is None
    assert "Authorized sample rows" not in artifact.markdown
    assert artifact.manifest.reference_for(populated).total_rows == 2

    cropped_manifest = artifact.manifest.model_copy(update={"sheets": (populated,)})
    (artifact.directory / "dataset.json").write_text(cropped_manifest.model_dump_json())
    with pytest.raises(ValueError, match="sheet inventory integrity"):
        load_dataset(artifact.directory, workspace_id="ws", document_id="doc",
                     source_version=artifact.manifest.source_version)


def test_large_csv_writes_complete_record_stream(tmp_path):
    source = tmp_path / "large.csv"
    with source.open("w", encoding="utf-8", newline="") as stream:
        stream.write("device,reading\n")
        for number in range(30_000):
            stream.write(f"sensor-{number},{number}.0123456789\n")
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="large",
                               header_policy="first_row")
    sheet = artifact.manifest.sheets[0]
    assert sheet.row_count == 30_000 and sheet.record_count == 30_001
    assert len(artifact.markdown) < 4096
    seen = 0
    for row in artifact.iter_records(sheet.sheet_id):
        seen += 1
    assert seen == 30_001
    assert row.cells[1].value == "29999.0123456789"


def test_schema_visibility_separated_from_sample_authorization_and_sensitive_values(tmp_path):
    source = tmp_path / "patients.csv"
    source.write_text("PatientName,SSN,Balance\nAlice Secret,123-45-6789,500\n", encoding="utf-8")

    okf_default = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                                  header_policy="first_row")
    assert okf_default.ordered_blocks()[0]["headers"] == ["PatientName", "SSN", "Balance"]
    assert "PatientName" in okf_default.markdown
    assert "SSN" in okf_default.markdown
    assert "Alice Secret" not in okf_default.markdown
    assert "123-45-6789" not in okf_default.markdown

    withheld_schema = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                                      header_policy="first_row", schema_authorized=False)
    assert withheld_schema.directory != okf_default.directory
    assert withheld_schema.ordered_blocks()[0]["headers"] == ["Column 1", "Column 2", "Column 3"]
    assert "PatientName" not in withheld_schema.markdown
    assert "Confirmed schema labels are withheld" in withheld_schema.markdown


def test_all_text_and_explicit_header_none_policies_preserve_all_physical_rows(tmp_path):
    source = tmp_path / "countries.csv"
    source.write_text("Country,Capital\nIndia,New Delhi\nFrance,Paris\n", encoding="utf-8")

    auto_artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc")
    auto_sheet = auto_artifact.manifest.sheets[0]
    assert auto_sheet.header_detection == "unresolved"
    assert auto_sheet.header_row is None
    assert auto_sheet.row_count == 3 and auto_sheet.record_count == 3
    assert auto_sheet.coverage == "partial"
    assert "Country" not in auto_artifact.markdown
    assert auto_artifact.ordered_blocks()[0]["headers"] == ["Column 1", "Column 2"]

    none_artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                                    header_policy="none")
    none_sheet = none_artifact.manifest.sheets[0]
    assert none_sheet.header_detection == "none"
    assert none_sheet.header_row is None
    assert none_sheet.row_count == 3 and none_sheet.record_count == 3
    assert none_sheet.coverage == "complete"
    assert "header_uncertain" not in none_sheet.limitations

    confirmed_artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                                         header_policy="first_row")
    confirmed_sheet = confirmed_artifact.manifest.sheets[0]
    assert confirmed_sheet.header_detection == "confirmed"
    assert confirmed_sheet.header_row == 1
    assert confirmed_sheet.row_count == 2 and confirmed_sheet.record_count == 3
    assert confirmed_sheet.coverage == "complete"
    assert confirmed_artifact.ordered_blocks()[0]["headers"] == ["Country", "Capital"]
    assert "India" not in confirmed_artifact.markdown


def test_duplicate_headers_and_multi_sheet_workbook_policies(tmp_path):
    from openpyxl import Workbook

    source = tmp_path / "multi.xlsx"
    wb = Workbook()
    ws1 = wb.active
    ws1.title = "Metrics"
    ws1.append(["Score", "Score", "Note"])
    ws1.append([10, 20, "ok"])
    ws2 = wb.create_sheet("HeaderlessMixed")
    ws2.append(["Jane Patient", "pending"])
    ws2.append(["John Patient", 17])
    wb.create_sheet("Blank")
    wb.save(source)

    auto_artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="wb")
    assert auto_artifact.manifest.coverage == "partial"
    m_auto, h_auto, b_auto = auto_artifact.manifest.sheets
    assert m_auto.header_detection == "inferred" and m_auto.row_count == 2 and m_auto.record_count == 2
    assert h_auto.header_detection == "inferred" and h_auto.row_count == 2 and h_auto.record_count == 2
    assert b_auto.header_detection == "empty" and b_auto.row_count == 0 and b_auto.record_count == 0

    confirmed_artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="wb",
                                         header_policy="first_row")
    m_conf = confirmed_artifact.manifest.sheets[0]
    assert m_conf.header_detection == "confirmed"
    assert m_conf.row_count == 1 and m_conf.record_count == 2
    assert confirmed_artifact.ordered_blocks()[0]["headers"] == ["Score", "Score", "Note"]
    assert len({col.column_id for col in m_conf.columns}) == 3


def test_per_sheet_header_policies_and_unknown_sheet_rejection(tmp_path):
    from openpyxl import Workbook

    source = tmp_path / "mixed_sheets.xlsx"
    wb = Workbook()
    ws1 = wb.active
    ws1.title = "Metrics"
    ws1.append(["Metric", "Score"])
    ws1.append(["latency", 12])
    ws2 = wb.create_sheet("Headerless")
    ws2.append(["Jane Patient", "pending"])
    ws2.append(["John Patient", 17])
    wb.save(source)

    artifact = extract_dataset(
        source,
        tmp_path / "out",
        workspace_id="ws",
        document_id="wb",
        header_policy="auto",
        sheet_header_policies={"Metrics": "first_row", "Headerless": "none"},
    )
    metrics, headerless = artifact.manifest.sheets
    assert metrics.header_policy == "first_row" and metrics.header_detection == "confirmed"
    assert metrics.row_count == 1 and metrics.record_count == 2
    assert headerless.header_policy == "none" and headerless.header_detection == "none"
    assert headerless.row_count == 2 and headerless.record_count == 2
    assert artifact.manifest.coverage == "complete"
    blocks = artifact.ordered_blocks()
    assert blocks[0]["headers"] == ["Metric", "Score"]
    assert blocks[1]["headers"] == ["Column 1", "Column 2"]
    assert "Jane Patient" not in artifact.markdown

    with pytest.raises(ValueError, match="Unknown sheet header policy"):
        extract_dataset(
            source,
            tmp_path / "out",
            workspace_id="ws",
            document_id="wb",
            sheet_header_policies={"DoesNotExist": "first_row"},
        )


def test_legacy_schema_v1_artifact_is_rejected_with_regeneration_guidance(tmp_path):
    from phase1.datasets.artifact import stable_id

    source = tmp_path / "legacy.csv"
    source.write_text("Name,Value\nAlice,1\n", encoding="utf-8")
    current = extract_dataset(
        source, tmp_path / "out", workspace_id="ws", document_id="doc", header_policy="first_row",
    )
    legacy_dir = tmp_path / "legacy_v1"
    legacy_dir.mkdir()
    for path in current.directory.iterdir():
        (legacy_dir / path.name).write_bytes(path.read_bytes())

    legacy_manifest = json.loads((legacy_dir / "dataset.json").read_bytes())
    legacy_manifest["schema_version"] = 1
    legacy_manifest.pop("header_policy", None)
    legacy_manifest.pop("sheet_header_policies", None)
    legacy_manifest.pop("schema_authorized", None)
    legacy_manifest["sheets"][0].pop("header_policy", None)
    legacy_manifest["artifact_id"] = stable_id(
        legacy_manifest["dataset_id"],
        legacy_manifest["source_version"],
        legacy_manifest["source_sha256"],
        legacy_manifest["filename"],
        "1",
        str(legacy_manifest["include_samples"]),
    )
    (legacy_dir / "dataset.json").write_text(json.dumps(legacy_manifest), encoding="utf-8")

    with pytest.raises(ValueError, match=r"schema_version=1.*regenerate"):
        load_dataset(
            legacy_dir,
            workspace_id="ws",
            document_id="doc",
            source_version=legacy_manifest["source_version"],
        )
