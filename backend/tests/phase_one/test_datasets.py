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
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc")
    manifest = artifact.manifest
    sheet = manifest.sheets[0]
    rows = list(artifact.iter_records(sheet.sheet_id))
    assert [(row.source_row, row.kind) for row in rows] == [(1, "header"), (2, "record"), (3, "record"), (5, "record")]
    assert [column.name for column in sheet.columns] == ["Name", "Reading", "Reading", "Code", "Percent"]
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
    assert sheet.record_count == 2 and sheet.header_detection == "inferred"
    assert "Jane Patient" not in artifact.markdown
    assert artifact.ordered_blocks()[0]["headers"] == ["Column 1", "Column 2"]
    assert list(artifact.iter_records(sheet.sheet_id))[0].cells[0].value == "Jane Patient"
    authorized = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc",
                                 include_samples=True)
    assert "Jane Patient" in authorized.markdown and authorized.directory != artifact.directory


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
    artifact = extract_dataset(source, out, workspace_id="ws", document_id="doc")
    sheet = artifact.manifest.sheets[0]
    assert sheet.row_count == 3
    assert sheet.columns[1].null_count == 1
    assert len((artifact.directory / "dataset.json").read_bytes()) < 8192
    assert json.loads((artifact.directory / "dataset.json").read_bytes())["schema_version"] == 1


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
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="doc")
    sheet = artifact.manifest.sheets[0]
    assert sheet.header_row == 1 and sheet.row_count == 2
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
                               include_samples=True)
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
    artifact = extract_dataset(source, tmp_path / "out", workspace_id="ws", document_id="large")
    sheet = artifact.manifest.sheets[0]
    assert sheet.row_count == 30_000
    assert len(artifact.markdown) < 4096
    seen = 0
    for row in artifact.iter_records(sheet.sheet_id):
        seen += 1
    assert seen == 30_001
    assert row.cells[1].value == "29999.0123456789"
