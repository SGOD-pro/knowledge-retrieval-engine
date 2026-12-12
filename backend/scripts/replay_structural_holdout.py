"""Run the frozen 2412.20875v1 extraction through PDFRepair and Phase 2 offline."""

import argparse
import json
import logging
import re
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from aws.bedrock import BedrockClient, BedrockImage
from phase1.extraction.odl import ODLExtractionResult
from phase1.publication import FIGURE_TYPES, native_blocks
from phase1.publication.grounding import ground_publication
from phase1.repair.service import PDFRepair
from phase1.repair.vision.rendering import (
    CropRequest,
    inspect_pdf_pages,
    render_page_crops,
)
from phase2.chunking.service import ContextAwareChunker

BACKEND = Path(__file__).resolve().parents[1]
NAME = "2412.20875v1"
PDF = BACKEND.parent / "data/academic_research/set_aside" / f"{NAME}.pdf"
FIXTURE = BACKEND / "tests/fixtures/structural_repair" / f"{NAME}.json"
PDF_SHA = "927420d4297edb4f6ff566961a14c98af54a458f44a9cdb9f587bb9079fa877e"
FIXTURE_SHA = "2a8f5d2baabc471533ca3950226cacf5fbb3949c0d6802f3aff3935ce273e51c"

# The diagrams are read from pages 2, 20 and 21 of the pinned PDF. Bind
# these three transcriptions to the actual source image sent to the adapter.
VISUAL_TRANSCRIPTIONS = {
    "105": "The vertical axis is Accuracy (%) and the horizontal axis is FLOPs (GFLOPs).",
    "454": "The vertical axis is Accuracy (%) and the horizontal axis is Images/Second.",
    "466": "The four panels show Total CPU Time, Total CUDA Time, Attention CPU Time, and MLP CPU Time, in seconds.",
}

# Source IDs located on each physical page during source qualification.
FIGURE_LABELS = {143, 141, 110, 159, 129, 127, 116, 108, 114, 112, 160, 152, 150, 147,
                 "blk-46", 91, "blk-48", 157, 156, 155}
TABLE_IDS = (
    {221, 220, 224, 223, 227, 226, 230, 229, 233, 232}, {60, 61}, {51, 53, 56, 58},
    {362, 361, 365, 364, "blk-289", "blk-290", 367, "blk-293", "blk-294", 370},
    {381, 380, 384, 383, 387, 386, 390, 389}, {443, 445, 447, 448},
    {460}, {472, 475, 478, 477}, {482, 484},
)
# Physical page, data row count, and a row transcribed from the source PDF.
TABLE_CHECKS = (
    (6, 12, ("A-MoD", "0.71", "69.76", "0.92", "71.8")),
    (14, 4, ("ViT-Large", "304.72", "191.21")),
    (15, 8, ("A-MoD", "52.6", "0.97")),
    (15, 12, ("0.709", "A-MoD", "78.32", "82.82", "84.68")),
    (16, 12, ("0.927", "A-MoD", "86.9", "89.75", "87.92")),
    (19, 8, ("DeiT-T", "A-MoD", "71.8", "0.9")),
    (20, 2, ("A-MoD (C =70%)", "3.8", "79.63")),
    (22, 4, ("DeiT-S", "300", "A-MoD", "76.63")),
    (22, 3, ("mAP", "39.6%", "38.6%", "39.9%")),
)
EXPECTED_SPANS = ((3,) * 4, (), (2,) * 4, (3,) * 4, (3,) * 4, (4, 4), (), (2,) * 4, ())


def digest(data):
    return sha256(data).hexdigest()


def tight(text):
    return re.sub(r"\s+", "", text)


