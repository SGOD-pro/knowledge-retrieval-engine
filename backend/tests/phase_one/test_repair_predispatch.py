"""Source-backed display and axis targets are identified before provider dispatch."""

from phase1.extraction.odl import ODLExtractionResult
from phase1.repair.contracts import _DamagedRegion
from phase1.repair.deterministic.rules import RuleProposal
from phase1.repair.pending import select_pending_targets
from phase1.repair.plan import FigureTargets, RepairChanges, RepairPlan
from phase1.repair.reconcile import reconcile_targets
from phase1.repair.source import read_source
from phase1.repair.structure.layout import PageLayout, SourceText
from phase1.repair.vision.rendering import PdfPageInfo
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, StreamObject


def _source(tmp_path, monkeypatch, markdown, blocks, rows, *, math_rules=()):
    path = tmp_path / "source.pdf"
    writer = PdfWriter()
    page = writer.add_blank_page(width=500, height=600)
    if math_rules:
        stream = StreamObject()
        stream.set_data("\n".join(f"{left} {600 - y} m {right} {600 - y} l S" for left, y, right in math_rules).encode())
        page[NameObject("/Contents")] = stream
        page["/Resources"][NameObject("/Font")] = DictionaryObject()
    with path.open("wb") as file:
        writer.write(file)
    monkeypatch.setattr(
        "phase1.repair.source.inspect_pdf_pages",
        lambda _path: {1: PdfPageInfo(1, (0, 0, 500, 600), (0, 0, 500, 600), 0)},
    )
    layout = PageLayout(600, rows)
    monkeypatch.setattr("phase1.repair.source.read_page_layout", lambda *_: layout)
    return read_source(ODLExtractionResult("doc", markdown, blocks, [], {}, {}), path)


def test_full_display_is_checked_before_dispatch_and_plain_cross_reference_is_not(tmp_path, monkeypatch):
    source = _source(
        tmp_path, monkeypatch, "P = (   )\n\nSee result (3).\n",
        [
            {"id": "math", "type": "formula", "damaged": True, "page number": 1,
             "bounding box": [24, 491, 80, 501],
             "content": "P = (   )"},
            {"id": "ref", "type": "paragraph", "page number": 1, "bounding box": [24, 405, 102, 415],
             "content": "See result (3)."},
        ],
        (
            (SourceText("P=(", 24, 99, 23, 10), SourceText(")", 72, 99, 8, 10),
             SourceText("(1)", 125, 99, 15, 10)),
            (SourceText("x", 51, 89, 8, 10),),
            (SourceText("y", 51, 109, 8, 10),),
            (SourceText("See result", 24, 185, 55, 10), SourceText("(3)", 86, 185, 16, 10)),
            (SourceText("Z = f(z)", 24, 225, 55, 10), SourceText("(4)", 125, 225, 16, 10)),
        ),
        math_rules=((48, 104, 63),),
    )
    plan, figures, changes = RepairPlan(), FigureTargets(), RepairChanges()
    plan.damaged_regions.extend((
        _DamagedRegion("fragmented-math", "formula", 0, 1, "P = (   )", 1, (24, 491, 80, 501)),
        _DamagedRegion("math", "formula", len(source.lines), len(source.lines), "P = (   )", 1, (24, 491, 80, 501)),
        _DamagedRegion("mixed-source", "formula", 0, 3, source.lines[0] + source.lines[2], 1, (24, 405, 102, 501)),
    ))
    reconcile_targets(source, plan, figures, changes)
    pending = select_pending_targets(source, plan, figures, changes, 10, False)

    assert set(plan.source_displays) == {"display-1-1-9900", "display-1-4-22500"}
    assert plan.source_displays["display-1-1-9900"]["content"] == r"$$P=(\frac{x}{y})$$"
    assert [region.target_id for region in pending.pending_regions] == ["mixed-source"]
    assert [(issue.target_id, issue.reason) for issue in changes.issues] == [
        ("display-1-4-22500", "formula_structure_unverified"),
    ]


def test_axis_review_is_detected_before_dispatch_and_verified_ticks_do_not_queue(tmp_path, monkeypatch):
    source = _source(
        tmp_path, monkeypatch, "X axis\n\nFigure 1. Example\n",
        [
            {"id": "plot", "type": "paragraph", "page number": 1, "bounding box": [20, 80, 120, 140],
             "content": "X axis"},
            {"id": "cap", "type": "caption", "page number": 1, "bounding box": [20, 65, 120, 75],
             "content": "Figure 1. Example"},
        ],
        (),
    )
    bbox = source.structured[0]["bbox"]
    update = {"type": "figure", "bbox": bbox, "figure_provenance": "source_layout",
              "unverified_tick_glyphs": [{"text": "2", "bbox": [23, 94, 28, 102]}]}
    monkeypatch.setattr(
        "phase1.repair.reconcile.figure_proposals",
        lambda *_args, **_kwargs: [RuleProposal(
            "R08", "plot", "figure", 0, 3, "Figure 1. Example\n", 1,
            "source_figure_components_attached", 92, {"plot": update},
        )],
    )
    plan, figures, changes = RepairPlan(), FigureTargets(), RepairChanges()
    reconcile_targets(source, plan, figures, changes)
    assert figures.axis_checks["axis-plot"].bbox == bbox
    assert not select_pending_targets(source, plan, figures, changes, 10, False).pending_source_figures
    assert [(issue.target_id, issue.reason) for issue in changes.issues] == [
        ("axis-plot", "axis_tick_glyphs_need_visual_verification"),
    ]

    update.pop("unverified_tick_glyphs")
    plan, figures, changes = RepairPlan(), FigureTargets(), RepairChanges()
    reconcile_targets(source, plan, figures, changes)
    assert not figures.axis_checks
    assert not changes.issues
