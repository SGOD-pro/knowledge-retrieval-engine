"""S3 staging and publication for deterministic tabular artifacts."""

from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Mapping
from uuid import NAMESPACE_URL, uuid5

from aws.s3 import S3Client, S3ObjectMetadata
from phase1.datasets import DatasetArtifact, HeaderPolicy, extract_dataset
from phase1.ingestion.validation import sanitize_filename, validate_s3_upload_binding


@dataclass(frozen=True, slots=True)
class ExtractedS3Dataset:
    artifact: DatasetArtifact
    source: S3ObjectMetadata


def extract_s3_dataset(
    storage: S3Client,
    output_root: Path,
    *,
    bucket: str,
    key: str,
    workspace_id: str | None,
    document_id: str | None,
    max_bytes: int,
    source_version: str | None = None,
    expected_sha256: str | None = None,
    header_policy: HeaderPolicy = "auto",
    sheet_header_policies: Mapping[str | int, HeaderPolicy] | None = None,
    schema_authorized: bool = True,
    include_samples: bool = False,
) -> ExtractedS3Dataset:
    """Extract from a bounded private copy of the source object."""
    parts = key.split("/")
    if len(parts) not in (4, 5) or parts[0] != "uploads" or key != PurePosixPath(key).as_posix():
        raise ValueError("Tabular source key does not match the upload layout")
    workspace_id = parts[1] if workspace_id is None else workspace_id
    document_id = parts[2] if document_id is None else document_id
    filename = validate_s3_upload_binding(
        workspace_id=workspace_id, document_id=document_id, filename=parts[-1],
        s3_key=key, s3_bucket=bucket, expected_bucket=storage.bucket_name,
    )
    with TemporaryDirectory(prefix="phase1-source-") as temporary:
        source = Path(temporary) / filename
        metadata = storage.download_to_file(key, source, bucket_name=bucket, max_bytes=max_bytes)
        with source.open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        upload_version = str(uuid5(NAMESPACE_URL, f"ver:{workspace_id}:{digest}"))
        if expected_sha256 is None and source_version not in (None, digest, upload_version):
            raise ValueError("The dataset source version does not match the upload. Supply its verified SHA-256.")
        artifact = extract_dataset(
            source,
            output_root,
            workspace_id=workspace_id,
            document_id=document_id,
            source_version=upload_version if source_version is None else source_version,
            expected_sha256=digest if expected_sha256 is None else expected_sha256,
            include_samples=include_samples,
            header_policy=header_policy,
            sheet_header_policies=sheet_header_policies,
            schema_authorized=schema_authorized,
        )
        return ExtractedS3Dataset(artifact, metadata)


def publish_s3_dataset(storage: S3Client, artifact: DatasetArtifact) -> str:
    """Upload an immutable artifact's files and publish its manifest last."""
    manifest = artifact.manifest
    workspace_id = sanitize_filename(manifest.workspace_id)
    document_id = sanitize_filename(manifest.document_id)
    prefix = f"dataset_artifacts/{workspace_id}/{document_id}/{manifest.artifact_id}"
    content_types = {
        ".md": "text/markdown; charset=utf-8",
        ".jsonl": "application/x-ndjson",
        ".json": "application/json",
    }
    filenames = ("dataset.md", "index.md", *(sheet.records_path for sheet in manifest.sheets), "dataset.json")
    for filename in filenames:
        path = artifact.directory / filename
        with path.open("rb") as stream:
            storage.put(f"{prefix}/{filename}", stream, content_type=content_types[path.suffix])
    return f"{prefix}/dataset.json"
