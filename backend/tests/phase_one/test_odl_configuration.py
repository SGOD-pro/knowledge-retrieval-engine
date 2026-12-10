import io
import json
from unittest.mock import MagicMock

import pytest

import main as ingestion
from config import Settings
from phase1.extraction import odl, service
from phase1.repair import cli


@pytest.mark.parametrize(
    ("entry", "environment", "overrides", "expected"),
    [
        ("adapter", {}, {}, (True, False)),
        ("adapter", {"ODL_HYBRID_ENABLED": "true", "ODL_SAVE_IMAGES": "false"}, {}, (True, False)),
        ("service", {"ODL_HYBRID_ENABLED": "true", "ODL_SAVE_IMAGES": "false"},
         {"hybrid": False, "save_images": True}, (False, True)),
        ("generic", {"ODL_HYBRID_ENABLED": "false", "ODL_SAVE_IMAGES": "true"}, {}, (False, True)),
        ("text", {}, {}, (True, False)),
        ("repair", {"ODL_HYBRID_ENABLED": "false", "ODL_SAVE_IMAGES": "true"},
         {"hybrid": True, "save_images": False}, (True, False)),
        ("ingestion", {"ODL_HYBRID_ENABLED": "true", "ODL_SAVE_IMAGES": "false"},
         {"hybrid": False, "save_images": True}, (False, True)),
        ("ingestion_cli", {"ODL_HYBRID_ENABLED": "false", "ODL_SAVE_IMAGES": "true"}, {}, (True, False)),
        ("adapter", {"ODL_SAVE_IMAGES": "true"}, {"save_images": True, "confidential": True}, (True, False)),
    ],
)
def test_pdf_entry_points_send_effective_odl_settings(entry, environment, overrides, expected, monkeypatch, tmp_path):
    for name in ("ODL_HYBRID_ENABLED", "ODL_SAVE_IMAGES"):
        monkeypatch.delenv(name, raising=False)
    for name, value in environment.items():
        monkeypatch.setenv(name, value)
    settings = Settings(_env_file=None)
    monkeypatch.setattr(odl, "settings", settings)

    aws = MagicMock()
    aws.s3.return_value.generate_presigned_url.return_value = "https://example.com/presigned"

    def invoke(**kwargs):
        request = json.loads(kwargs["Payload"])
        return {"Payload": io.BytesIO(json.dumps({"results": [{
            "document_id": request["documents"][0]["document_id"],
            "markdown": "A source paragraph.",
            "elements": {"number of pages": 1, "kids": [
                {"id": 1, "type": "paragraph", "page number": 1, "content": "A source paragraph."},
            ]},
        }]}).encode())}

    aws.lambda_client.return_value.invoke.side_effect = invoke

    def unexpected_bedrock():
        pytest.fail("Deterministic extraction should never construct Bedrock")

    if entry == "adapter":
        odl.PDFExtractor(aws).extract_pdf("bucket", "sample.pdf", "sample", **overrides)
    elif entry in {"service", "generic", "text"}:
        extractor = service.DocumentExtractor("sample.pdf", "bucket", "sample", aws_client=aws)
        method = {"service": extractor.extract_pdf, "generic": extractor.extract, "text": extractor.extract_text}[entry]
        method(**overrides)
    elif entry == "repair":
        monkeypatch.setattr(cli, "AWSClient", lambda: aws)
        cli.main(["--s3-key", "sample.pdf", "--output", str(tmp_path / "repaired.md"),
                  "--deterministic-only", "--hybrid", "--no-save-images"], bedrock_factory=unexpected_bedrock)
    else:
        from pypdf import PdfWriter

        pdf = tmp_path / "sample.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.write(pdf)
        uploader = MagicMock()
        uploader.upload_local_pdf.return_value = {
            "s3_key": "sample.pdf", "s3_bucket": "bucket", "document_id": "sample",
        }
        if entry == "ingestion_cli":
            monkeypatch.setattr(ingestion, "AWSClient", lambda: aws)
            monkeypatch.setattr(ingestion, "DocumentUploadService", lambda **_: uploader)
            ingestion.main(["--data-dir", str(tmp_path), "--files", pdf.name,
                            "--output-dir", str(tmp_path / "output"), "--deterministic-only",
                            "--hybrid", "--no-save-images"])
            aws.bedrock.assert_not_called()
        else:
            ingestion.process_document(pdf, output_dir=tmp_path / "output", workspace_id="test",
                                       aws_client=aws, upload_service=uploader, bedrock_factory=unexpected_bedrock,
                                       deterministic_only=True, **overrides)
    transport = aws.lambda_client.return_value.invoke
    transport.assert_called_once()
    assert transport.call_args.kwargs["FunctionName"] == settings.ODL_PARSER_LAMBDA_NAME
    assert transport.call_args.kwargs["InvocationType"] == "RequestResponse"
    payload = json.loads(transport.call_args.kwargs["Payload"])
    assert (payload["hybrid"], payload["save_images"]) == expected
    assert payload["action"] == "extract_pdf"


def test_web_pdf_parse_uses_shared_odl_payload(monkeypatch, tmp_path):
    from aws import infra
    from ingestion.adapters import pdf_adapter
    from ingestion.parse_service import parse_file

    monkeypatch.setenv("ODL_HYBRID_ENABLED", "false")
    monkeypatch.setenv("ODL_SAVE_IMAGES", "true")
    settings = Settings(_env_file=None, ENVIRONMENT="prod")
    monkeypatch.setattr(odl, "settings", settings)
    monkeypatch.setattr(pdf_adapter, "settings", settings)
    aws = MagicMock()
    aws.s3.return_value.generate_presigned_url.return_value = "https://example.com/presigned"
    aws.lambda_client.return_value.invoke.return_value = {"Payload": io.BytesIO(json.dumps({
        "results": [{"document_id": "doc", "markdown": "Source prose.", "elements": {
            "number of pages": 2,
            "kids": [{"id": "unit", "type": "paragraph", "page number": 1, "content": "Source prose."}],
        }}],
    }).encode())}
    monkeypatch.setattr(infra, "AWSClient", lambda: aws)
    pdf = tmp_path / "upload.pdf"
    pdf.write_bytes(b"%PDF mock upload for transport test")
    parsed = parse_file(pdf, document_id="doc", workspace_id="workspace")
    transport = aws.lambda_client.return_value.invoke
    transport.assert_called_once()
    request = json.loads(transport.call_args.kwargs["Payload"])
    assert request["action"] == "extract_pdf" and request["hybrid"] is False and request["save_images"] is True
    assert request["documents"][0]["document_id"] == "doc"
    assert request["documents"][0]["presigned_url"] == "https://example.com/presigned"
    assert parsed.chunks[0].text == "Source prose."
    assert parsed.incomplete_coverage_flag
    assert parsed.exclusions == ("incomplete_page_coverage",)
    aws.s3.return_value.delete_object.assert_called_once()


def test_web_pdf_local_text_fallback_reports_unverified_visual_coverage(monkeypatch):
    from ingestion.adapters import pdf_adapter
    from ingestion.parse_service import parse_file
    from pathlib import Path

    monkeypatch.setattr(pdf_adapter, "settings", Settings(_env_file=None, ENVIRONMENT="test"))
    pdf = Path(__file__).resolve().parents[3] / "data" / "academic_research" / "1706.03762v7.pdf"
    parsed = parse_file(pdf)
    assert parsed.chunks
    assert parsed.incomplete_coverage_flag
    assert "offline_visual_layout_unverified" in parsed.exclusions
