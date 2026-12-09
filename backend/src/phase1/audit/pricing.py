"""Dated Bedrock model/region rate card and exact Decimal cost accounting."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

__all__ = [
    "RATE_CARD",
    "RATE_CARD_DATE",
    "VISION_PRICING_ASSUMPTION",
    "ModelRate",
    "calculate_token_cost_usd",
    "lookup_rate",
]

RATE_CARD_DATE = "2025-05-01"
VISION_PRICING_ASSUMPTION = (
    "Bedrock Converse reports image input tokens inside usage.inputTokens; "
    "no separate per-image surcharge is added to avoid double counting."
)


@dataclass(frozen=True, slots=True)
class ModelRate:
    model_id: str
    region: str
    input_per_million: Decimal
    output_per_million: Decimal
    effective_date: str = RATE_CARD_DATE
    currency: Literal["USD"] = "USD"


# Verified against ap-south-1 Bedrock Nova on-demand pricing and repo usage_report.json.
RATE_CARD: dict[tuple[str, str], ModelRate] = {
    ("apac.amazon.nova-micro-v1:0", "ap-south-1"): ModelRate(
        model_id="apac.amazon.nova-micro-v1:0",
        region="ap-south-1",
        input_per_million=Decimal("0.035"),
        output_per_million=Decimal("0.14"),
    ),
    ("apac.amazon.nova-lite-v1:0", "ap-south-1"): ModelRate(
        model_id="apac.amazon.nova-lite-v1:0",
        region="ap-south-1",
        input_per_million=Decimal("0.06"),
        output_per_million=Decimal("0.24"),
    ),
    ("amazon.titan-embed-text-v2:0", "ap-south-1"): ModelRate(
        model_id="amazon.titan-embed-text-v2:0",
        region="ap-south-1",
        input_per_million=Decimal("0.02"),
        output_per_million=Decimal("0"),
    ),
}


def lookup_rate(model_id: str, region: str) -> ModelRate | None:
    """Return the verified rate card entry for (model_id, region), or None if unknown."""
    return RATE_CARD.get((model_id, region))


def calculate_token_cost_usd(
    input_tokens: int | None,
    output_tokens: int | None,
    rate: ModelRate | None,
) -> Decimal | None:
    """Compute exact USD cost from reported tokens and rate card; return None if uncertain/unknown."""
    if rate is None or input_tokens is None or output_tokens is None:
        return None
    if type(input_tokens) is not int or type(output_tokens) is not int:
        raise ValueError("Token counts must be integers")
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("Token counts must be non-negative")
    return (
        Decimal(input_tokens) * rate.input_per_million
        + Decimal(output_tokens) * rate.output_per_million
    ) / Decimal(1_000_000)
