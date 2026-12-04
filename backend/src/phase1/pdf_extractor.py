"""Extract ordered Markdown, structured blocks and assets from the ODL Lambda."""

import json
import logging
from contextlib import closing
from dataclasses import dataclass

from aws.infra import AWSClient
from botocore.exceptions import BotoCoreError, ClientError
from config import settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ODLExtractionResult:
    document_id: str
    markdown: str
    elements: list[dict]
    image_s3_keys: list[dict]
    raw_json: dict
    page_metadata: dict


def element_page(element: dict) -> int | None:
    page = element.get("page number", element.get("page"))
    return page if type(page) is int and page > 0 else None


def _blocks(elements: object) -> list[dict]:
    if isinstance(elements, dict):
        elements = elements.get("kids", [])
    if not isinstance(elements, list) or any(not isinstance(block, dict) for block in elements):
        raise RuntimeError("Malformed ODL document elements")
    return elements


def _pages(blocks: list[dict]) -> set[int]:
    pages = set()
    for block in blocks:
        page = element_page(block)
        if page is not None:
            pages.add(page)
        pages.update(_pages(_blocks(block.get("kids", []))))
    return pages


class PDFExtractor:
    def __init__(self, aws_client: AWSClient, function_name: str | None = None) -> None:
        self.aws_client = aws_client
        self.function_name = function_name or settings.ODL_PARSER_LAMBDA_NAME

    def extract_pdf(
        self, bucket: str, key: str, document_id: str, *,
        save_images: bool | None = None, hybrid: bool | str | None = None,
    ) -> ODLExtractionResult:
        url = self.aws_client.s3().generate_presigned_url(
            "get_object", Params={"Bucket": bucket, "Key": key}, ExpiresIn=3600
        )
        save_images = getattr(settings, "ODL_SAVE_IMAGES", True) if save_images is None else save_images
        hybrid = getattr(settings, "ODL_HYBRID_ENABLED", False) if hybrid is None else hybrid
        payload = {
            "action": "extract_pdf",
            "documents": [{
                "document_id": document_id,
                "s3_bucket": bucket,
                "s3_key": key,
                "presigned_url": url,
            }],
            "save_images": save_images,
            "hybrid": hybrid,
        }
        try:
            response = self.aws_client.lambda_client().invoke(
                FunctionName=self.function_name,
                InvocationType="RequestResponse",
                Payload=json.dumps(payload).encode("utf-8"),
            )
            with closing(response["Payload"]) as stream:
                result = json.load(stream)
        except (BotoCoreError, ClientError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
            raise RuntimeError("ODL Lambda invocation or response decoding failed") from exc

        if response.get("FunctionError") or not isinstance(result, dict):
            raise RuntimeError("ODL Lambda returned an invalid response")
        results = result.get("results")
        if result.get("error") or result.get("failed") or not isinstance(results, list) or len(results) != 1:
            raise RuntimeError("ODL Lambda did not return a successful single-document extraction")
        item = results[0]
        if not isinstance(item, dict) or item.get("document_id") not in (None, document_id):
            raise RuntimeError("ODL result does not match the requested document")
        markdown = item.get("markdown")
        if not isinstance(markdown, str):
            raise TypeError("ODL result is missing Markdown")

        elements = _blocks(item.get("elements") or [])
        assets = item.get("image_s3_keys") or []
        if not isinstance(assets, list) or any(not isinstance(asset, dict) for asset in assets):
            raise RuntimeError("Malformed ODL image list")
        logger.info("odl.extracted blocks=%d images=%d", len(elements), len(assets))
        return ODLExtractionResult(
            document_id, markdown, elements, assets, result,
            {
                "pages": sorted(_pages(elements)),
                "element_count": len(elements),
                "image_count": len(assets),
                "hybrid": hybrid,
                "save_images": save_images,
            },
        )
