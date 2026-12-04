"""Consolidated offline Phase One test suite."""

import json

from aws.bedrock import BedrockClient
from phase1.pdf_extractor import ODLExtractionResult
from phase1.pdf_repair import PDFRepair

# Re-export existing offline test suites so `pytest tests/test_phase1.py` runs all checks.
from tests.test_pdf_repair import *  # noqa: F401, F403
from tests.test_phase1_comprehensive import *  # noqa: F401, F403
from tests.test_phase1_comprehensive import _bedrock_ok, _make_pdf_from_quadrant_image
from tests.test_phase1_repair_output_and_tables import *  # noqa: F401, F403


def test_missing_first_page_and_damaged_middle_page_produce_page_report(tmp_path):
    pdf_path = _make_pdf_from_quadrant_image(tmp_path / "three_pages.pdf", pages=3)
    extraction = ODLExtractionResult(
        document_id="doc-3p",
        markdown="# Page 2\n\n###### PE(pos,2i) = sin(pos/100002i/d)\n\n# Page 3\n\nClean.\n",
        elements=[
            {"type": "heading", "content": "Page 2", "page number": 2},
            {"type": "heading", "content": "PE(pos,2i) = sin(pos/100002i/d)", "page number": 2, "bounding box": [10, 20, 90, 80]},
            {"type": "heading", "content": "Page 3", "page number": 3},
        ],
        image_s3_keys=[],
        raw_json={},
        page_metadata={"pages": [2, 3]},
        source_version="v1",
    )

    class Runtime:
        def converse(self, **kwargs):
            meta = json.loads(kwargs["messages"][0]["content"][0]["text"])
            if meta["kind"] == "missing_page":
                return _bedrock_ok(json.dumps({
                    "status": "repaired",
                    "target_id": meta["target_id"],
                    "workspace_id": "ws1",
                    "source_version": "v1",
                    "kind": "missing_page",
                    "replacement": "# Page 1\n\nRecovered first page.",
                }))
            return _bedrock_ok(json.dumps({
                "status": "repaired",
                "target_id": meta["target_id"],
                "workspace_id": "ws1",
                "source_version": "v1",
                "kind": "formula",
                "replacement": "$$PE_{(pos,2i)} = \\sin(pos/10000^{2i/d})$$",
            }))

    res = PDFRepair(lambda: BedrockClient(Runtime())).repair(
        extraction,
        source_pdf=pdf_path,
        workspace_id="ws1",
        source_version="v1",
        stubbed=True,
    )
    assert res.source_sha256 is not None
    assert len(res.page_report) == 3
    assert res.page_report[0].scope == "full_page"  # Page 1 missing
    assert res.page_report[1].scope == "localized_crop"  # Page 2 formula
    assert res.page_report[2].scope == "healthy"  # Page 3 clean
    assert res.document_status == "COMPLETE"
    assert "# Page 1\n\nRecovered first page." in res.markdown
    assert "$$PE_{(pos,2i)}" in res.markdown
