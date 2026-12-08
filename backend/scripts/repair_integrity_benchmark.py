"""Replay frozen PDF repair inputs and score the published Markdown and Phase 2 chunks."""
import argparse
import json
import re
import subprocess
import time
from collections import Counter
from hashlib import sha256
from pathlib import Path

from aws.bedrock import BedrockClient
from phase1.extraction.odl import ODLExtractionResult
from phase1.publication import native_blocks
from phase1.repair.service import PDFRepair
from phase2.chunking.narrative import chunk_text
from phase2.chunking.service import ContextAwareChunker
from tests.phase_one.test_phase1_repair_output_and_tables import (
    EXPECTED_EQUATIONS,
    EXPECTED_HEADINGS,
    TABLE_ROWS,
    _tool_response,
)

PAPERS = ("1706.03762v7", "2212.14776v3", "2304.10557v6")
REPO = Path(__file__).resolve().parents[2]
SNAPSHOT_HASHES = {
    "1706.03762v7": "61c278904f7161f5dcff47b969da2be1cb163aa505822b9957a17a64e5493441",
    "2212.14776v3": "cee0c2c1a57769f59164849024c65146c1f37cb7159dc5cbc390103208bcd0f3",
    "2304.10557v6": "5bb75db6cfffbeff565fc1b405032baaf824dcb693be09a2e0a2402f0d3458cc",
}


class RecordedRuntime:
    def __init__(self, recorded):
        self.recorded = recorded

    def converse(self, **kwargs):
        prompt = json.loads(kwargs["messages"][0]["content"][0]["text"])
        if isinstance(prompt, list):
            levels = self.recorded["heading_levels"]
            return _tool_response("submit_heading_repairs", {"patches": [
                {"target_id": heading["target_id"], "level": levels.get(heading["target_id"], heading["level"]),
                 "title": heading["text"]}
                for heading in prompt
            ]})
        figures = self.recorded["figures"]
        if "fragments" in prompt:
            return _tool_response("submit_fragment_batch_repair", {"patches": [
                {"target_id": fragment["target_id"], "status": "repaired",
                 "replacement": figures[fragment["target_id"]]["description"]}
                for fragment in prompt["fragments"] if fragment["target_id"] in figures
            ]})
        return _tool_response("submit_region_repair", {"status": "unresolved"})


class RecordedRepair(PDFRepair):
    """Inject recorded accepted image descriptions without asset or network access."""

    def __init__(self, recorded):
        super().__init__(lambda: BedrockClient(RecordedRuntime(recorded)))
        self.recorded = recorded["figures"]

    def _describe_image_bytes(self, adapter, png_bytes, target_ids):
        return self.recorded.get(target_ids[0], {}).get("description")

    def _describe_image_url(self, adapter, asset, target_ids):
        return self.recorded.get(target_ids[0], {}).get("description")


def frozen_input(root, paper):
    path = root / "inputs" / f"{paper}.json"
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == SNAPSHOT_HASHES[paper], path
    snapshot = json.loads(raw)
    pdf, = (REPO / "data" / "academic_research").rglob(f"{paper}.pdf")
    assert sha256(pdf.read_bytes()).hexdigest() == snapshot["sha256"], pdf
    return snapshot, pdf


def run(root, arm, paper, mode):
    snapshot, pdf = frozen_input(root, paper)
    extraction = ODLExtractionResult(**snapshot["data"])
    if mode == "replay":
        repair = RecordedRepair(json.loads((root / "recorded-responses.json").read_text())[paper])
    else:
        repair = PDFRepair()
    result = repair.repair(
        extraction, source_pdf=pdf, workspace_id="default", job_id=paper,
        deterministic_only=mode == "deterministic", stubbed=mode == "replay",
    )
    directory = result.write_run(root / arm, extraction.markdown)
    version = result.published_version
    data = json.loads((directory / "blocks.json").read_text())
    data.update(filename=f"{paper}.pdf", source_pages=[page.page for page in result.page_report])
    assert data["published_version"] == version
    (directory / "index-input.json").write_text(json.dumps(data, ensure_ascii=False))
    (directory / "mode.json").write_text(json.dumps({"mode": mode, "image_replies_injected": mode == "replay"}))
    print(arm, paper, result.document_status, len(result.unresolved), flush=True)


def layout_lines(pdf, page):
    return subprocess.check_output(["pdftotext", "-layout", "-f", str(page), "-l", str(page), pdf, "-"],
                                   text=True).splitlines()


