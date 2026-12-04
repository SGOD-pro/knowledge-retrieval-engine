"""Bedrock Runtime client wrapper for invoking Nova LLMs."""

from dataclasses import dataclass, field
from enum import StrEnum
import logging
from typing import Any, Literal

from botocore.exceptions import BotoCoreError, ClientError
from config import settings

from .infra import AWSClient

logger = logging.getLogger(__name__)


class BedrockError(RuntimeError):
    """Raised when a Bedrock Runtime invocation fails."""


class BedrockModelName(StrEnum):
    """Supported Amazon Nova models."""

    NOVA_MICRO = settings.PROD_CONCEPT_MODEL
    NOVA_LITE = settings.PROD_LLM_MODEL


MAX_BEDROCK_IMAGE_BYTES = 3_750_000


@dataclass(frozen=True, slots=True)
class BedrockImage:
    data: bytes = field(repr=False)
    format: Literal["png", "jpeg", "gif", "webp"]

    @classmethod
    def from_bytes(cls, data: bytes) -> "BedrockImage":
        if len(data) > MAX_BEDROCK_IMAGE_BYTES:
            raise ValueError("Image exceeds the Bedrock size limit")
        if data.startswith(b"\x89PNG\r\n\x1a\n"):
            return cls(data, "png")
        if data.startswith(b"\xff\xd8"):
            return cls(data, "jpeg")
        if data.startswith((b"GIF87a", b"GIF89a")):
            return cls(data, "gif")
        if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
            return cls(data, "webp")
        raise ValueError("Unsupported image format")


@dataclass(frozen=True)
class BedrockResponse:
    """Result returned by BedrockClient.invoke."""

    text: str
    input_tokens: int
    output_tokens: int
    max_output_tokens: int
    model: BedrockModelName


class BedrockClient:
    """Minimal Bedrock Runtime client for invoking supported Nova LLMs."""

    def __init__(self, bedrock_client: Any | None = None) -> None:
        self._bedrock = bedrock_client if bedrock_client is not None else AWSClient().bedrock()

    def invoke(
        self,
        model: BedrockModelName | str,
        prompt: str,
        *,
        system: str | None = None,
        image: BedrockImage | None = None,
        max_output_tokens: int = 1024,
        temperature: float = 0.0,
    ) -> BedrockResponse:
        """Invoke a Nova model and return generated text with token usage."""
        resolved_model = BedrockModelName(model)
        if not prompt or not prompt.strip():
            raise ValueError("Prompt must not be empty")
        if max_output_tokens <= 0:
            raise ValueError("max_output_tokens must be a positive integer")

        content: list[dict[str, Any]] = [{"text": prompt}]
        if image is not None:
            if resolved_model is not BedrockModelName.NOVA_LITE:
                raise ValueError("Image input requires Nova Lite")
            content.append({"image": {"format": image.format, "source": {"bytes": image.data}}})
        kwargs: dict[str, Any] = {
            "modelId": resolved_model.value,
            "messages": [{"role": "user", "content": content}],
            "inferenceConfig": {
                "maxTokens": max_output_tokens,
                "temperature": temperature,
            },
        }
        if system is not None and system.strip():
            kwargs["system"] = [{"text": system}]

        try:
            response = self._bedrock.converse(**kwargs)
        except (BotoCoreError, ClientError) as exc:
            logger.exception("aws.bedrock.invoke_failed model=%s", resolved_model.value)
            raise BedrockError(f"Bedrock invoke failed for {resolved_model.value}: {exc}") from exc

        content = response.get("output", {}).get("message", {}).get("content", [])
        text = "\n".join(block["text"] for block in content if "text" in block).strip()
        usage = response.get("usage", {})
        input_tokens = int(usage.get("inputTokens", 0))
        output_tokens = int(usage.get("outputTokens", 0))

        logger.info(
            "aws.bedrock.invoke model=%s input_tokens=%d output_tokens=%d max_output_tokens=%d",
            resolved_model.value,
            input_tokens,
            output_tokens,
            max_output_tokens,
        )
        return BedrockResponse(
            text=text,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            max_output_tokens=max_output_tokens,
            model=resolved_model,
        )