def read_source_checks(data, markdown):
    figures = data["figures"]
    descriptions = {key: figure["description"].casefold() for key, figure in figures.items()}
    diagram = next((block for block in data["blocks"] if block.get("caption_id") == 162
                    and block["type"] == "figure"), {})
    components = {row.get("content"): row for row in diagram.get("source_fragments", ())}
    maps = components.get("Prev. Attention Maps", {}).get("bbox")
    reduce = components.get("Reduce Avg.", {}).get("bbox")
    scores = next((row["bbox"] for row in reversed(diagram.get("source_fragments", ()))
                   if row["content"] == "Routing Scores"), None)
    checks = {
        "p1 arXiv sidenote demoted": markdown.splitlines()[0].startswith("arXiv:"),
        "p1 document title at level 1": any(
            row["level"] == 1 and "MIXTURE-OFDEPTHS ROUTING" in row["text"] for row in data["headings"]
        ),
        "p2 Figure 1 accuracy and GFLOPs axes": all(
            text in descriptions.get("105", "") for text in ("accuracy", "gflops")
        ),
        "p2 Figure 2 attention maps, reduction, scores and router": bool(
            maps and reduce and scores and maps[1] < reduce[1] < scores[1] < scores[3]
            and abs(maps[0] - reduce[0]) < 2 and abs(maps[0] - scores[0]) < 2
            and "Router" in components and diagram["status"] == "evidence"
        ),
        "p20 Figure 18 accuracy and throughput axes": all(
            text in descriptions.get("454", "") for text in ("accuracy", "images/second")
        ),
        "p21 Figure 19 four timing panels": all(
            text in descriptions.get("466", "") for text in ("total cpu", "cuda", "attention cpu", "mlp cpu")
        ),
    }
    table_results = []
    for index, (page, count, source_row) in enumerate(TABLE_CHECKS, 1):
        table = next((row for row in data["blocks"] if row["type"] == "table" and row.get("page") == page
                      and row.get("grid_verified") and TABLE_IDS[index - 1] <= set(row.get("source_block_ids", ()))), {})
        rows = table.get("rows", [])
        spans = [cell["rowspan"] for row in rows for cell in row if cell.get("rowspan", 1) > 1]
        header_spans = [cell["colspan"] for row in table.get("header_rows", ()) for cell in row if cell["colspan"] > 1]
        first_row_preserved = any(tight("|".join(cell["text"] for cell in row)) == tight("|".join(source_row)) for row in rows)
        passed = (
            len(rows) == count and first_row_preserved and spans == list(EXPECTED_SPANS[index - 1])
            and header_spans == ([2, 2] if index == 1 else [])
        )
        checks[f"p{page} Table {index} source grid, data rows and spans"] = passed
        table_results.append({
            "number": index, "page": page, "passed": passed, "expected_rows": count,
            "headers": table.get("headers"), "header_rows": table.get("header_rows"),
            "rows": rows, "rowspans": spans, "header_colspans": header_spans, "source_ids": table.get("source_block_ids"),
        })
    return checks, table_results


def write_json(path, value, *, compact=False):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=None if compact else 2) + "\n")


