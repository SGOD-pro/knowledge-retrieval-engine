"""Amazon Titan Text Embeddings V2 client with strict vector validation and bounded retries."""

from __future__ import annotations

import json
import logging
import math
import random
import time
from collections.abc import Callable
from dataclasses import dataclass
from threading import Lock, Semaphore
from typing import Any, Literal

from aws.infra import AWSClient
from botocore.exceptions import BotoCoreError, ClientError
from config import settings

logger = logging.getLogger(__name__)

TITAN_V2_MODEL_ID = "amazon.titan-embed-text-v2:0"
TITAN_V2_DIMENSIONS = 1024
TITAN_V2_MAX_INPUT_TOKENS = 8192
TITAN_V2_MAX_INPUT_CHARS = 50_000


class TitanEmbeddingError(RuntimeError):
    """Raised when Titan embedding invocation or vector validation fails."""


class TitanEmbeddingThrottled(TitanEmbeddingError):
    """Raised when Bedrock throttling persists through allowed retries."""


@dataclass(frozen=True, slots=True)
class TitanEmbeddingConfig:
    model_id: str = TITAN_V2_MODEL_ID
    dimensions: int = TITAN_V2_DIMENSIONS
    normalize: bool = True
    metric: Literal["cosine"] = "cosine"
    region: str = settings.AWS_REGION
    max_attempts: int = 4
    max_concurrent: int = 4
    min_interval_s: float = 0.05


@dataclass(frozen=True, slots=True)
class TitanEmbeddingVector:
    vector: tuple[float, ...]
    input_tokens: int | None
    latency_ms: float
    attempts: int
    usage_status: Literal["reported", "missing"]


def validate_embedding_vector(
    raw: object,
    *,
    expected_dimensions: int = TITAN_V2_DIMENSIONS,
    normalize: bool = True,
) -> tuple[float, ...]:
    """Validate vector length, finite numeric values, and L2 normalization."""
    if not isinstance(raw, list) or len(raw) != expected_dimensions:
        got = len(raw) if isinstance(raw, list) else type(raw).__name__
        raise TitanEmbeddingError(f"Expected {expected_dimensions} embedding dimensions, got {got}")

    values: list[float] = []
    sq_sum = 0.0
    for item in raw:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TitanEmbeddingError("Embedding vector contains non-numeric element")
        val = float(item)
        if not math.isfinite(val):
            raise TitanEmbeddingError("Embedding vector contains non-finite value")
        values.append(val)
        sq_sum += val * val

    norm = math.sqrt(sq_sum)
    if norm <= 0.0 or not math.isfinite(norm):
        raise TitanEmbeddingError("Embedding vector has zero norm")
    if normalize and abs(norm - 1.0) > 1e-3:
        raise TitanEmbeddingError(f"Expected normalized vector (norm~1.0), got {norm:.6f}")
    return tuple(values)


def cosine_similarity(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    """Compute exact cosine similarity between two equal-length vectors."""
    if len(a) != len(b) or not a:
        raise ValueError("Vectors must be non-empty and of equal length")
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        raise ValueError("Cannot compute cosine similarity on zero-norm vector")
    return dot / (na * nb)


class TitanEmbeddingClient:
    """Bounded Bedrock Runtime client for Amazon Titan Text Embeddings V2."""

    def __init__(
        self,
        bedrock_client: Any | None = None,
        *,
        config: TitanEmbeddingConfig | None = None,
    ) -> None:
        self.config = config or TitanEmbeddingConfig()
        self._bedrock = bedrock_client if bedrock_client is not None else AWSClient(region_name=self.config.region).bedrock()
        self._sem = Semaphore(max(1, self.config.max_concurrent))
        self._pace_lock = Lock()
        self._next_allowed = 0.0

    def _acquire_slot(self) -> None:
        self._sem.acquire()
        while True:
            with self._pace_lock:
                now = time.monotonic()
                wait_s = self._next_allowed - now
                if wait_s <= 0:
                    self._next_allowed = now + self.config.min_interval_s
                    return
            time.sleep(wait_s)

    def embed(
        self,
        text: str,
        *,
        deadline: float | None = None,
        before_attempt: Callable[[int], Callable[[int | None, bool], None]] | None = None,
    ) -> TitanEmbeddingVector:
        if not text or not text.strip():
            raise ValueError("Input text must not be empty")
        if len(text) > TITAN_V2_MAX_INPUT_CHARS:
            raise ValueError(f"Input text exceeds Titan V2 max characters ({TITAN_V2_MAX_INPUT_CHARS})")

        body = json.dumps({
            "inputText": text,
            "dimensions": self.config.dimensions,
            "normalize": self.config.normalize,
        })
        started = time.perf_counter()
        delay = 0.0

        for attempt in range(self.config.max_attempts):
            if deadline is not None and time.perf_counter() >= deadline:
                raise TitanEmbeddingError("Embedding deadline exceeded")
            self._acquire_slot()
            try:
                finish_attempt = before_attempt(attempt) if before_attempt is not None else None
                input_tokens: int | None = None
                failed = True
                try:
                    response = self._bedrock.invoke_model(
                        modelId=self.config.model_id,
                        contentType="application/json",
                        accept="application/json",
                        body=body,
                    )
                    raw_body = response.get("body") if isinstance(response, dict) else None
                    if raw_body is None:
                        raise TitanEmbeddingError("Bedrock returned empty invoke_model body")
                    payload_bytes = raw_body.read() if hasattr(raw_body, "read") else raw_body
                    payload = json.loads(payload_bytes.decode("utf-8") if isinstance(payload_bytes, bytes) else str(payload_bytes))
                    if not isinstance(payload, dict):
                        raise TitanEmbeddingError("Malformed Titan JSON response")
                    raw_tokens = payload.get("inputTextTokenCount")
                    if type(raw_tokens) is int and raw_tokens >= 0:
                        input_tokens = raw_tokens
                    vector = validate_embedding_vector(
                        payload.get("embedding"),
                        expected_dimensions=self.config.dimensions,
                        normalize=self.config.normalize,
                    )
                    failed = False
                finally:
                    if finish_attempt is not None:
                        finish_attempt(input_tokens, failed)

                return TitanEmbeddingVector(
                    vector=vector,
                    input_tokens=input_tokens,
                    latency_ms=(time.perf_counter() - started) * 1000.0,
                    attempts=attempt + 1,
                    usage_status="reported" if input_tokens is not None else "missing",
                )
            except (BotoCoreError, ClientError, json.JSONDecodeError, UnicodeDecodeError) as exc:
                code = exc.response.get("Error", {}).get("Code", "") if isinstance(exc, ClientError) else ""
                is_throttle = code in {"ThrottlingException", "TooManyRequestsException"}
                retryable = is_throttle or code == "ServiceUnavailableException" or isinstance(exc, BotoCoreError)
                if retryable and attempt + 1 < self.config.max_attempts:
                    delay = 0.5 * (2 ** attempt) + random.uniform(0.0, 0.25)
                    if deadline is not None and time.perf_counter() + delay >= deadline:
                        raise TitanEmbeddingThrottled("Embedding deadline exceeded during retry backoff") from exc
                    logger.warning("titan.embed.retry attempt=%d code=%s delay=%.2fs", attempt + 1, code or type(exc).__name__, delay)
                else:
                    err_cls = TitanEmbeddingThrottled if is_throttle else TitanEmbeddingError
                    raise err_cls(f"Titan embedding failed: {exc}") from exc
            finally:
                self._sem.release()
            time.sleep(delay)

        raise TitanEmbeddingError("Titan embedding retries exhausted")
