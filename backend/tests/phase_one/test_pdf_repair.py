import json
from threading import Barrier

import pytest
from aws.bedrock import BedrockClient, BedrockModelName
from botocore.exceptions import ClientError
from phase1.extraction.odl import ODLExtractionResult

_ASSET_URL = "https://figures.s3.ap-south-1.amazonaws.com/images/plot.png"
_ASSET_URI = "s3://figures/images/plot.png"
_IMAGE_LINE = f"![]({_ASSET_URL})"
_PNG = b"\x89PNG\r\n\x1a\nimage"


def _extraction(markdown, *, elements=(), assets=()):
    return ODLExtractionResult("doc", markdown, list(elements), list(assets), {}, {"pages": [1, 2]})


def _response(text):
    return {"output": {"message": {"content": [{"text": text}]}},
            "usage": {"inputTokens": 15, "outputTokens": 10}}


def test_repairs_only_selected_headings_and_describes_duplicate_images_in_parallel(tmp_path):
    from phase1.repair.service import PDFRepair

    rendezvous = Barrier(2)
    calls = []

    class Runtime:
        def converse(self, **args):
            calls.append(args["modelId"])
            rendezvous.wait(timeout=5)
            content = args["messages"][0]["content"]
            assert args["system"][0]["text"]
            if args["modelId"] == BedrockModelName.NOVA_MICRO:
                (candidate,) = json.loads(content[0]["text"])
                assert candidate["page"] == 2
                assert candidate["text"] == "Methods We ran the experiment."
                return _response(json.dumps({
                    str(candidate["line"]): {"level": 2, "title": "Methods"},
                }))

            assert args["modelId"] == BedrockModelName.NOVA_LITE
            assert content[1]["image"] == {"format": "png", "source": {"bytes": _PNG}}
            return _response("The blue series rises.")

    extraction = _extraction(
        f"# Title\n\n###### 1 Intro\n\n###### Methods We ran the experiment.\n\n"
        f"{_IMAGE_LINE}\n\nOriginal caption.\n\n{_IMAGE_LINE}\n",
        elements=[{"type": "section", "kids": [
            {"type": "heading", "content": "Methods We ran the experiment.", "page number": 2},
            {"type": "image", "source": _ASSET_URL, "page number": 2},
        ]}],
        assets=[{"url": _ASSET_URL, "s3_uri": _ASSET_URI}],
    )
    repair = PDFRepair(lambda: BedrockClient(Runtime()), load_image=lambda _: _PNG)
    result = repair.repair(extraction)
    destination = tmp_path / "document.md"
    result.write_markdown(destination)
    description = "> **Image description (AI-generated):** The blue series rises."
    assert destination.read_text() == (
        "# Title\n\n## 1 Intro\n\n## Methods\n\nWe ran the experiment.\n\n"
        f"{_IMAGE_LINE}\n\n{description}\n\nOriginal caption.\n\n"
        f"{_IMAGE_LINE}\n\n{description}\n"
    )
    assert sorted(calls) == sorted([BedrockModelName.NOVA_MICRO, BedrockModelName.NOVA_LITE])
    assert not result.unresolved


def test_clean_content_alt_text_and_example_fences_make_no_calls():
    from phase1.repair.service import PDFRepair

    original = (
        f"# Title\n\n## 1 Introduction\n\n![A blue line rises.]({_ASSET_URL})\n"
        f"\n~~~md\n{_IMAGE_LINE}\n###### Heading example\n~~~\n"
    )
    repair = PDFRepair(lambda: pytest.fail("Bedrock initialized for clean Markdown"))
    result = repair.repair(_extraction(original, assets=[{"url": _ASSET_URL, "s3_uri": _ASSET_URI}]))
    assert result.markdown == original
    assert not result.unresolved


def test_bad_heading_proposal_and_failed_vision_preserve_original_markdown():
    from phase1.repair.service import PDFRepair

    class Runtime:
        def converse(self, **args):
            if args["modelId"] == BedrockModelName.NOVA_LITE:
                raise ClientError({"Error": {"Code": "ThrottlingException"}}, "Converse")
            return _response('{"1":{"level":2,"title":"Hallucinated title"}}')

    original = f"###### Ambiguous\n\n{_IMAGE_LINE}"
    repair = PDFRepair(lambda: BedrockClient(Runtime()), load_image=lambda _: _PNG)
    result = repair.repair(_extraction(original, assets=[{"url": _ASSET_URL, "s3_uri": _ASSET_URI}]))
    assert result.markdown == original
    assert [item.line for item in result.unresolved] == [1, 3]
    assert result.unresolved[1].reason == "bedrock_throttled"


