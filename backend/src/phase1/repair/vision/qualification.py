"""Plan localized PDF qualification without constructing a provider client."""

from collections import defaultdict
from dataclasses import dataclass
from enum import StrEnum
from hashlib import sha256
from pathlib import Path

from phase1.repair.vision.rendering import (
    CropRequest,
    PdfPageInfo,
    normalize_odl_bbox,
    render_page_crops,
)

_MAX_DOCUMENT_INPUT = 24_000
_MAX_DOCUMENT_OUTPUT = 3_000
_MAX_DOCUMENT_REGIONS = 32


class RepairKind(StrEnum):
    FORMULA = "formula"
    TABLE = "table"
    FIGURE = "figure"
    OCR = "ocr"


@dataclass(frozen=True, slots=True)
class BoundedRegion:
    target_id: str
    page: int
    bbox: tuple[float, float, float, float]
    kind: RepairKind


@dataclass(frozen=True, slots=True)
class QualificationCrop:
    region: BoundedRegion
    crop_sha256: str
    cache_key: str
    crop_width: int
    crop_height: int
    dpi: int
    associated_targets: tuple[BoundedRegion, ...] = ()

    @property
    def target_ids(self) -> tuple[str, ...]:
        if self.associated_targets:
            return tuple(item.target_id for item in self.associated_targets)
        return (self.region.target_id,)


@dataclass(frozen=True, slots=True)
class QualificationRequest:
    regions: tuple[QualificationCrop, ...]
    estimated_input_tokens: int
    max_output_tokens: int


@dataclass(frozen=True, slots=True)
class QualificationPlan:
    source_version: str
    model: str
    prompt_version: str
    requests: tuple[QualificationRequest, ...]
    duplicates_avoided: int
    cache_hits: int
    deferred_ids: tuple[str, ...]


def _overlap(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def build_qualification_plan(
    pdf: Path, pages: dict[int, PdfPageInfo], regions: list[BoundedRegion], *, model: str,
    prompt_version: str, verified_keys: frozenset[str] = frozenset(),
    max_input_tokens: int = _MAX_DOCUMENT_INPUT, max_output_tokens: int = _MAX_DOCUMENT_OUTPUT,
) -> QualificationPlan:
    if not 0 <= max_input_tokens <= _MAX_DOCUMENT_INPUT or not 0 <= max_output_tokens <= _MAX_DOCUMENT_OUTPUT:
        raise ValueError("Qualification budget exceeds document ceilings")
    source_version = sha256(pdf.read_bytes()).hexdigest()
    by_page = defaultdict(list)
    for region in regions[:_MAX_DOCUMENT_REGIONS]:
        page = pages.get(region.page)
        if page is None or normalize_odl_bbox(region.bbox, page) is None:
            raise ValueError(f"Expected a localized physical crop for {region.target_id}")
        by_page[region.page].append(region)

    grouped = defaultdict(list)
    seen: set[str] = set()
    seen_crops: dict[str, tuple[tuple[int, RepairKind], list[BoundedRegion], str, int, int, int]] = {}
    duplicates, cached = 0, 0
    deferred = [region.target_id for region in regions[_MAX_DOCUMENT_REGIONS:]]
    for number, page_regions in by_page.items():
        dpi = 120 if all(r.kind is RepairKind.FIGURE for r in page_regions) else 150
        unique_crops = {region.bbox: region for region in page_regions}
        images, _ = render_page_crops(pdf, number, pages[number], [
            CropRequest(region.target_id, region.bbox) for region in unique_crops.values()
        ], dpi=dpi)
        for region in page_regions:
            rendered = images.get(unique_crops[region.bbox].target_id)
            if rendered is None or rendered.used_full_page:
                deferred.append(region.target_id)
                continue
            crop_hash = sha256(rendered.image_bytes).hexdigest()
            identity = f"{source_version}\0{crop_hash}\0{region.kind}\0{model}\0{prompt_version}"
            key = sha256(identity.encode()).hexdigest()
            if key in seen:
                duplicates += 1
                if key in seen_crops:
                    seen_crops[key][1].append(region)
                continue
            seen.add(key)
            if key in verified_keys:
                cached += 1
                continue
            seen_crops[key] = ((number, region.kind), [region], crop_hash, rendered.width, rendered.height, dpi)

    for key, (group_key, assoc, crop_hash, width, height, dpi) in seen_crops.items():
        grouped[group_key].append(QualificationCrop(
            assoc[0], crop_hash, key, width, height, dpi, associated_targets=tuple(assoc),
        ))

    requests = []
    for (_, kind), pending in grouped.items():
        per_region = {
            RepairKind.FORMULA: 192, RepairKind.FIGURE: 256, RepairKind.OCR: 384, RepairKind.TABLE: 512,
        }[kind]
        while pending:
            crops = [pending.pop(0)]
            # Match the existing dispatch reservation's image allowance. These
            # are planning estimates until provider token accounting is available.
            input_tokens = 512 + 3000 + len(crops[0].region.target_id.encode())
            output_tokens = per_region
            if pending:
                extra_input = 3000 + len(pending[0].region.target_id.encode())
                if (input_tokens + extra_input <= max_input_tokens and per_region * 2 <= max_output_tokens
                        and not _overlap(crops[0].region.bbox, pending[0].region.bbox)):
                    crops.append(pending.pop(0))
                    input_tokens += extra_input
                    output_tokens += per_region
            if input_tokens > max_input_tokens or output_tokens > max_output_tokens:
                deferred.extend(crop.region.target_id for crop in crops)
                continue
            max_input_tokens -= input_tokens
            max_output_tokens -= output_tokens
            requests.append(QualificationRequest(tuple(crops), input_tokens, output_tokens))
    return QualificationPlan(source_version, model, prompt_version, tuple(requests), duplicates, cached, tuple(deferred))