def cifsdc_grid(pdf, page):
    lines = layout_lines(pdf, page)
    if page == 11:
        rows = [tuple(re.split(r"  +", line.strip())) for line in lines
                if re.match(r"^\s*(?:SM|ER|SpMax|SSM|HA)-[06]\s", line)]
        return ("Algorithm", "averaging layer", "attention mechanism", "accuracy", "FT", "NNZ(α)",
                "Dist(α)", "Ent(α)"), rows
    start = next(i for i, line in enumerate(lines) if line.startswith("Category ID"))
    header = lines[start]
    label, words = header.index("Label"), header.index("Words associated")
    rows = []
    for line in lines[start + 1:]:
        if not line.strip():
            break
        if line[0].isdigit():
            rows.append([line[:label].strip(), line[label:words].strip(), line[words:].strip()])
        else:
            rows[-1][-1] += " " + line[words:].strip()
    return ("Category ID", "Label", "Words associated"), [tuple(row) for row in rows]


def table_rows(block):
    return [tuple(cell["text"] for cell in row) for row in block.get("rows", ())]


def paper_checks(paper, md, data, pdf):
    blocks = data["blocks"]
    ids = {str(block["id"]): block for block in blocks}
    descriptions = {row["page"]: row["description"].lower() for row in data["figures"].values()}
    if paper == "1706.03762v7":
        formula = "\n\n".join(f"$$\n{equation}\n$$" for equation in EXPECTED_EQUATIONS)
        checks = {"page 6 exact equation pair": formula in md and ids.get("formula-183", {}).get("content") == formula}
        for tid, rows in TABLE_ROWS.items():
            block = ids.get(tid, {})
            checks[tid + " entire grid"] = bool(block and block.get("grid_verified") and tuple(table_rows(block)) == rows
                                                 and md.count(block["content"]) == 1)
        for level, title, prose in EXPECTED_HEADINGS:
            checks[f"heading {title}"] = f"\n{'#' * level} {title}\n\n{prose}\n" in md
        d13, d14, d15 = (descriptions.get(page, "") for page in (13, 14, 15))
        checks.update({
            "page 13 source visual details": "making" in d13 and ("more" in d13 or "difficult" in d13),
            "page 14 source visual details": ("upper" in d14 or "top" in d14) and ("lower" in d14 or "bottom" in d14)
            and "its" in d14 and ("law" in d14 or "application" in d14),
            "page 15 source visual details": "green" in d15 and "red" in d15,
        })
        return checks
    if paper == "2212.14776v3":
        checks = {}
        for page in (11, 22, 23, 24):
            headers, rows = cifsdc_grid(pdf, page)
            checks[f"page {page} entire grid"] = any(
                tuple(block.get("headers") or ()) == headers and table_rows(block) == rows
                and block.get("grid_verified") and md.count(block["content"]) == 1
                for block in blocks if block["page"] == page and block["type"] == "table"
            )
        p5 = ids.get("1223", {})
        algorithm = p5.get("pseudocode") or ""
        checks["page 5 Algorithm 1 layout and inequality"] = (
            "i ≠ i∗" in algorithm and "\n  xi = Independent-Draw(D0)" in algorithm
            and "\nReturn " in algorithm and f"```text\n{algorithm}\n```" in md
        )
        p6 = ids.get("1230", {})
        checks["pages 5–6 same source paragraph"] = (
            p6.get("source_pages") == [5, 6] and p6.get("source_block_ids") == [1230, 1232]
            and bool(p6.get("content") and p6["content"] in md and "foreground segment. Ideally" in p6["content"])
        )
        for page, ident in ((8, "1285"), (9, "1305")):
            block = ids.get(ident, {})
            checks[f"page {page} named axes attached"] = (
                block.get("axis_labels") == ["X2", "X1"] and block.get("caption", "") in md
                and block.get("figure_provenance") == "source_layout"
            )
        p18 = ids.get("1484", {})
        checks["page 18 source diagram reconstructed"] = (
            p18.get("type") == "figure" and p18.get("figure_provenance") == "source_layout"
            and set((1485, 1487, 1488, 1489, 1491, 1493, 1495)) <= set(p18.get("source_block_ids", ()))
            and "Focus Net" in p18.get("source_labels", ()) and p18.get("caption", "") in md
            and all(ids[str(ident)].get("status") == "excluded" for ident in (1487, 1488, 1489, 1491))
        )
        return checks
    return {
        f"page {page} Figure {number} kept out of heading/list markup": any(
            block["page"] == page and block["type"] == "caption"
            and (block.get("content") or "").startswith(f"Figure {number}:")
            and ("\n" + block["content"] + "\n") in md for block in blocks
        )
        for page, number in ((2, 1), (2, 2))
    }


