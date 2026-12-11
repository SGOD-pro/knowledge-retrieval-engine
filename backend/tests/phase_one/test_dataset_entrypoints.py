"""Exercise tabular Phase 1 entry points without external storage or models."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

from botocore.exceptions import ClientError
import pytest

import main
from aws.s3 import S3Client
from config import settings
from phase1.datasets import extract_dataset
from phase1.extraction.service import DocumentExtractor
from phase1.ingestion.datasets import publish_s3_dataset
from phase1.ingestion.upload import DocumentUploadService


_CSV = b"Name,Value\nrow-content-not-for-markdown,2\n"
_BUCKET = "private-bucket"
_KEY = "uploads/workspace/document/sales.csv"


class _Storage:
    def __init__(self, key=_KEY, body=_CSV, *, fail_on=None):
        self.objects = {key: body}
        self.events = []
        self.reads = []
        self.fail_on = fail_on

    def s3(self):
        return self

    def dynamodb(self):
        return self

    def head_object(self, *, Bucket, Key):
        assert Bucket == _BUCKET
        return {"ContentLength": len(self.objects[Key]), "ContentType": "text/csv"}

    def get_object(self, *, Bucket, Key):
        self.reads.append((Bucket, Key))
        return {**self.head_object(Bucket=Bucket, Key=Key), "Body": BytesIO(self.objects[Key])}

    def put_object(self, *, Bucket, Key, Body, **parameters):
        assert Bucket == _BUCKET
        assert "ACL" not in parameters
        if Key.endswith(self.fail_on or "\x00"):
            raise ClientError({"Error": {"Code": "AccessDenied"}}, "PutObject")
        self.objects[Key] = Body.read() if hasattr(Body, "read") else Body
        self.events.append(Key)
        return {}

    def put_item(self, *, TableName, Item):
        self.events.append(Item)


def _complete(storage, *, filename="sales.csv", key=_KEY):
    service = DocumentUploadService(bucket_name=_BUCKET, table_name="docs", aws_client=storage)
    return service.complete_upload("workspace", "document", filename, key)


def test_tabular_upload_links_manifest_after_artifacts_are_written():
    storage = _Storage()

    record = _complete(storage)

    manifest_key = record.get("dataset_manifest_key")
    assert manifest_key is not None
    assert manifest_key.startswith("dataset_artifacts/workspace/document/")
    manifest = json.loads(storage.objects[manifest_key])
    assert manifest["workspace_id"] == "workspace"
    assert manifest["document_id"] == "document"
    assert manifest["source_sha256"] == sha256(_CSV).hexdigest() == record["sha256"]
    assert manifest["source_version"] == record["version_id"]
    assert manifest["dataset_id"] == record["dataset_id"]
    prefix = manifest_key.removesuffix("dataset.json")
    assert {key.removeprefix(prefix) for key in storage.objects if key.startswith(prefix)} == {
        "dataset.json", "dataset.md", "index.md", "sheet-1.jsonl",
    }
    assert b"row-content-not-for-markdown" in storage.objects[f"{prefix}sheet-1.jsonl"]
    assert b"row-content-not-for-markdown" not in storage.objects[f"{prefix}dataset.md"]
    assert storage.events[-2] == manifest_key
    assert storage.events[-1]["dataset_manifest_key"] == {"S": manifest_key}


def test_tabular_upload_does_not_publish_metadata_after_storage_failure():
    storage = _Storage(fail_on="sheet-1.jsonl")

    with pytest.raises(RuntimeError, match="dataset"):
        _complete(storage)

    assert not any(isinstance(event, dict) for event in storage.events)
    assert not any(key.endswith("dataset.json") for key in storage.objects)
    storage.fail_on = None
    assert _complete(storage)["dataset_manifest_key"] in storage.objects


def test_tabular_upload_rejects_an_openxml_container_without_a_workbook():
    raw = BytesIO()
    with ZipFile(raw, mode="w") as archive:
        archive.writestr("unrelated.txt", "A ZIP file isn't a workbook")
    key = "uploads/workspace/document/sales.xlsx"
    storage = _Storage(key, raw.getvalue())

    with pytest.raises(ValueError):
        _complete(storage, filename="sales.xlsx", key=key)

    assert storage.events == []


def test_s3_tabular_extraction_returns_summary_and_retains_manifest(tmp_path):
    extracted = DocumentExtractor(
        _KEY,
        document_id="document",
        s3_bucket=_BUCKET,
        s3_client=S3Client(_Storage(), bucket_name=_BUCKET),
        source_version="version-2",
        expected_source_sha256=sha256(_CSV).hexdigest(),
        dataset_output_root=tmp_path,
    ).extract()

    manifest = Path(extracted.dataset_manifest_path)
    assert manifest.is_relative_to(tmp_path)
    assert extracted.source_version == "version-2"
    assert extracted.native_structure["workspace_id"] == "workspace"
    assert extracted.native_structure == json.loads(manifest.read_bytes())
    assert "row-content-not-for-markdown" not in extracted.content
    assert b"row-content-not-for-markdown" in (manifest.parent / "sheet-1.jsonl").read_bytes()


def test_s3_tabular_extraction_without_local_root_retains_source_references():
    key = "uploads/workspace/document/legacy-version/sales.csv"
    storage = _Storage(key)

    extracted = DocumentExtractor(key, s3_client=S3Client(storage, bucket_name=_BUCKET)).extract()

    assert extracted.dataset_manifest_key is not None
    manifest = json.loads(storage.objects[extracted.dataset_manifest_key])
    reference = extracted.ordered_blocks[0]["dataset_source"]
    prefix = extracted.dataset_manifest_key.removesuffix("dataset.json")
    sheet_key = f"{prefix}{reference['records_path']}"
    assert manifest["artifact_id"] == reference["artifact_id"]
    assert sha256(storage.objects[sheet_key]).hexdigest() == reference["records_sha256"]


def test_s3_tabular_extraction_rejects_a_stale_upload_version():
    storage = _Storage()
    uploaded = _complete(storage)
    storage.objects[_KEY] = b"Name,Value\nreplacement,3\n"

    with pytest.raises(ValueError, match="source version"):
        DocumentExtractor(
            _KEY, s3_bucket=_BUCKET, s3_client=S3Client(storage, bucket_name=_BUCKET),
            source_version=uploaded["version_id"],
        ).extract()

    only_manifest, = [key for key in storage.objects if key.endswith("/dataset.json")]
    assert only_manifest == uploaded["dataset_manifest_key"]


@pytest.mark.parametrize(
    ("key", "bucket", "message"),
    [
        ("uploads/foreign/document/sales.csv", _BUCKET, "not bound"),
        ("data/sales.csv", _BUCKET, "upload layout"),
        (_KEY, "foreign-bucket", "Unauthorized S3 bucket"),
    ],
)
def test_s3_tabular_extraction_rejects_unbound_sources_before_download(key, bucket, message):
    storage = _Storage(key)

    with pytest.raises(ValueError, match=message):
        DocumentExtractor(
            key, workspace_id="workspace", document_id="document", s3_bucket=bucket,
            s3_client=S3Client(storage, bucket_name=_BUCKET),
        ).extract()

    assert storage.reads == []
    assert storage.events == []


def test_s3_tabular_default_client_uses_the_configured_bucket(monkeypatch):
    monkeypatch.setattr(settings, "S3_BUCKET_NAME", _BUCKET)
    storage = _Storage()

    with pytest.raises(ValueError, match="Unauthorized S3 bucket"):
        DocumentExtractor(_KEY, s3_bucket="foreign-bucket", aws_client=storage).extract()

    assert storage.reads == []
    assert storage.events == []


def test_s3_publication_uploads_only_the_files_in_the_artifact_manifest(tmp_path):
    source = tmp_path / "sales.csv"
    source.write_bytes(_CSV)
    artifact = extract_dataset(source, tmp_path / "output", workspace_id="workspace", document_id="document")
    (artifact.directory / "private.json").write_text("private data")
    storage = _Storage()

    manifest_key = publish_s3_dataset(S3Client(storage, bucket_name=_BUCKET), artifact)

    assert manifest_key in storage.objects
    assert not any(key.endswith("private.json") for key in storage.objects)


def test_cli_routes_tabular_source_to_offline_dataset(tmp_path, monkeypatch):
    source = tmp_path / "sales.csv"
    source.write_bytes(_CSV)

    def reject_cloud(*args, **kwargs):
        pytest.fail("The local dataset path must not initialize cloud services")

    monkeypatch.setattr(main, "AWSClient", reject_cloud)
    monkeypatch.setattr(main, "DocumentUploadService", reject_cloud)
    monkeypatch.setattr(main, "ContextAwareChunker", reject_cloud)

    results = main.orchestrate_phase1(
        files=[source], output_dir=tmp_path / "output", workspace_id="workspace",
    )

    result, = results
    manifest = Path(result["dataset_manifest_path"])
    assert result["llm_calls"] == 0
    assert manifest.is_relative_to(tmp_path / "output" / "datasets")
    assert json.loads(manifest.read_bytes())["source_sha256"] == sha256(_CSV).hexdigest()
    assert Path(result["markdown_path"]).read_bytes() == (manifest.parent / "dataset.md").read_bytes()