def test_unlisted_image_cannot_trigger_download_or_bedrock():
    from phase1.repair.service import PDFRepair

    original = "![](http://169.254.169.254/latest/meta-data)"
    repair = PDFRepair(lambda: pytest.fail("Bedrock initialized for an unlisted image"),
                       load_image=lambda _: pytest.fail("Unlisted image downloaded"))
    result = repair.repair(_extraction(original))
    assert result.markdown == original
    assert [item.line for item in result.unresolved] == [1]


@pytest.mark.parametrize("render_available", [True, False])
def test_repairs_figure_in_table_without_rewriting_table(tmp_path, monkeypatch, render_available):
    from phase1.repair.service import PDFRepair
    from tests.phase_one.test_phase1_comprehensive import _make_pdf_from_quadrant_image

    path = _make_pdf_from_quadrant_image(tmp_path / "figure.pdf", pages=1)
    original = f"|{_IMAGE_LINE}|\n|---|\n"
    extraction = _extraction(original, elements=[
        {"id": "figure", "type": "image", "source": _ASSET_URL, "page number": 1,
         "bounding box": [10, 10, 90, 90]},
    ], assets=[{"url": _ASSET_URL, "s3_uri": _ASSET_URI}])

    class Runtime:
        def converse(self, **kwargs):
            return _response("Colored squares appear in a grid.")

    if not render_available:
        def unavailable(*args, **kwargs):
            raise FileNotFoundError("pdftoppm")

        monkeypatch.setattr("phase1.repair.service.render_page_crops", unavailable)

    downloads = []

    def load_image(url):
        downloads.append(url)
        return _PNG

    result = PDFRepair(lambda: BedrockClient(Runtime()), load_image=load_image).repair(extraction, source_pdf=path)
    assert result.markdown == original
    assert result.figure_descriptions["figure"]["description"] == "Colored squares appear in a grid."
    assert downloads == ([] if render_available else [_ASSET_URL])
    assert result.telemetry.pages_rendered == int(render_available)
    assert result.telemetry.calls_attempted == 1
    assert not result.unresolved


@pytest.mark.parametrize("workers", [1, 4])
def test_identical_unreadable_images_make_one_request_and_report_both(workers):
    from phase1.repair.service import PDFRepair

    other_url = _ASSET_URL.replace("plot.png", "other.png")
    other_uri = _ASSET_URI.replace("plot.png", "other.png")
    extraction = _extraction(f"{_IMAGE_LINE}\n\n![]({other_url})\n", elements=[
        {"id": "first", "type": "image", "source": _ASSET_URL, "page number": 1},
        {"id": "second", "type": "image", "source": other_url, "page number": 1},
    ], assets=[{"url": _ASSET_URL, "s3_uri": _ASSET_URI}, {"url": other_url, "s3_uri": other_uri}])

    class Runtime:
        def converse(self, **kwargs):
            return _response("UNREADABLE")

    result = PDFRepair(lambda: BedrockClient(Runtime()), load_image=lambda _: _PNG).repair(extraction, max_workers=workers)
    assert result.telemetry.calls_attempted == 1
    assert [(issue.target_id, issue.reason) for issue in result.unresolved] == [
        ("first", "model_reported_unreadable"), ("second", "model_reported_unreadable"),
    ]


def test_signed_and_stable_references_share_description_and_keep_original_line_endings():
    from phase1.repair.service import PDFRepair

    signed_url = _ASSET_URL + "?X-Amz-Signature=example"
    original = f"![]({_ASSET_URL})\r\n![]({_ASSET_URI})\r\n![]({signed_url})"

    class Runtime:
        def converse(self, **args):
            return _response("The figure shows <three> groups.")

    downloads = []

    def load_image(url):
        downloads.append(url)
        return _PNG

    assets = [{"url": signed_url, "s3_uri": _ASSET_URI}]
    repair = PDFRepair(lambda: BedrockClient(Runtime()), load_image=load_image)
    result = repair.repair(_extraction(original, assets=assets))
    assert downloads == [signed_url]
    description = "> **Image description (AI-generated):** The figure shows &lt;three&gt; groups."
    assert result.markdown == "\r\n\r\n".join((
        f"![]({_ASSET_URL})", description,
        f"![]({_ASSET_URI})", description,
        f"![]({signed_url})",
    )) + f"\n\n{description}"
    assert repair.repair(_extraction(result.markdown, assets=assets)) == result
    assert downloads == [signed_url]