def known_contamination(paper, raw):
    if paper != "2212.14776v3":
        return set()
    contaminated = set()
    for block in native_blocks(raw["elements"]):
        page = block["page"]
        left, bottom, right, top = block.get("bbox") or (0, 0, 0, 0)
        text = block.get("content") or ""
        if block["type"] not in {"paragraph", "text", "text block", "list item"}:
            continue
        if (
            page == 5 and 274 < bottom < 364 and 100 <= left < 116
            or page in (7, 8, 9, 10) and 552 <= bottom <= 700 and 90 <= left <= 500
            or page == 11 and 523 <= bottom <= 700 and 95 <= left <= 105
            or page == 18 and 620 <= bottom <= 695 and 106 <= left <= 501
            or page in (22, 23, 24) and (re.match(r"\d+\s+\w", text) or text.startswith("Category ID"))
        ):
            contaminated.add(str(block["id"]))
    return contaminated


def score(root, arms):
    metrics = {}
    for arm in arms:
        reports = {}
        for path in sorted((root / arm).glob("*/index-input.json")):
            directory = path.parent
            paper = directory.name
            snapshot_path = root / "inputs" / f"{paper}.json"
            snapshot, pdf = frozen_input(root, paper)
            data = json.loads(path.read_text())
            md = (directory / "published.md").read_text()
            assert (directory / "raw.md").read_text() == snapshot["data"]["markdown"]
            checks = paper_checks(paper, md, data, pdf)
            started = time.perf_counter()
            chunked = ContextAwareChunker().chunk(md, data)
            chunk_ms = (time.perf_counter() - started) * 1000
            (directory / "scored-chunked.json").write_text(json.dumps(chunked))
            counted = known_contamination(paper, snapshot["data"]) | additional_contamination(paper)
            bad_chunks = set()
            bad_blocks = set()
            for chunk in chunked["chunks"]:
                content = chunk_text(chunk, chunked["blocks"])
                bad = {str(ident) for ident in chunk["source_block_ids"]} & counted
                if bad or any(marker in content for marker in (
                    "100002i/d", "Operations Self-Attention", "EN-DE EN-FR EN-DE EN-FR ByteNet",
                    "S O F\n\nT M A X",
                )):
                    bad_chunks.add(chunk["id"])
                    bad_blocks.update(bad)
            integrity = integrity_checks(paper, md, data, snapshot["data"], chunked)
            unique = {
                str(issue["target_id"]) if issue.get("target_id") is not None
                else (issue["kind"], issue.get("page"), issue.get("line"))
                for issue in chunked["unresolved"]
            }
            t = json.loads((directory / "telemetry.json").read_text())
            calls = Counter(call["repair_kind"] for call in t["call_records"])
            # Fragment batches supply full-page images and ask for visual descriptions.
            visual = calls["image"] + calls["key_value"]
            reports[paper] = {
                "checks": checks, **integrity, "unique_unresolved": len(unique),
                "unresolved_by_reason": dict(Counter(issue.get("reason") for issue in chunked["unresolved"])),
                "by_call_kind": dict(calls), "repair_calls": t["calls_attempted"] - visual, "vision_calls": visual,
                "input_tokens": sum(c["input_tokens"] or 0 for c in t["call_records"]),
                "output_tokens": sum(c["output_tokens"] or 0 for c in t["call_records"]),
                "calls_unknown_tokens": sum(c["input_tokens"] is None or c["output_tokens"] is None for c in t["call_records"]),
                "timings_ms": t["timings"], "peak_rss_mib": t["peak_rss_bytes"] / 2**20,
                "peak_temp_kib": t["peak_temp_disk_bytes"] / 1024, "pages_rendered": t["pages_rendered"],
                "phase2_ms": chunk_ms, "contaminated_chunks": len(bad_chunks),
                "contaminated_source_blocks": sorted(bad_blocks), "chunks": len(chunked["chunks"]),
                "snapshot_sha256": sha256(snapshot_path.read_bytes()).hexdigest(),
            }
        assert len(reports) == 3
        metrics[arm] = reports
    return metrics