def replay(output):
    assert digest(PDF.read_bytes()) == PDF_SHA
    assert digest(FIXTURE.read_bytes()) == FIXTURE_SHA
    extraction = ODLExtractionResult(**json.loads(FIXTURE.read_text()))
    source = native_blocks(extraction.elements)
    images = defaultdict(list)
    sources = {}
    for block in source:
        if block["type"] in FIGURE_TYPES and block.get("source") and block.get("bbox"):
            ident = str(block["id"])
            images[block["page"]].append(CropRequest(ident, block["bbox"]))
            sources[block["source"]] = ident
    pages = inspect_pdf_pages(PDF)
    crops = {}
    for page, requests in images.items():
        rendered, _ = render_page_crops(PDF, page, pages[page], requests)
        crops.update((ident, crop.image_bytes) for ident, crop in rendered.items())
    transcription_by_crop = {digest(BedrockImage.from_bytes(crops[ident]).data): text
                             for ident, text in VISUAL_TRANSCRIPTIONS.items()}
    observed = []

    class OfflineRuntime:
        def converse(self, **kwargs):
            content = kwargs["messages"][0]["content"]
            request = content[0]["text"]
            if request == "Describe the attached figure.":
                crop = digest(content[1]["image"]["source"]["bytes"])
                observed.append({"kind": "image", "crop_sha256": crop})
                text = transcription_by_crop.get(crop, "UNREADABLE")
            elif "Repair the structure" in kwargs["system"][0]["text"]:
                observed.append({"kind": "heading"})
                text = json.dumps({"patches": [
                    {"target_id": row["target_id"], "title": row["text"], "level": 0}
                    for row in json.loads(request) if row["text"].startswith("arXiv:")
                ]})
            else:
                observed.append({"kind": "structure"})
                row = json.loads(request)
                text = json.dumps({**row, "status": "unreadable", "replacement": "", "evidence_text": ""})
            return {"output": {"message": {"content": [{"text": text}]}}, "stopReason": "end_turn"}

    result = PDFRepair(lambda: BedrockClient(OfflineRuntime()), load_image=lambda url: crops[sources[url]]).repair(
        extraction, source_pdf=PDF, job_id=NAME, stubbed=True, max_workers=1,
    )
    run = result.write_run(output, extraction.markdown)
    data = json.loads((run / "blocks.json").read_text())
    figure_boxes = {str(block["id"]): block.get("bbox") for block in data["blocks"]}
    for ident, transcription in VISUAL_TRANSCRIPTIONS.items():
        crop_sha = digest(crops[ident])
        if ((record := data["figures"].get(ident)) and record["description"] == transcription
                and record.get("crop_sha256") == crop_sha):
            record["verification"] = {
                "kind": "source_transcription", "pdf_sha256": PDF_SHA,
                "crop_sha256": crop_sha, "bbox": figure_boxes[ident], "figure_id": ident, "page": record["page"],
                "description_sha256": digest(transcription.encode("utf-8")),
            }
    data = ground_publication(result.markdown, data, PDF)
    write_json(run / "blocks.json", data)
    chunks = ContextAwareChunker().chunk(result.markdown, {**data, "filename": PDF.name, "source_pages": list(pages)})
    checks, tables = read_source_checks(data, result.markdown)
    contaminated_ids = FIGURE_LABELS.union(*TABLE_IDS)
    contamination = [
        {"chunk": chunk["id"], "source_ids": sorted(map(str, contaminated_ids.intersection(chunk["source_block_ids"])))}
        for chunk in chunks["chunks"] if contaminated_ids.intersection(chunk["source_block_ids"])
    ]
    telemetry = result.telemetry
    assert len(observed) == telemetry.calls_attempted
    write_json(run / "chunked.json", chunks, compact=True)
    write_json(run / "requests.json", observed)
    metrics = {
        "pdf_sha256": PDF_SHA, "fixture_sha256": FIXTURE_SHA,
        "source_checks_passed": sum(checks.values()), "source_checks_total": len(checks),
        "source_checks": checks, "tables": tables,
        "contamination": contamination,
        "narrative_chunks": len(chunks["chunks"]),
        "coverage": {
            "physical_pages": len(pages), "phase2_pages": chunks["total_pages"],
            "missing_pages": chunks["missing_pages"], "blocks": chunks["coverage"],
            "phase1_unresolved": len(result.unresolved), "phase2_unresolved": len(chunks["unresolved"]),
            "phase2_unresolved_by_reason": Counter(issue["reason"] for issue in chunks["unresolved"]),
            "unknown_page_block_ids": chunks["unknown_page_block_ids"],
            "phase1_status": result.document_status, "phase2_status": chunks["status"],
        },
        "provider": {
            "live_requests": 0, "stub_requests": len(observed),
            "calls_by_kind": Counter(call.repair_kind for call in telemetry.call_records),
            "retry_attempts": telemetry.calls_retried, "billed_tokens": None,
            "metered_cost_usd": None,
        },
        "publication_sha256": digest((run / "published.md").read_bytes()),
    }
    write_json(run / "metrics.json", metrics)
    return metrics, data, chunks, result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    logging.basicConfig(level=logging.ERROR)
    metrics, _, _, _ = replay(args.output)
    print(json.dumps({key: value for key, value in metrics.items() if key != "tables"}, indent=2))
