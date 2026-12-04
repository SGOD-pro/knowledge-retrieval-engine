import json
from threading import Barrier

import pytest
from aws.bedrock import BedrockClient, BedrockModelName
from botocore.exceptions import ClientError
from ingestion.pdf_extractor import ODLExtractionResult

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
    from ingestion.pdf_repair import PDFRepair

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
    from ingestion.pdf_repair import PDFRepair

    original = (
        f"# Title\n\n## 1 Introduction\n\n![A blue line rises.]({_ASSET_URL})\n"
        f"\n~~~md\n{_IMAGE_LINE}\n###### Heading example\n~~~\n"
    )
    repair = PDFRepair(lambda: pytest.fail("Bedrock initialized for clean Markdown"))
    result = repair.repair(_extraction(original, assets=[{"url": _ASSET_URL, "s3_uri": _ASSET_URI}]))
    assert result.markdown == original
    assert not result.unresolved


def test_bad_heading_proposal_and_failed_vision_preserve_original_markdown():
    from ingestion.pdf_repair import PDFRepair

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


def test_unlisted_image_cannot_trigger_download_or_bedrock():
    from ingestion.pdf_repair import PDFRepair

    original = "![](http://169.254.169.254/latest/meta-data)"
    repair = PDFRepair(lambda: pytest.fail("Bedrock initialized for an unlisted image"),
                       load_image=lambda _: pytest.fail("Unlisted image downloaded"))
    result = repair.repair(_extraction(original))
    assert result.markdown == original
    assert [item.line for item in result.unresolved] == [1]


def test_signed_and_stable_references_share_description_and_keep_original_line_endings():
    from ingestion.pdf_repair import PDFRepair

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
    from ingestion.pdf_repair import PDFRepair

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