def test_repairs_a_section_misclassified_as_a_list_when_a_numbered_child_corroborates_it():
    from phase1.repair.service import PDFRepair

    class Runtime:
        def converse(self, **args):
            (candidate,) = json.loads(args["messages"][0]["content"][0]["text"])
            assert candidate["level"] == 0
            return _response('{"1":{"level":2,"title":"5 Training"}}')

    original = (
        "- 5 Training This section describes the training regime.\n\n"
        "### 5.1 Datasets\n\n"
        "- 2 Ordinary list item.\n"
    )
    result = PDFRepair(lambda: BedrockClient(Runtime())).repair(_extraction(original))
    assert result.markdown == (
        "## 5 Training\n\nThis section describes the training regime.\n\n"
        "### 5.1 Datasets\n\n"
        "- 2 Ordinary list item.\n"
    )


def test_pending_limit_is_shared_by_headings_and_asset_images():
    from phase1.repair.service import PDFRepair

    original = f"###### Ambiguous\n\n{_IMAGE_LINE}\n"
    extraction = _extraction(original, assets=[{"url": _ASSET_URL, "s3_uri": _ASSET_URI}])

    class Runtime:
        def converse(self, **kwargs):
            assert kwargs["modelId"] == BedrockModelName.NOVA_MICRO
            return _response('{"1":{"level":2,"title":"Ambiguous"}}')

    repair = PDFRepair(lambda: BedrockClient(Runtime()),
                       load_image=lambda _: pytest.fail("Deferred asset downloaded"))
    result = repair.repair(extraction, max_pending_tasks=1)
    assert _IMAGE_LINE in result.markdown
    assert [(issue.line, issue.reason) for issue in result.unresolved] == [(3, "pending_limit_exceeded")]
    assert result.telemetry.calls_attempted == 1


def test_page_sized_and_repeated_images_keep_unresolved_evidence(tmp_path, monkeypatch):
    from PIL import Image
    from phase1.repair.service import PDFRepair

    source = tmp_path / "figures.pdf"
    pages = [Image.new("RGB", (100, 100), "white") for _ in range(3)]
    pages[0].save(source, save_all=True, append_images=pages[1:])
    monkeypatch.setattr("pypdf._page.PageObject.extract_text", lambda _: "source prose " * 20)
    original = "# Paper\n"
    images = [
        {"id": index, "type": "image", "page number": page, "bounding box": box}
        for index, (page, box) in enumerate([
            (1, [0, 0, 100, 100]), *((page, [5, 5, 15, 15]) for page in range(1, 4)),
        ], start=1)
    ]

    result = PDFRepair().repair(_extraction(original, elements=images), source_pdf=source,
                                deterministic_only=True)
    assert result.markdown == original
    assert {issue.target_id for issue in result.unresolved} == {"1", "2", "3", "4"}
    assert all(block["status"] == "unresolved" for block in result.blocks if block["type"] == "image")
    assert result.image_counts["skipped"] == 0


def test_transport_retry_shares_dispatch_limit(monkeypatch):
    from phase1.repair.service import PDFRepair

    monkeypatch.setattr("aws.bedrock.time.sleep", lambda _: None)
    requests = []

    class Runtime:
        def converse(self, **kwargs):
            requests.append(kwargs)
            raise ClientError({"Error": {"Code": "ThrottlingException"}}, "Converse")

    repair = PDFRepair(lambda: BedrockClient(Runtime()), load_image=lambda _: _PNG)
    result = repair.repair(
        _extraction(_IMAGE_LINE, assets=[{"url": _ASSET_URL, "s3_uri": _ASSET_URI}]),
        max_pending_tasks=1,
    )
    assert len(requests) == 1
    assert result.markdown == _IMAGE_LINE
    assert [issue.reason for issue in result.unresolved] == ["pending_limit_exceeded"]
