from pathlib import Path

import pytest
from phase1.repair.vision.qualification import (
    BoundedRegion,
    RepairKind,
    build_qualification_plan,
)
from phase1.repair.vision.rendering import inspect_pdf_pages

PDF = next((Path(__file__).resolve().parents[3] / "data").rglob("2304.10557v6.pdf"))


def test_plan_groups_separate_regions_and_reuses_verified_crop_keys():
    pages = inspect_pdf_pages(PDF)
    regions = [
        BoundedRegion("eq-1", 3, (160, 475, 280, 509), RepairKind.FORMULA),
        BoundedRegion("eq-1-copy", 3, (160, 475, 280, 509), RepairKind.FORMULA),
        BoundedRegion("eq-2", 3, (170, 333, 272, 350), RepairKind.FORMULA),
    ]
    plan = build_qualification_plan(PDF, pages, regions, model="nova-lite", prompt_version="1")
    assert len(plan.requests) == 1
    assert len(plan.requests[0].regions) == 2
    assert plan.duplicates_avoided == 1
    assert all(item.crop_width > 0 for item in plan.requests[0].regions)
    cached = frozenset(item.cache_key for item in plan.requests[0].regions)
    second = build_qualification_plan(PDF, pages, regions, model="nova-lite", prompt_version="1",
                                      verified_keys=cached)
    assert second.cache_hits == 2
    assert not second.requests


def test_plan_rejects_unlocalized_crop_and_honors_document_ceiling():
    pages = inspect_pdf_pages(PDF)
    outside = BoundedRegion("bad", 3, (-999, 0, 10, 20), RepairKind.OCR)
    with pytest.raises(ValueError, match="localized"):
        build_qualification_plan(PDF, pages, [outside], model="nova-lite", prompt_version="1")
    region = BoundedRegion("eq-1", 3, (160, 475, 280, 509), RepairKind.FORMULA)
    plan = build_qualification_plan(PDF, pages, [region], model="nova-lite", prompt_version="1",
                                    max_input_tokens=100)
    assert plan.deferred_ids == ("eq-1",)
    assert not plan.requests


def test_tight_budget_keeps_one_region_when_the_pair_does_not_fit():
    pages = inspect_pdf_pages(PDF)
    regions = [
        BoundedRegion("eq-1", 3, (160, 475, 280, 509), RepairKind.FORMULA),
        BoundedRegion("eq-2", 3, (170, 333, 272, 350), RepairKind.FORMULA),
    ]
    plan = build_qualification_plan(PDF, pages, regions, model="nova-lite", prompt_version="1",
                                    max_input_tokens=4000)
    request, = plan.requests
    assert [crop.region.target_id for crop in request.regions] == ["eq-1"]
    assert plan.deferred_ids == ("eq-2",)
