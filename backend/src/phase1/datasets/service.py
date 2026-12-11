"""Stream structured data to an atomic, versioned Phase 1 artifact."""

import codecs
import errno
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal, cast

from config import settings
from phase1.ingestion.validation import sanitize_filename

from .artifact import DatasetArtifact, load_dataset, stable_id
from .contracts import DatasetManifest, HeaderPolicy, WorkbookFormat
from .csv_source import csv_rows
from .descriptor import INDEX, render_descriptor
from .profile import MAX_DESCRIPTOR_SAMPLE_ROWS, MAX_PROFILE_COLUMNS, MAX_RECORD_ARTIFACT_BYTES, profile_sheet

TABULAR_EXTENSIONS = frozenset({".csv", ".xls", ".xlsx", ".xlsm"})
Encoding = Literal["utf-8", "utf-8-sig", "latin-1"]


def _snapshot(source: Path, copy: Path, *, csv: bool) -> tuple[str, int, Encoding | None]:
    digest = sha256()
    size = 0
    validate_utf8 = codecs.getincrementaldecoder("utf-8")() if csv else None
    encoding: Encoding | None = "utf-8" if csv else None
    limit = settings.PDF_MAX_SIZE_BYTES
    if source.stat().st_size > limit:
        raise ValueError(f"Dataset source exceeds the upload size limit ({limit} bytes)")
    with source.open("rb") as incoming, copy.open("xb") as stable:
        while block := incoming.read(64 * 1024):
            if size == 0 and csv and block.startswith(codecs.BOM_UTF8):
                encoding = "utf-8-sig"
            size += len(block)
            if size > limit:
                raise ValueError(f"Dataset source exceeds the upload size limit ({limit} bytes)")
            if csv and b"\x00" in block:
                raise ValueError("CSV contains binary null bytes")
            if validate_utf8 is not None:
                try:
                    validate_utf8.decode(block)
                except UnicodeDecodeError:
                    validate_utf8 = None
                    encoding = "latin-1"
            digest.update(block)
            stable.write(block)
    if validate_utf8 is not None:
        try:
            validate_utf8.decode(b"", final=True)
        except UnicodeDecodeError:
            encoding = "latin-1"
    if size == 0:
        raise ValueError("Dataset source is empty")
    return digest.hexdigest(), size, encoding


def extract_dataset(
    path: Path, output_root: Path, *, workspace_id: str, document_id: str,
    source_version: str | None = None, expected_sha256: str | None = None,
    include_samples: bool = False, header_policy: HeaderPolicy = "auto",
    schema_authorized: bool = True,
) -> DatasetArtifact:
    """Produce an immutable descriptor, typed row streams and a source-bound manifest.

    Sample export must be authorized by the caller. Upload entry points keep it disabled.
    """
    if not workspace_id.strip() or not document_id.strip() or (source_version is not None and not source_version.strip()):
        raise ValueError("Dataset extraction needs workspace, document and valid source version identity")
    filename = sanitize_filename(path.name)
    suffix = path.suffix.lower()
    if suffix not in TABULAR_EXTENSIONS:
        raise ValueError(f"Unsupported dataset extension: {suffix}")
    source_format = cast(WorkbookFormat, suffix[1:])
    dataset_id = stable_id(workspace_id, document_id)
    parent = output_root / stable_id(workspace_id) / dataset_id
    parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(prefix=".extract-", dir=parent) as temporary:
        stage = Path(temporary)
        source = stage / f"source{suffix}"
        digest, size, encoding = _snapshot(path, source, csv=suffix == ".csv")
        if expected_sha256 is not None and digest != expected_sha256:
            raise ValueError("Dataset source digest does not match the validated upload")
        version = source_version or digest
        artifact_id = stable_id(dataset_id, version, digest, filename, "1", header_policy,
                                str(schema_authorized), str(include_samples))
        target = parent / artifact_id
        if not target.exists():
            if encoding is not None:
                sheets = nullcontext(iter(((Path(filename).stem, "visible", csv_rows(source, encoding), None),)))
            else:
                from .excel import excel_sheets

                sheets = excel_sheets(source)

            profiles = []
            samples = {}
            columns_remaining = MAX_PROFILE_COLUMNS
            record_bytes_remaining = MAX_RECORD_ARTIFACT_BYTES
            samples_remaining = MAX_DESCRIPTOR_SAMPLE_ROWS if include_samples else 0
            with sheets as inputs:
                for index, (name, visibility, rows, unavailable) in enumerate(inputs, 1):
                    profile, sample, record_bytes = profile_sheet(
                        stage, dataset_id, index, name, visibility, rows, unavailable, source_format,
                        samples_remaining, columns_remaining, record_bytes_remaining,
                        header_policy=header_policy,
                    )
                    profiles.append(profile)
                    columns_remaining -= len(profile.columns)
                    record_bytes_remaining -= record_bytes
                    if sample:
                        samples[profile.sheet_id] = sample
                        samples_remaining -= len(sample)
            source.unlink()
            limitations = ["csv_null_convention"] if encoding is not None else []
            if encoding == "latin-1":
                limitations.append("latin1_fallback")
            manifest = DatasetManifest(
                workspace_id=workspace_id, document_id=document_id, dataset_id=dataset_id, artifact_id=artifact_id,
                source_version=version, source_sha256=digest, source_bytes=size, format=source_format, filename=filename,
                encoding=encoding, coverage="partial" if any(s.coverage != "complete" for s in profiles) else "complete",
                limitations=tuple(limitations), header_policy=header_policy,
                schema_authorized=schema_authorized, include_samples=include_samples, sheets=tuple(profiles),
                descriptor_sha256="0" * 64, index_sha256="0" * 64,
            )
            descriptor = render_descriptor(manifest, samples).encode("utf-8")
            index_bytes = INDEX.encode("utf-8")
            (stage / "dataset.md").write_bytes(descriptor)
            (stage / "index.md").write_bytes(index_bytes)
            manifest = manifest.model_copy(update={
                "descriptor_sha256": sha256(descriptor).hexdigest(),
                "index_sha256": sha256(index_bytes).hexdigest(),
            })
            (stage / "dataset.json").write_text(manifest.model_dump_json(indent=2) + "\n", encoding="utf-8")
            try:
                stage.rename(target)
            except OSError as exc:
                if exc.errno not in {errno.EEXIST, errno.ENOTEMPTY}:
                    raise
        return load_dataset(target, workspace_id=workspace_id, document_id=document_id, source_version=version)