def additional_contamination(paper):
    if paper != "2212.14776v3":
        return set()
    # Positioned figure components and the separately verified Table 1 on
    # the appendix pages, inspected while closing the publication conflict.
    return set(map(str, (
        1412, 1407, 1416, 1418, 1405, 1423, 1403, 1426, 1429, 1401, 1393,
        115, 1119, 1124, 1127, 1129, 1130,
        1525, 1527, 1529, 1538, 1537, 1539, 1540, 1541, 1543,
        49, 51, 53, 56, 58, "blk-368", "blk-369", 64, 68, 70,
        75, 83, 85, 87, 89, 91, 93, 94, 96, 98, 100, 105, 108, 111,
    )))


def integrity_checks(paper, md, data, raw, chunked):
    source = native_blocks(raw["elements"])
    represented = {
        str(ident) for block in data["blocks"]
        for ident in (block["id"], *block.get("source_block_ids", ()))
    }
    conflicts = [issue for issue in chunked["unresolved"] if issue.get("reason") == "edit_conflict"]
    issues = {
        (str(issue.get("target_id")), issue.get("reason"))
        for issue in data["unresolved"]
    }
    checks = {
        "no_publication_conflicts": not conflicts,
        "tick_uncertainty_preserved": all(
            block["status"] == "unresolved"
            and (f"axis-{block['id']}", "axis_tick_glyphs_need_visual_verification") in issues
            for block in data["blocks"] if block.get("unverified_tick_glyphs")
        ),
        "no_missing_pages": not chunked["missing_pages"],
        "valid_source_references": not any(
            issue.get("reason") == "invalid_structural_reference" for issue in chunked["unresolved"]
        ),
    }
    ids = {str(block["id"]): block for block in data["blocks"]}
    if paper == "2212.14776v3":
        checks["each_target_plot_has_one_caption"] = all(
            (block := ids.get(ident, {})).get("caption")
            and md.count(block["caption"]) == 1
            and ids[str(block["caption_id"])]["content"] == block["caption"]
            for ident in ("1252", "1285", "1305", "1357", "49", "75")
        )
        checks["known_vector_signs_remain_unresolved"] = all(
            any(abs(glyph["bbox"][0] - x) < 1 and glyph["text"] == value
                for glyph in ids.get("1285", {}).get("unverified_tick_glyphs", ()))
            for x, value in ((335.98, "4"), (329.73, "8"))
        )
        checks["architecture_asset_retained"] = any(
            fragment["id"] == 72 and fragment.get("source")
            for fragment in ids.get("49", {}).get("source_fragments", ())
        )
        checks["page_19_table_kept_separate"] = any(
            block["type"] == "table" and block.get("grid_verified")
            and {1525, 1527, 1529} <= set(block.get("source_block_ids", ()))
            and len(block.get("rows", ())) == 10 and md.count(block["content"]) == 1
            for block in data["blocks"] if block["page"] == 19
        )
        join = ids.get("1230", {}).get("content", "")
        checks["joined_paragraph_publishes_once"] = (
            bool(join) and md.count(join) == 1 and "1232" not in ids
            and ids.get("1230", {}).get("source_block_ids") == [1230, 1232]
        )
    if paper == "2304.10557v6":
        note = next(line for line in raw["markdown"].splitlines() if line.startswith("- 2 Note that much"))
        checks["numbered_note_preserved"] = (
            md.count(note) == 1 and all(str(ident) != "h-47" for ident, _ in issues)
            and any(block.get("content") == note[2:] and block["type"] == "list item" for block in data["blocks"])
        )
    return {
        "integrity_checks": checks,
        "publication_conflicts": conflicts,
        "unrepresented_source_blocks": sorted(str(block["id"]) for block in source if str(block["id"]) not in represented),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run_parser = commands.add_parser("run")
    run_parser.add_argument("root", type=Path)
    run_parser.add_argument("arm")
    run_parser.add_argument("paper", choices=PAPERS)
    run_parser.add_argument("--mode", choices=("deterministic", "replay"), required=True)
    score_parser = commands.add_parser("score")
    score_parser.add_argument("root", type=Path)
    score_parser.add_argument("arms", nargs="+")
    score_parser.add_argument("--require-integrity", action="store_true")
    args = parser.parse_args()
    if args.command == "run":
        run(args.root, args.arm, args.paper, args.mode)
    else:
        metrics = score(args.root, args.arms)
        print(json.dumps(metrics, indent=2))
        if args.require_integrity and any(
            report["contaminated_chunks"] or report["unrepresented_source_blocks"]
            or not all(report["integrity_checks"].values())
            for papers in metrics.values() for report in papers.values()
        ):
            raise SystemExit(1)
