"""Validate immutable Phase 1 artifacts without reparsing the source."""

import json
from dataclasses import dataclass
from hashlib import file_digest, sha256
from pathlib import Path
from typing import Iterator

from .contracts import DatasetManifest, RowRecord
from .profile import schema_digest


def stable_id(*fields: str) -> str:
    return sha256(json.dumps(fields, ensure_ascii=True, separators=(",", ":")).encode()).hexdigest()


def _digest(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or nonlocal dataset artifact: {path.name}")
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


@dataclass(frozen=True, slots=True)
class DatasetArtifact:
    directory: Path
    manifest: DatasetManifest

    @property
    def markdown(self) -> str:
        return (self.directory / "dataset.md").read_text(encoding="utf-8")

    def iter_records(self, sheet_id: str) -> Iterator[RowRecord]:
        sheet = next((s for s in self.manifest.sheets if s.sheet_id == sheet_id), None)
        if sheet is None:
            raise ValueError("Unknown dataset sheet")
        last_row = record_count = data_count = 0
        with (self.directory / sheet.records_path).open("rb") as stream:
            for line in stream:
                rec = RowRecord.model_validate_json(line)
                expected_kind = "header" if rec.source_row == sheet.header_row else "record"
                if (rec.row_id != f"{sheet_id}:r{rec.source_row}" or rec.source_row <= last_row
                        or rec.kind != expected_kind or len(rec.cells) > len(sheet.columns)):
                    raise ValueError("Dataset row identity or schema mismatch")
                last_row = rec.source_row
                record_count += 1
                data_count += rec.kind == "record"
                yield rec
        if record_count != sheet.record_count or data_count != sheet.row_count:
            raise ValueError("Dataset record coverage mismatch")

    def ordered_blocks(self) -> tuple[dict, ...]:
        return tuple({
            "id": sheet.sheet_id,
            "type": "table",
            "sheet_name": sheet.name,
            "headers": [self.manifest.display_column_name(column, sheet) for column in sheet.columns],
            "row_count": sheet.row_count,
            "dataset_source": self.manifest.reference_for(sheet).model_dump(mode="json"),
        } for sheet in self.manifest.sheets)


def load_dataset(
    directory: Path, *, workspace_id: str, document_id: str, source_version: str,
) -> DatasetArtifact:
    """Load a source-bound artifact and verify its schema and file checksums."""
    manifest_path = directory / "dataset.json"
    if directory.is_symlink() or manifest_path.is_symlink():
        raise ValueError("Dataset artifact must be local to its storage directory")
    raw_manifest = json.loads(manifest_path.read_bytes())
    version = raw_manifest.get("schema_version")
    if version == 1:
        raise ValueError(
            "Legacy dataset artifact schema_version=1 is no longer supported; regenerate the artifact "
            "from the original source using extract_dataset(..., header_policy=...)."
        )
    if version != 2:
        raise ValueError(
            f"Unsupported dataset artifact schema_version={version!r}; expected 2. "
            "Regenerate the artifact from the original source."
        )
    manifest = DatasetManifest.model_validate(raw_manifest)
    if (manifest.workspace_id, manifest.document_id, manifest.source_version) != (
        workspace_id, document_id, source_version,
    ) or manifest.dataset_id != stable_id(workspace_id, document_id):
        raise ValueError("Dataset identity does not match the requested workspace, document and version")
    policies_key = json.dumps(
        sorted(manifest.sheet_header_policies.items()), ensure_ascii=True, separators=(",", ":"),
    )
    expected_id = stable_id(manifest.dataset_id, source_version, manifest.source_sha256, manifest.filename,
                            str(manifest.schema_version), manifest.header_policy, policies_key,
                            str(manifest.schema_authorized), str(manifest.include_samples))
    if manifest.artifact_id != expected_id:
        raise ValueError("Dataset artifact identity mismatch")

    if (_digest(directory / "dataset.md") != manifest.descriptor_sha256
            or _digest(directory / "index.md") != manifest.index_sha256):
        raise ValueError("Dataset descriptor integrity mismatch")
    if {path.name for path in directory.glob("sheet-*.jsonl")} != {s.records_path for s in manifest.sheets}:
        raise ValueError("Dataset sheet inventory integrity mismatch")
    for index, sheet in enumerate(manifest.sheets, 1):
        if (sheet.source_sheet != index or sheet.sheet_id != f"{manifest.dataset_id}:s{index}"
                or sheet.records_path != f"sheet-{index}.jsonl"):
            raise ValueError("Dataset sheet identity mismatch")
        if sheet.schema_sha256 != schema_digest(sheet.columns):
            raise ValueError("Dataset schema integrity mismatch")
        if sheet.records_sha256 != _digest(directory / sheet.records_path):
            raise ValueError("Dataset records integrity mismatch")
    return DatasetArtifact(directory, manifest)
