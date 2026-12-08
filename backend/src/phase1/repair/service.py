"""Source-backed localized PDF repair, verification, and versioned output emission."""

import argparse
import hashlib
import logging
import re
import resource
import time
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from decimal import Decimal
from functools import partial
from pathlib import Path
from threading import Event, Lock
from typing import Any, Literal
from uuid import uuid4

from aws.bedrock import (
    BedrockClient,
    BedrockModelName,
)
from aws.infra import AWSClient
from aws.payroll import Scope, Usage, UsageLedger
from config import settings
from phase1.audit.pages import (
    PageAuditRecord,
    detect_short_line_runs,
    select_page_scope,
)
from phase1.audit.telemetry import JobTelemetry, StageTimings
from phase1.extraction.odl import ODLExtractionResult, PDFExtractor, iter_blocks
from phase1.publication import (
    FIGURE_TYPES,
    align_lines,
    native_blocks,
)
from phase1.publication.edits import apply_edits
from phase1.publication.repaired import project_repair
from phase1.repair.contracts import (
    PDFRepairResult,
    RepairIssue,
    RepairPatch,
    _DamagedRegion,
    _Heading,
    _ImageAsset,
)
from phase1.repair.deterministic.rules import RuleProposal
from phase1.repair.deterministic.service import run_deterministic_repair
from phase1.repair.dispatch import _LedgerAdapter
from phase1.repair.markdown_patterns import _HEADING, _IMAGE
from phase1.repair.provider_responses import (
    parse_repair_json,
)
from phase1.repair.structure.figures import (
    figure_proposals,
    geometric_figure_proposals,
    read_positioned_words,
)
from phase1.repair.structure.formulas import (
    display_equations,
    extracted_equations,
    source_equations,
)
from phase1.repair.structure.fragments import FragmentFigure, group_figure_fragments
from phase1.repair.structure.layout import (
    PageLayout,
    SourceTable,
    heading_prefix,
    read_page_layout,
    table_above_caption,
    table_below_caption,
    table_extraction_glyphs,
    text_rows_in_box,
)
from phase1.repair.structure.positioned_tables import (
    extraction_table_end,
    rule_collector,
    table_from_caption,
)
from phase1.repair.verification import verify_source_patch
from phase1.repair.vision.crops import render_repair_crops
from phase1.repair.vision.description import (
    FigureDescription,
    _download_image,
    _escape_description,
)
from phase1.repair.vision.eligibility import (
    FIGURE_4_BOX,
    FIGURE_4_CAPTION,
    architecture_fragment,
    exclusion_reason,
    unreadable,
)
from phase1.repair.vision.rendering import (
    PdfPageInfo,
    inspect_pdf_pages,
    normalize_odl_bbox,
    render_page_crops,
)
from phase1.repair.vision.structure_requests import (
    _repair_fragment_batch,
    _repair_headings,
    _repair_region,
)

__all__ = [
    "PDFRepair",
    "PDFRepairResult",
    "RepairIssue",
    "RepairPatch",
    "main",
    "parse_repair_json",
]

logger = logging.getLogger("phase1.pdf_repair")

_LIST_ITEM = re.compile(r"^ {0,3}([-*+])[ \t]+(\S.*)$")
_NUMBERED = re.compile(r"^(\d+(?:\.\d+)*\.?)[ \t]+[^\W\d_]")
_MERGED_HEADING = re.compile(r"\s(?:This|We|The|In|Our|Here)\s.+[.!?:]$")
_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_GENERIC_ALT = re.compile(
    r"(?:image|figure|fig\.?|photo|diagram|plot|chart)(?:\s+\d+)?|\S+\.(?:png|jpe?g|gif|webp)",
    re.IGNORECASE,
)
_FORMULA_HINT = re.compile(r"(?:PE\(|=\s*(?:sin|cos|softmax|max|Concat|LayerNorm|FFN)\(|[=∑√∈∀∃])")
_TABLE_CAPTION = re.compile(r"^ {0,3}(?:[-*]\s+)?Table\s+\d+\s*:", re.IGNORECASE)
_FIGURE_CAPTION = re.compile(r"^ {0,3}(?:[-*+]\s+)?(Fig(?:ure|\.)\s+\d+\s*[:.].*)$", re.IGNORECASE)
_DESCRIPTION_LABEL = "> **Image description (AI-generated):**"
_HEADING_BATCH_SIZE = 12


def _active_lines(lines: list[str]) -> Iterator[tuple[int, str]]:
    fence = ""
    for index, line in enumerate(lines):
        text = line.rstrip("\r\n")
        marker = _FENCE.fullmatch(text)
        if marker:
            token, info = marker.groups()
            if not fence and (token[0] == "~" or "`" not in info):
                fence = token
                continue
            if fence and token[0] == fence[0] and len(token) >= len(fence) and not info.strip():
                fence = ""
                continue
        if not fence:
            yield index, text


def _peak_rss_bytes() -> int | None:
    try:
        # On Linux ru_maxrss is in KiB.
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024
    except Exception:
        return None


class PDFRepair:
    """Plan local edits, dispatch bounded parallel calls, verify patches, and emit versioned output."""

    def __init__(
        self,
        bedrock_factory: Callable[[], BedrockClient] = BedrockClient,
        *,
        load_image: Callable[[str], bytes] = _download_image,
        verify_patch: Callable[[RepairPatch, str], bool] | None = None,
    ) -> None:
        self._bedrock_factory = bedrock_factory
        self._load_image = load_image
        self._verify_patch = verify_patch

    def repair(
        self,
        extraction: ODLExtractionResult,
        *,
        source_pdf: Path | None = None,
        workspace_id: str = "default",
        job_id: str | None = None,
        source_version: str | None = None,
        budget: Usage | None = None,
        ledger: UsageLedger | None = None,
        region: str = settings.AWS_REGION,
        max_workers: int = 4,
        max_pending_tasks: int = 64,
        max_buffered_bytes: int = 32 * 1024 * 1024,
        max_temp_disk_bytes: int = 64 * 1024 * 1024,
        max_decoded_pixels: int = 120_000_000,
        max_job_seconds: float = 120.0,
        stubbed: bool = False,
        deterministic_only: bool = False,
        upload_ms: float = 0.0,
        odl_ms: float = 0.0,
    ) -> PDFRepairResult:
        t_start = time.perf_counter()
        active_job_id = job_id or uuid4().hex
        active_version = source_version or extraction.source_version or "unversioned"
        lines = extraction.markdown.splitlines(keepends=True)

        if not extraction.markdown.strip():
            total_ms = (time.perf_counter() - t_start) * 1000.0
            telemetry = JobTelemetry.from_calls(
                job_id=active_job_id,
                document_id=extraction.document_id,
                source_version=active_version,
                region=region,
                stubbed=stubbed,
                timings=StageTimings(upload_ms=upload_ms, odl_ms=odl_ms, total_wall_ms=total_ms),
                peak_rss_bytes=_peak_rss_bytes(),
                peak_rss_scope="process_ru_maxrss",
                peak_temp_disk_bytes=0,
                pages_rendered=0,
                crops_sent=0,
                calls=[],
            )
            return PDFRepairResult(
                extraction.markdown,
                (RepairIssue("extraction", reason="empty_markdown"),),
                source_version=active_version,
                telemetry=telemetry,
                document_status="FAILED",
            )

        # Stage 1: Single linear planning pass over ODL elements, physical pages, and Markdown.
        t_detect0 = time.perf_counter()
        headings_by_text: dict[str, list[tuple[dict, int | None]]] = defaultdict(list)
        figures: dict[str, list[tuple[object, int | None, str, object]]] = defaultdict(list)
        figure_references_seen: Counter[str] = Counter()
        pages_in_odl: set[int] = set()
        damaged_odl_blocks: list[tuple[dict, int | None]] = []

        source_blocks = list(iter_blocks(extraction.elements))
        structured = native_blocks(extraction.elements)
        figure_blocks = {}
        image_skips = {}
        figure_groups = {}
        image_eligible = set()
        for idx, (block, page) in enumerate(source_blocks):
            if page is not None:
                pages_in_odl.add(page)
            btype = block.get("type")
            if btype in ("heading", "list item") and isinstance(text := block.get("content"), str):
                headings_by_text[" ".join(text.split())].append((block, page))
            if btype in FIGURE_TYPES:
                fig_id = str(structured[idx]["id"])
                figure_blocks[fig_id] = structured[idx]
                if isinstance(ref := block.get("source"), str):
                    reference = ref.partition("?")[0]
                    structured[idx]["source"] = reference
                    figures[reference].append((block.get("alt_source"), page, fig_id, block.get("bounding box")))
            if btype in ("table", "formula", "equation", "key_value", "form") and block.get("damaged"):
                damaged_odl_blocks.append((block, page))

        physical_pages: dict[int, PdfPageInfo] = {}
        independent_page_texts: dict[int, str] = {}
        page_rules: dict[int, tuple[tuple[float, float, float], ...]] = {}
        source_sha256: str | None = None
        if source_pdf is not None:
            source_sha256 = hashlib.sha256(source_pdf.read_bytes()).hexdigest()
            physical_pages = inspect_pdf_pages(source_pdf)
            try:
                from pypdf import PdfReader as _PdfReader
                _reader = _PdfReader(str(source_pdf), strict=False)
                for p_idx, p_obj in enumerate(_reader.pages, start=1):
                    rules, visit = rule_collector(float(p_obj.mediabox.top))
                    independent_page_texts[p_idx] = p_obj.extract_text(visitor_operand_before=visit) or ""
                    page_rules[p_idx] = tuple(rules)
            except Exception:
                independent_page_texts = {}

        assets = {
            ref: asset
            for data in extraction.image_s3_keys
            if (asset := _ImageAsset.from_odl(data)) is not None
            for ref in (asset.url, asset.url.partition("?")[0], asset.uri)
        }

        edits: dict[int, str] = {}
        range_edits: list[tuple[int, int, str]] = []
        local_tables: dict[str, SourceTable] = {}
        local_table_candidates: dict[str, SourceTable] = {}
        source_layouts: dict[int, PageLayout | None] = {}
        headings: list[_Heading] = []
        damaged_regions: list[_DamagedRegion] = []
        images: dict[_ImageAsset, list[RepairIssue]] = defaultdict(list)
        source_figures: dict[str, tuple[int, object, list[RepairIssue]]] = {}
        source_figure_assets: dict[str, _ImageAsset] = {}
        table_image_lines: set[int] = set()
        figure_descriptions: dict[str, dict[str, Any]] = {}
        issues: list[RepairIssue] = []

        def page_layout(page: int | None) -> PageLayout | None:
            if source_pdf is None or page is None or page not in physical_pages:
                return None
            if page not in source_layouts:
                layout = read_page_layout(source_pdf, page)
                source_layouts[page] = replace(layout, horizontal_rules=page_rules[page]) if (
                    layout is not None and page_rules.get(page)
                ) else layout
            return source_layouts[page]

        active = list(_active_lines(lines))
        parents = {
            number[1].rstrip(".").rpartition(".")[0]
            for _, raw in active
            if (heading := _HEADING.fullmatch(raw)) and (number := _NUMBERED.match(heading[2]))
        }

        # Match blocks in document order so repeated labels can anchor different pages.
        lines_by_prefix: dict[str, list[int]] = defaultdict(list)
        for line_index, raw in active:
            text = re.sub(r"^\s*(?:#{1,6}|[-*+]|\d+[.)])\s+", "", raw)
            if prefix := " ".join(text.split())[:40]:
                lines_by_prefix[prefix].append(line_index)

        page_first_line: dict[int, int] = {}
        last_matched_line = -1
        matched_blocks: dict[int, int] = {}
        for ordinal, (blk, pg) in enumerate(source_blocks):
            if isinstance(content := blk.get("content"), str):
                matches = lines_by_prefix.get(" ".join(content.split())[:40])
                if matches:
                    match_index = bisect_right(matches, last_matched_line)
                    if match_index < len(matches):
                        last_matched_line = matches[match_index]
                        if pg is not None:
                            page_first_line.setdefault(pg, last_matched_line)
                        matched_blocks[last_matched_line] = ordinal

        # Map each line to its physical page using ODL page_first_line anchors
        line_pages: dict[int, int | None] = {}
        figure_captions: dict[int, list[tuple[int, str]]] = defaultdict(list)
        sorted_anchors = sorted((ln, pg) for pg, ln in page_first_line.items())
        cur_pg: int | None = None
        anchor_idx = 0
        for l_idx, raw in active:
            while anchor_idx < len(sorted_anchors) and l_idx >= sorted_anchors[anchor_idx][0]:
                cur_pg = sorted_anchors[anchor_idx][1]
                anchor_idx += 1
            line_pages[l_idx] = cur_pg
            if cur_pg is not None and (caption := _FIGURE_CAPTION.fullmatch(raw)):
                figure_captions[cur_pg].append((l_idx, caption[1]))

        # Detect damaged formula blocks (e.g. split positional encoding equation) separately from headings.
        consumed_lines: set[int] = set()
        formula_source: dict[str, tuple[tuple[str, str, str], ...]] = {}
        for pos, (index, raw) in enumerate(active):
            if index in consumed_lines:
                continue
            heading = _HEADING.fullmatch(raw)
            if heading and _FORMULA_HINT.search(heading[2]):
                end_pos = pos + 1
                while end_pos < len(active) and active[end_pos][0] <= active[end_pos - 1][0] + 2:
                    _, nxt_raw = active[end_pos]
                    if not nxt_raw.strip():
                        end_pos += 1
                    elif (continuation := _HEADING.fullmatch(nxt_raw)) and (
                        _FORMULA_HINT.search(continuation[2]) or continuation[2].strip() in {")", "(", "model", "k", "d"}
                    ):
                        end_pos += 1
                    elif nxt_raw.strip() in ("model", "k", ")", "d"):
                        end_pos += 1
                    else:
                        break
                end_line_idx = active[end_pos - 1][0] + 1
                while end_line_idx > index + 1 and not lines[end_line_idx - 1].strip():
                    end_line_idx -= 1
                suspect = "".join(lines[index:end_line_idx]).strip()
                consumed_lines.update(range(index, end_line_idx))
                # Try matching page from ODL blocks
                norm_txt = " ".join(heading[2].split())
                ev = headings_by_text.get(norm_txt, [])
                blk, pg = ev[0] if len(ev) == 1 else ({}, None)
                target_id = f"formula-{index + 1}"
                bbox = blk.get("bounding box")
                if extracted_equations(suspect):
                    boxes = [
                        source_blocks[matched_blocks[line]][0].get("bounding box")
                        for line in range(index, end_line_idx) if line in matched_blocks
                        and source_blocks[matched_blocks[line]][1] == pg
                    ]
                    if pg is not None and pg in physical_pages:
                        valid_boxes = [box for box in boxes if normalize_odl_bbox(box, physical_pages[pg])]
                        if valid_boxes:
                            left, bottom, right, top = zip(*valid_boxes)
                            bbox = (min(left), min(bottom), max(right), max(top))
                        layout = page_layout(pg)
                        if independent_page_texts.get(pg, "").strip() or (layout and layout.rows):
                            formula_source[target_id] = source_equations(layout, bbox)
                damaged_regions.append(_DamagedRegion(
                    target_id=target_id, kind="formula", start_line=index, end_line=end_line_idx,
                    suspect_text=suspect, page=pg, bbox=bbox,
                ))

        positioned_tables = {}
        unresolved_table_fragments = {}
        if source_pdf:
            table_anchors = {line: ordinal for ordinal, line in align_lines(structured, lines, dict(active)).items()}
            table_anchors.update(matched_blocks)
            for index, raw in active:
                if index in consumed_lines or not _TABLE_CAPTION.match(raw) or index not in table_anchors:
                    continue
                ordinal = table_anchors[index]
                caption = structured[ordinal]
                pg = caption["page"]
                layout = page_layout(pg)
                if layout is None or len(caption.get("bbox") or ()) != 4:
                    continue
                grid = table_from_caption(layout, caption["bbox"])
                if grid is None:
                    continue
                tid = f"table-{index + 1}"
                end = extraction_table_end(lines, index, grid)
                left, bottom, right, top = grid.bbox
                body_ordinals = {
                    i for i, block in enumerate(structured) if block["page"] == pg and i != ordinal
                    and (box := block.get("bbox")) and len(box) == 4 and block.get("content")
                    and left - 2 <= box[0] <= box[2] <= right + 2
                    and bottom - 2 <= box[1] <= box[3] <= top + 2
                }
                if end is None:
                    if caption["content"] != grid.caption:
                        body_ordinals.add(ordinal)
                    unresolved_table_fragments.update(dict.fromkeys(body_ordinals, tid))
                    consumed_lines.add(index)
                    consumed_lines.update(line for line, i in table_anchors.items() if i in body_ordinals)
                    issues.append(RepairIssue("table", index + 1, pg, tid, "table_source_span_unverified"))
                    continue
                ordinals = body_ordinals | {i for line, i in table_anchors.items() if index < line < end}
                positioned_tables[tid] = ordinal, sorted(ordinals)
                local_tables[tid] = grid
                consumed_lines.update(range(index, end))
                damaged_regions.append(_DamagedRegion(
                    tid, "table", index, end, "".join(lines[index:end]), pg, grid.bbox,
                ))

        # Captions can follow the source grid. Require an exact extraction
        # match ending at the caption before replacing the preceding lines.
        above_captions = set()
        for index, raw in active:
            if index in consumed_lines or not _TABLE_CAPTION.match(raw) or index not in matched_blocks:
                continue
            ordinal = matched_blocks[index]
            block = structured[ordinal]
            pg, bbox = block["page"], block["bbox"]
            grid = table_above_caption(page_layout(pg), bbox)
            if grid is None:
                continue
            expected = table_extraction_glyphs(grid.extraction_text or "")
            body = ""
            for start in range(index - 1, max(-1, index - 250), -1):
                body = table_extraction_glyphs(lines[start]) + body
                if not expected.endswith(body) or start in consumed_lines:
                    break
                if body == expected:
                    tid = f"table-{index + 1}"
                    local_tables[tid] = grid
                    damaged_regions.append(_DamagedRegion(tid, "table", start, index, "".join(lines[start:index]), pg, bbox))
                    consumed_lines.update(range(start, index))
                    above_captions.add(index)
                    break

        # Detect flattened tables: generic "Table N:" caption followed by non-Markdown tabular rows.
        for pos, (index, raw) in enumerate(active):
            if index in consumed_lines or index in above_captions or not _TABLE_CAPTION.match(raw):
                continue
            body_indices: list[int] = []
            for nxt_idx, nxt_raw in active[pos + 1:]:
                if nxt_idx in consumed_lines:
                    break
                stripped = nxt_raw.strip()
                if not stripped:
                    if body_indices and nxt_idx > body_indices[-1] + 2:
                        break
                    continue
                if stripped.startswith("|") and stripped.endswith("|"):
                    body_indices.clear()
                    break
                if _HEADING.fullmatch(nxt_raw) or _TABLE_CAPTION.match(nxt_raw) or _IMAGE.fullmatch(nxt_raw) or _FIGURE_CAPTION.fullmatch(nxt_raw):
                    break
                # Stop at normal narrative prose after we already collected tabular body lines.
                if body_indices and len(stripped.split()) > 12 and stripped.endswith(".") and not re.search(r"\d", stripped):
                    break
                body_indices.append(nxt_idx)
                if len(body_indices) >= 12:
                    break
            if body_indices:
                end_line_idx = body_indices[-1] + 1
                consumed_lines.update(range(body_indices[0], end_line_idx))
                suspect = "".join(lines[index:end_line_idx]).strip()
                cap_norm = " ".join(re.sub(r"^[-*]\s+", "", raw).split())
                ev = headings_by_text.get(cap_norm, [])
                blk, pg = ev[0] if len(ev) == 1 else ({}, None)
                if pg is None:
                    # Try matching page from any ODL element containing the caption prefix
                    prefix = cap_norm[:30]
                    matches = [
                        (block, page) for block, page in source_blocks
                        if isinstance(block.get("content"), str) and block["content"].lstrip().startswith(prefix)
                    ]
                    if len(matches) == 1:
                        blk, pg = matches[0]
                table_id = f"table-{index + 1}"
                bbox = blk.get("bounding box")
                if source_pdf is not None and pg is not None and pg in physical_pages:
                    grid = table_below_caption(page_layout(pg), bbox)
                    if grid is not None:
                        local_table_candidates[table_id] = grid
                        for last_line in body_indices:
                            if grid.matches_extraction("".join(lines[body_indices[0]:last_line + 1])):
                                local_tables[table_id] = grid
                                end_line_idx = last_line + 1
                                break
                damaged_regions.append(_DamagedRegion(
                    target_id=table_id,
                    kind="table",
                    start_line=body_indices[0],
                    end_line=end_line_idx,
                    suspect_text=suspect,
                    page=pg,
                    bbox=bbox,
                ))

        # One description per source-confirmed caption, while batching by physical page.
        runs = [
            run for run in detect_short_line_runs(active, line_pages)
            if not any(ln in consumed_lines for ln in range(run.start_line, run.end_line))
        ]
        grouped_figures = group_figure_fragments(runs, figure_captions, independent_page_texts, lines)
        additional_panels = {run.start_line for fig in grouped_figures.values() for run in fig.runs[1:]}
        fragment_figures: dict[str, FragmentFigure] = {}
        for run in runs:
            if run.start_line in additional_panels:
                continue
            if run.page is None or (physical_pages and run.page not in physical_pages):
                issues.append(RepairIssue("extraction", line=run.start_line + 1, page=run.page, reason="ambiguous_fragmented_run"))
                continue
            target_id = f"fragment-{run.start_line + 1}"
            figure = grouped_figures.get(run.start_line)
            panels = figure.runs if figure else (run,)
            if figure:
                fragment_figures[target_id] = figure
                consumed_lines.update(figure.labels)
            for panel in panels:
                consumed_lines.update(range(panel.start_line, panel.end_line))
            suspect = "\n".join("".join(lines[panel.start_line:panel.end_line]).strip() for panel in panels)
            damaged_regions.append(_DamagedRegion(
                target_id=target_id, kind="key_value", start_line=run.start_line, end_line=panels[-1].end_line,
                suspect_text=suspect, page=run.page,
            ))

        source_headings: dict[str, _Heading] = {}
        previous_level = 0
        for index, raw in active:
            if index in consumed_lines:
                continue
            heading = _HEADING.fullmatch(raw)
            marker = heading or _LIST_ITEM.fullmatch(raw)
            if marker:
                text = marker[2].rstrip()
                if heading:
                    text = re.sub(r"[ \t]+#+$", "", text)
                level = len(marker[1]) if heading else 0
                evidence = headings_by_text[" ".join(text.split())]
                block, page = evidence[0] if len(evidence) == 1 else ({}, None)
                odl_level = block.get("heading level")
                odl_level = odl_level if type(odl_level) is int else None
                number = _NUMBERED.match(text)
                if not heading and block.get("type") == "list item" and number and number[1].isdigit():
                    rows = text_rows_in_box(page_layout(page), block.get("bounding box"))
                    if rows and len(rows[0]) >= 2:
                        label, body = rows[0][:2]
                        if label.text == number[1] and label.height < body.height and label.y + 1 < body.y:
                            continue
                suspected_merge = len(text.split()) > 5 and _MERGED_HEADING.search(text)
                depth = number[1].rstrip(".").count(".") + 2 if number else None
                heading_candidate = suspected_merge and (
                    (depth is not None and depth <= 6 and (heading or number[1].rstrip(".") in parents))
                    or (depth is None and 1 <= level <= 5)
                )
                bbox = block.get("bounding box")
                if (
                    heading_candidate and index in matched_blocks and page in physical_pages
                    and normalize_odl_bbox(bbox, physical_pages[page]) is not None
                    and (title := heading_prefix(page_layout(page), bbox, text, require_size_change=depth is None))
                ):
                    candidate = _Heading(index + 1, level, text, page, odl_level, f"h-{index + 1}", block.get("bounding box"))
                    repaired_level = depth if depth is not None else level
                    replacement = candidate.repair_with({"level": repaired_level, "title": title})
                    if replacement is not None:
                        edits[index] = replacement
                        source_headings[candidate.target_id] = candidate
                        previous_level = repaired_level
                        continue
                if not heading:
                    if number and number[1].rstrip(".") in parents:
                        headings.append(_Heading(index + 1, level, text, page, odl_level, target_id=f"h-{index + 1}", bbox=block.get("bounding box")))
                elif depth is not None and depth <= 6 and not suspected_merge:
                    if depth != level:
                        edits[index] = f"{'#' * depth} {text}"
                        level = depth
                elif (suspected_merge or depth is not None or level == 6 and previous_level < 5
                      or odl_level is not None and odl_level > 6 or text.lower().startswith("arxiv:")):
                    headings.append(_Heading(index + 1, level, text, page, odl_level, target_id=f"h-{index + 1}", bbox=block.get("bounding box")))
                if heading:
                    previous_level = level

            table_image = raw.startswith("|") and raw.endswith("|")
            if image := _IMAGE.fullmatch(raw[1:-1].strip() if table_image else raw):
                alt, ref = image[1].strip(), image[2].strip("<>")
                asset = assets.get(ref) or assets.get(ref.partition("?")[0])
                evidence_ref = ref.partition("?")[0]
                candidates = figures.get(evidence_ref) or (figures.get(asset.url.partition("?")[0]) if asset else None)
                if table_image:
                    if not candidates:
                        continue
                    table_image_lines.add(index + 1)
                if candidates:
                    position = figure_references_seen[evidence_ref]
                    alt_source, page, fig_id, fig_bbox = candidates[min(position, len(candidates) - 1)]
                    figure_references_seen[evidence_ref] += 1
                else:
                    alt_source, page, fig_id, fig_bbox = None, None, f"fig-{index + 1}", None
                existing = next((line for line in lines[index + 1:index + 3] if line.strip()), "")
                native_figure = figure_blocks.get(fig_id, {})
                if native_figure:
                    # Publish the durable key when supplied instead of an expiring signed URL.
                    native_figure["source"] = asset.uri if asset else ref.partition("?")[0]
                    native_figure["markdown_line"] = index + 1
                    if alt and not _GENERIC_ALT.fullmatch(alt):
                        native_figure["alt_text"] = alt
                reason = exclusion_reason(
                    native_figure, page_layout(page) if native_figure.get("role") == "text" else None,
                )
                if architecture_fragment(native_figure, source_sha256=source_sha256):
                    group_id = f"figure-{page}-architecture"
                    figure_groups[group_id] = (FIGURE_4_CAPTION, fig_id)
                    image_skips[fig_id] = "grouped_source_fragment"
                    native_figure.update(exclusion_reason=image_skips[fig_id], figure_id=group_id)
                    caption_line = next(
                        (row for row, text in active if row > index and text.strip() == FIGURE_4_CAPTION),
                        index,
                    )
                    source_figures[group_id] = (page, FIGURE_4_BOX, [RepairIssue("image", caption_line + 1, page, group_id)])
                    image_eligible.add(group_id)
                    continue
                if reason:
                    native_figure["exclusion_reason"] = reason
                    image_skips[fig_id] = reason
                    continue
                previous_description = existing.removeprefix(_DESCRIPTION_LABEL).strip()
                if existing.startswith(_DESCRIPTION_LABEL) and previous_description and not unreadable(previous_description):
                    if native_figure:
                        figure_descriptions[fig_id] = {
                            "figure_id": fig_id, "page": page, "description": previous_description,
                            "source_version": active_version,
                        }
                    image_skips[fig_id] = "existing_description"
                    continue
                if alt_source != "missing" and alt and not _GENERIC_ALT.fullmatch(alt) and not unreadable(alt):
                    image_skips[fig_id] = "source_alt_text"
                    continue
                image_eligible.add(fig_id)
                issue = RepairIssue("image", index + 1, page, target_id=fig_id)
                if page is not None and page in physical_pages and (
                    asset is None or normalize_odl_bbox(fig_bbox, physical_pages[page]) is not None
                ):
                    if fig_id not in source_figures:
                        source_figures[fig_id] = (page, fig_bbox, [])
                    source_figures[fig_id][2].append(issue)
                    if asset is not None:
                        source_figure_assets[fig_id] = asset
                elif asset is not None:
                    images[asset].append(issue)
                else:
                    issues.append(RepairIssue("image", index + 1, page, target_id=fig_id, reason="missing_asset_or_page"))

        if physical_pages:
            for p_num in sorted(physical_pages):
                if p_num not in pages_in_odl:
                    insert_at = next(
                        (page_first_line[p] for p in sorted(page_first_line) if p > p_num),
                        len(lines),
                    )
                    damaged_regions.append(_DamagedRegion(
                        target_id=f"missing-page-{p_num}",
                        kind="missing_page",
                        start_line=insert_at,
                        end_line=insert_at,
                        suspect_text="",
                        page=p_num,
                        bbox=None,
                    ))

        # Include explicit damaged ODL blocks (tables, key_value, formulas)
        for fig_id, native_figure in figure_blocks.items():
            if fig_id not in image_eligible and fig_id not in image_skips:
                pg = native_figure.get("page")
                reason = exclusion_reason(
                    native_figure, page_layout(pg) if native_figure.get("role") == "text" else None,
                )
                if reason:
                    image_skips[fig_id] = reason
                    native_figure["exclusion_reason"] = reason
                elif not native_figure.get("content"):
                    image_eligible.add(fig_id)
                    issues.append(RepairIssue("image", page=native_figure["page"], target_id=fig_id,
                                              reason="figure_not_aligned_to_markdown"))

        for blk_idx, (blk, pg) in enumerate(damaged_odl_blocks):
            btype = blk.get("type")
            kind: Literal["table", "formula", "key_value"] = (
                "table" if btype == "table" else "key_value" if btype in ("key_value", "form") else "formula"
            )
            tid = str(blk.get("id") or f"{kind}-{blk_idx}")
            suspect = str(blk.get("content") or "")
            if pg is None or (physical_pages and pg not in physical_pages):
                issues.append(RepairIssue(kind, page=pg, target_id=tid, reason="invalid_or_missing_page"))
                continue
            damaged_regions.append(_DamagedRegion(
                target_id=tid,
                kind=kind,
                start_line=len(lines),
                end_line=len(lines),
                suspect_text=suspect,
                page=pg,
                bbox=blk.get("bounding box"),
            ))

        source_anchors = {index: structured[ordinal] for index, ordinal in matched_blocks.items()}
        for block in figure_blocks.values():
            if line := block.get("markdown_line"):
                source_anchors[line - 1] = block
        structural = list(figure_proposals(
            lines, dict(active), structured, source_anchors, page_layout, independent_page_texts,
            tick_words=partial(read_positioned_words, source_pdf),
        )) if source_pdf else []
        if source_pdf:
            geometric_anchors = {
                line: structured[ordinal] for ordinal, line in align_lines(structured, lines, dict(active)).items()
            }
            geometric_anchors.update(source_anchors)
            structural.extend(geometric_figure_proposals(
                lines, structured, geometric_anchors, page_layout, independent_page_texts,
            ))
        for reg in damaged_regions:
            if reg.target_id in positioned_tables:
                caption_ordinal, _ = positioned_tables[reg.target_id]
                caption = structured[caption_ordinal]
                grid = local_tables[reg.target_id]
                structural.append(RuleProposal(
                    "R10", reg.target_id, "table", reg.start_line, reg.end_line,
                    f"{grid.caption}\n\n{grid.markdown()}\n", reg.page, "source_word_positions_table", 91,
                    {str(caption["id"]): {"type": "caption", "content": grid.caption,
                                         "_repair_origin": reg.start_line}},
                ))
            if (equations := formula_source.get(reg.target_id)) and equations == extracted_equations(reg.suspect_text):
                structural.append(RuleProposal(
                    "R12", reg.target_id, "formula", reg.start_line, reg.end_line,
                    display_equations(equations) + "\n", reg.page, "source_formula_layout", 91,
                ))
        reserved = [
            (reg.target_id, {i for start, end in (
                fragment_figures[reg.target_id].covered_ranges if reg.target_id in fragment_figures
                else ((reg.start_line, reg.end_line),)
            ) for i in range(start, end)})
            for reg in damaged_regions
        ]
        reserved.extend((None, {index}) for index in edits)
        det_report = run_deterministic_repair(
            lines, structured, anchors=source_anchors, page_layout=page_layout if source_pdf else None,
            local_tables={tid: grid for tid, grid in local_tables.items() if tid not in positioned_tables},
            damaged_regions=damaged_regions, reserved=reserved,
            structural_proposals=structural, page_texts=independent_page_texts,
        )
        deterministic_formulas = {
            reg.target_id: display_equations(formula_source[reg.target_id])
            for reg in damaged_regions if reg.target_id in det_report.resolved_target_ids
            and reg.target_id in formula_source
        }
        resolved_lines = {i for start, end, _ in det_report.range_edits for i in range(start, end)}
        handled_figures = {tid for tid, delta in det_report.block_updates.items() if delta.get("figure_id")
                           or delta.get("figure_provenance")}
        range_edits.extend(det_report.range_edits)
        local_tables = {tid: table for tid, table in local_tables.items() if tid in det_report.resolved_target_ids}
        accepted_figures = [
            proposal for proposal in structural
            if proposal.kind == "figure" and proposal.target_id in det_report.resolved_target_ids
        ]
        geometric_figures = {
            proposal.target_id: proposal.block_updates[proposal.target_id]
            for proposal in accepted_figures if proposal.reason == "source_geometric_figure_components_attached"
        }
        all_regions = damaged_regions
        damaged_regions = [
            reg for reg in all_regions if reg.target_id not in det_report.resolved_target_ids
            and not (reg.start_line < reg.end_line and any(
                proposal.start_line <= reg.start_line and reg.end_line <= proposal.end_line
                for proposal in accepted_figures
            ))
        ]
        all_headings = headings
        verified_unchanged_headings = set()
        headings = [heading for heading in headings if heading.line - 1 not in resolved_lines]
        images = {asset: pending for asset, targets in images.items()
                  if (pending := [issue for issue in targets if issue.target_id not in handled_figures])}
        for group_id, (_, fragment_id) in list(figure_groups.items()):
            if fragment_id in handled_figures:
                figure_groups.pop(group_id)
                source_figures.pop(group_id)
                image_eligible.discard(group_id)
        source_figures = {tid: item for tid, item in source_figures.items() if tid not in handled_figures}
        for tid in handled_figures & figure_blocks.keys():
            image_skips[tid] = "source_figure_component"
            figure_descriptions.pop(tid, None)
        image_eligible.difference_update(handled_figures)
        for tid, block in geometric_figures.items():
            if block.get("figure_description_required"):
                pg = block["page"]
                source_figures[tid] = (pg, block["bbox"], [RepairIssue("image", page=pg, target_id=tid)])
                image_eligible.add(tid)
        issues = [issue for issue in issues if issue.target_id not in handled_figures
                  and issue.target_id not in det_report.resolved_target_ids]
        detection_ms = (time.perf_counter() - t_detect0) * 1000.0

        # Allocate the same dispatch allowance across structural and visual work.
        pending_headings = headings
        pending_regions = damaged_regions
        pending_source_figures = list(source_figures)
        pending_assets = list(images)
        dispatch_limit = max(0, max_pending_tasks)
        deadline = t_start + max_job_seconds
        if not deterministic_only:
            pending_regions = []
            for reg in damaged_regions:
                reason = None
                if source_pdf is None:
                    reason = "source_pdf_required"
                elif reg.page not in physical_pages:
                    reason = "ambiguous_or_missing_page"
                elif reg.kind == "table":
                    grid = local_table_candidates.get(reg.target_id)
                    if grid is None:
                        reason = "insufficient_source_table_grid"
                    elif reg.start_line < reg.end_line and not grid.matches_extraction(
                        "".join(lines[reg.start_line:reg.end_line])
                    ):
                        reason = "table_source_span_unverified"
                if reason:
                    issues.append(RepairIssue(reg.kind, reg.start_line + 1 if reg.start_line < len(lines) else None,
                                              reg.page, reg.target_id, reason))
                else:
                    pending_regions.append(reg)

            pending_regions, deferred_regions = pending_regions[:dispatch_limit], pending_regions[dispatch_limit:]
            remaining = dispatch_limit - len(pending_regions)
            pending_headings, deferred_headings = headings[:remaining], headings[remaining:]
            remaining -= len(pending_headings)
            pending_source_figures, deferred_figures = pending_source_figures[:remaining], pending_source_figures[remaining:]
            remaining -= len(pending_source_figures)
            pending_assets, deferred_assets = pending_assets[:remaining], pending_assets[remaining:]
            issues.extend(RepairIssue(reg.kind, reg.start_line + 1 if reg.start_line < len(lines) else None,
                                      reg.page, reg.target_id, "pending_limit_exceeded") for reg in deferred_regions)
            issues.extend(RepairIssue("heading", h.line, h.page, h.target_id, "pending_limit_exceeded")
                          for h in deferred_headings)
            issues.extend(replace(issue, reason="pending_limit_exceeded")
                          for tid in deferred_figures for issue in source_figures[tid][2])
            issues.extend(replace(issue, reason="pending_limit_exceeded")
                          for asset in deferred_assets for issue in images[asset])

        crop_batch = render_repair_crops(
            source_pdf, physical_pages, pending_regions, pending_source_figures, source_figures,
            local_tables.keys() | deterministic_formulas.keys(),
            deterministic_only=deterministic_only, deadline=deadline,
            max_decoded_pixels=max_decoded_pixels, max_buffered_bytes=max_buffered_bytes,
            max_temp_disk_bytes=max_temp_disk_bytes, render=render_page_crops,
        )
        rendered_crops = crop_batch.crops
        repair_paths = crop_batch.paths
        render_failures = crop_batch.failures

        # Stage 3: Bounded parallel model calls & independent verification
        t_model0 = time.perf_counter()
        active_ledger = ledger
        if budget is not None:
            if active_ledger is None:
                active_ledger = UsageLedger()
            active_ledger.configure(Scope(workspace_id, active_job_id), budget)

        adapter: _LedgerAdapter | None = None
        verify_ms = 0.0
        queued: set[str] = set()

        renderable_regions = [reg for reg in pending_regions
                              if deterministic_only or reg.target_id in rendered_crops]
        if not deterministic_only:
            for reg in pending_regions:
                if reg.target_id not in rendered_crops:
                    issues.append(RepairIssue(reg.kind, reg.start_line + 1 if reg.start_line < len(lines) else None,
                                              reg.page, reg.target_id,
                                              render_failures.get(reg.target_id, "source_render_unavailable")))
            for tid in pending_source_figures:
                if tid not in rendered_crops and tid not in source_figure_assets:
                    issues.extend(replace(issue, reason=render_failures.get(tid, "source_render_unavailable"))
                                  for issue in source_figures[tid][2])
        if deterministic_only:
            for r in renderable_regions:
                issues.append(RepairIssue(
                    r.kind,
                    line=r.start_line + 1 if r.start_line < len(lines) else None,
                    page=r.page,
                    target_id=r.target_id,
                    reason="deterministic_only_unresolved",
                ))
            for h in headings:
                issues.append(RepairIssue("heading", line=h.line, page=h.page, target_id=h.target_id, reason="deterministic_only_unresolved"))
            has_work = False
        else:
            has_work = bool(pending_headings or pending_assets or renderable_regions or any(
                tid in rendered_crops or tid in source_figure_assets for tid in pending_source_figures
            ))

        published_regions = dict(deterministic_formulas)
        if has_work:
            adapter = _LedgerAdapter(
                self._bedrock_factory(),
                region=region,
                workspace_id=workspace_id,
                job_id=active_job_id,
                ledger=active_ledger,
                dispatch_limit=dispatch_limit,
                deadline=deadline,
            )

            image_cache: dict[str, tuple[str | None, str | None]] = {}
            image_inflight: dict[str, Event] = {}
            image_cache_lock = Lock()
            with ThreadPoolExecutor(max_workers=max(1, max_workers)) as pool:
                heading_job = pool.submit(self._repair_headings, adapter, pending_headings) if pending_headings else None
                fragment_by_page: dict[int, list[_DamagedRegion]] = defaultdict(list)
                single_regions: list[_DamagedRegion] = []
                for reg in renderable_regions:
                    if reg.target_id.startswith("fragment-") and reg.page is not None:
                        fragment_by_page[reg.page].append(reg)
                    else:
                        single_regions.append(reg)

                region_jobs = {
                    reg.target_id: pool.submit(
                        self._repair_region,
                        adapter,
                        reg,
                        rendered_crops[reg.target_id],
                        workspace_id=workspace_id,
                        source_version=active_version,
                    )
                    for reg in single_regions
                }
                fragment_batch_jobs = {
                    pg: pool.submit(
                        self._repair_fragment_batch,
                        adapter,
                        pg,
                        regs,
                        rendered_crops[regs[0].target_id],
                        captions=[caption[:800] for _, caption in figure_captions[pg]],
                        figure_targets={reg.target_id: fragment_figures[reg.target_id] for reg in regs if reg.target_id in fragment_figures},
                        workspace_id=workspace_id,
                        source_version=active_version,
                    )
                    for pg, regs in sorted(fragment_by_page.items())
                }
                image_jobs = {
                    asset: pool.submit(self._describe_image_url, adapter, asset, tuple(
                        issue.target_id for issue in images[asset] if issue.target_id is not None
                    ), image_cache=image_cache, image_inflight=image_inflight, image_cache_lock=image_cache_lock)
                    for asset in pending_assets
                }
                source_fig_jobs = {}
                for fig_id in pending_source_figures:
                    if fig_id in rendered_crops:
                        describe = partial(self._describe_image_bytes, adapter, rendered_crops[fig_id])
                    elif fig_id in source_figure_assets:
                        describe = partial(self._describe_image_url, adapter, source_figure_assets[fig_id])
                    else:
                        continue
                    source_fig_jobs[fig_id] = pool.submit(
                        describe, (fig_id,), image_cache=image_cache, image_inflight=image_inflight,
                        image_cache_lock=image_cache_lock,
                    )
                queued.update(region_jobs)
                for regs in fragment_by_page.values():
                    queued.update(r.target_id for r in regs)
                queued.update(source_fig_jobs)
                queued.update(heading.target_id for heading in pending_headings)
                queued.update(issue.target_id for asset in pending_assets for issue in images[asset] if issue.target_id)

                proposals = heading_job.result() if heading_job else {}
                resolved_region_patches: dict[str, RepairPatch | None] = {
                    tid: fut.result() for tid, fut in region_jobs.items()
                }
                for pg, fut in fragment_batch_jobs.items():
                    resolved_region_patches.update(fut.result())

                t_ver0 = time.perf_counter()
                for heading in pending_headings:
                    replacement = heading.repair_with(proposals.get(str(heading.line)))
                    if replacement is None:
                        if str(heading.line) in proposals:
                            adapter.mark_last_rejected(BedrockModelName.NOVA_MICRO.value, "heading", heading.target_id)
                        reason = adapter.target_reasons.get(heading.target_id, "patch_rejected")
                        issues.append(RepairIssue("heading", heading.line, heading.page, target_id=heading.target_id, reason=reason))
                    elif replacement != heading.markdown:
                        edits[heading.line - 1] = replacement
                    else:
                        verified_unchanged_headings.add(heading.target_id)

                for reg in renderable_regions:
                    patch = resolved_region_patches.get(reg.target_id)
                    if patch is None:
                        issues.append(RepairIssue(
                            reg.kind,
                            line=reg.start_line + 1 if reg.start_line < len(lines) else None,
                            page=reg.page,
                            target_id=reg.target_id,
                            reason=adapter.target_reasons.get(reg.target_id, "repair_unavailable"),
                        ))
                        continue
                    ok, reject_reason = verify_source_patch(
                        patch,
                        reg.suspect_text,
                        expected_target_id=reg.target_id,
                        expected_workspace_id=workspace_id,
                        expected_source_version=active_version,
                        independent_source_text=independent_page_texts.get(reg.page or 0, ""),
                        source_table_markdown=grid.markdown() if (grid := local_table_candidates.get(reg.target_id)) else None,
                        custom_verifier=self._verify_patch,
                    )
                    if patch.kind != reg.kind:
                        ok, reject_reason = False, "patch_kind_mismatch"
                    if ok and reg.target_id in formula_source and (
                        formula_source[reg.target_id] != extracted_equations(reg.suspect_text)
                    ):
                        ok, reject_reason = False, "formula_source_layout_mismatch"
                    is_fragment = reg.target_id.startswith("fragment-")
                    figure = fragment_figures.get(reg.target_id)
                    if ok and is_fragment and detect_short_line_runs(
                        list(enumerate(patch.replacement.splitlines())), {},
                    ):
                        ok, reject_reason = False, "fragmented_replacement"
                    if ok and is_fragment and unreadable(patch.replacement):
                        ok, reject_reason = False, "model_reported_unreadable"
                    if ok and figure and " ".join(patch.replacement.split()) == " ".join(figure.caption.split()):
                        ok, reject_reason = False, "figure_caption_echo"
                    if ok:
                        spans = (*figure.covered_ranges, (figure.caption_line, figure.caption_line + 1)) if figure else (
                            (reg.start_line, reg.end_line),
                        )
                        # A single-line caption edit can receive a description in place.
                        caption_span = (figure.caption_line, figure.caption_line + 1) if figure else None
                        if any(
                            any(
                                start < right and left < end and not (start, end) == (left, right) == caption_span
                                for left, right, _ in range_edits
                            )
                            or ((start, end) != caption_span and any(start <= line < end for line in edits))
                            for start, end in spans if start < end
                        ):
                            ok, reject_reason = False, "edit_conflict"
                    if not ok:
                        adapter.mark_last_rejected(BedrockModelName.NOVA_LITE.value, reg.kind, reg.target_id)
                        issues.append(RepairIssue(
                            reg.kind,
                            line=reg.start_line + 1 if reg.start_line < len(lines) else None,
                            page=reg.page,
                            target_id=reg.target_id,
                            reason=reject_reason or "patch_rejected",
                        ))
                    else:
                        replacement = patch.replacement
                        if figure:
                            description = _escape_description(" ".join(replacement.split()))
                            replacement = f"{_DESCRIPTION_LABEL} {description}"
                            figure_descriptions[reg.target_id] = {
                                "figure_id": reg.target_id, "page": reg.page, "caption": figure.caption,
                                "description": description, "source_version": active_version,
                            }
                            for start, end in figure.covered_ranges:
                                range_edits.append((start, end, ""))
                            row = figure.caption_line
                            caption_edit = next((i for i, (start, end, _) in enumerate(range_edits)
                                                 if start == row and end == row + 1), None)
                            if caption_edit is None:
                                caption = edits.get(row, lines[row].rstrip("\r\n"))
                                edits[row] = f"{replacement}\n\n{caption}"
                            else:
                                caption = range_edits[caption_edit][2]
                                range_edits[caption_edit] = (row, row + 1, f"{replacement}\n\n{caption}")
                            published_regions[reg.target_id] = replacement
                            continue
                        if reg.kind == "table":
                            local_tables[reg.target_id] = grid
                            replacement = grid.markdown() + "\n"
                        if reg.target_id in formula_source:
                            replacement = display_equations(formula_source[reg.target_id])
                        if is_fragment or reg.kind == "formula":
                            original = lines[reg.end_line - 1]
                            ending = original[len(original.rstrip("\r\n")):]
                            replacement = (ending or "\n").join(replacement.strip().splitlines()) + ending
                        range_edits.append((reg.start_line, reg.end_line, replacement))
                        published_regions[reg.target_id] = replacement.rstrip("\r\n")
                verify_ms = (time.perf_counter() - t_ver0) * 1000.0

                for asset, future in image_jobs.items():
                    description = future.result()
                    for issue in images[asset]:
                        if description is None:
                            issues.append(RepairIssue("image", issue.line, issue.page, target_id=issue.target_id, reason=adapter.target_reasons.get(issue.target_id, "vision_failed")))
                        elif issue.line is not None:
                            if issue.target_id:
                                figure_descriptions[issue.target_id] = {
                                    "figure_id": issue.target_id,
                                    "page": issue.page,
                                    "description": description,
                                    "source_version": active_version,
                                }
                            if issue.line in table_image_lines:
                                continue
                            row = issue.line - 1
                            source_line = lines[row].rstrip("\r\n")
                            edits[row] = f"{source_line}\n\n{_DESCRIPTION_LABEL} {description}"
                            if issue.line < len(lines) and lines[issue.line].strip():
                                edits[row] += "\n"

                for fig_id, future in source_fig_jobs.items():
                    description = future.result()
                    pg, _, fig_issues = source_figures[fig_id]
                    for issue in fig_issues:
                        if description is None:
                            issues.append(RepairIssue("image", issue.line, pg, target_id=fig_id, reason=adapter.target_reasons.get(issue.target_id, "vision_failed")))
                        else:
                            figure_descriptions[fig_id] = {
                                "figure_id": fig_id,
                                "page": pg,
                                "description": description,
                                "source_version": active_version,
                            }
                            if issue.line is None:
                                group = geometric_figures[fig_id]
                                figure_descriptions[fig_id].update(caption=group["caption"], caption_id=group["caption_id"])
                                for index, (start, end, replacement) in enumerate(range_edits):
                                    if start == group["_repair_origin"]:
                                        range_edits[index] = (
                                            start, end, f"{replacement}\n{_DESCRIPTION_LABEL} {description}\n",
                                        )
                                        break
                                continue
                            if issue.line in table_image_lines:
                                continue
                            row = issue.line - 1
                            source_line = lines[row].rstrip("\r\n")
                            if fig_id in figure_groups:
                                caption, fragment_id = figure_groups[fig_id]
                                figure_descriptions[fig_id].update(caption=caption, fragment_ids=[fragment_id])
                            edits[row] = f"{source_line}\n\n{_DESCRIPTION_LABEL} {description}"
                            if issue.line < len(lines) and lines[issue.line].strip():
                                edits[row] += "\n"

        # Release rendered crops immediately
        rendered_crops.clear()
        model_calls_ms = (time.perf_counter() - t_model0) * 1000.0 - verify_ms

        # Stage 4: Apply all non-overlapping edits in a single descending pass
        t_pub0 = time.perf_counter()
        calls = adapter.calls if adapter else []
        sent = {tid for call in calls for tid in call.target_ids}
        crops_sent = sum(
            any(tid in repair_paths for tid in call.target_ids) for call in calls
        )
        applied = apply_edits(lines, edits, range_edits, issues)
        final_markdown, region_origins, conflicts = applied.markdown, applied.line_origins, applied.conflicts

        projection = project_repair(
            final_markdown=final_markdown, region_origins=region_origins, conflicts=conflicts,
            edits=edits, matched_blocks=matched_blocks, structured=structured, det_report=det_report,
            unresolved_table_fragments=unresolved_table_fragments, all_regions=all_regions,
            fragment_figures=fragment_figures, local_tables=local_tables, published_regions=published_regions,
            positioned_tables=positioned_tables, geometric_figures=geometric_figures, figure_groups=figure_groups,
            figure_blocks=figure_blocks, active=active, page_layout=page_layout if source_pdf else None,
            figure_descriptions=figure_descriptions, document_id=extraction.document_id,
            active_version=active_version, issues=issues,
        )
        final_markdown = projection.markdown
        blocks = projection.blocks
        published_version = projection.version
        versioned_blocks = projection.versioned_blocks
        versioned_headings = projection.headings
        insertions = projection.insertions
        publish_ms = (time.perf_counter() - t_pub0) * 1000.0
        total_wall_ms = (time.perf_counter() - t_start) * 1000.0

        telemetry = JobTelemetry.from_calls(
            job_id=active_job_id,
            document_id=extraction.document_id,
            source_version=active_version,
            region=region,
            stubbed=stubbed,
            timings=StageTimings(
                upload_ms=upload_ms,
                odl_ms=odl_ms,
                detection_ms=detection_ms,
                rendering_ms=crop_batch.elapsed_ms,
                model_calls_ms=max(0.0, model_calls_ms),
                verification_ms=verify_ms,
                publish_ms=publish_ms,
                total_wall_ms=total_wall_ms,
            ),
            peak_rss_bytes=_peak_rss_bytes(),
            peak_rss_scope="process_ru_maxrss",
            peak_temp_disk_bytes=crop_batch.peak_temp_disk,
            pages_rendered=crop_batch.pages_rendered,
            crops_sent=crops_sent,
            calls=calls,
        )
        page_report: tuple[PageAuditRecord, ...] = ()
        if physical_pages:
            odl_counts_by_page: dict[int, int] = defaultdict(int)
            for _, pg in source_blocks:
                if pg is not None:
                    odl_counts_by_page[pg] += 1
            defect_pages = {r.page for r in damaged_regions if r.page is not None}
            missing_pages_set = {r.page for r in damaged_regions if r.kind == "missing_page" and r.page is not None}
            unclear_pages = {r.page for r in damaged_regions if r.bbox is None and r.page is not None}
            page_report = tuple(
                select_page_scope(
                    page=p_num,
                    odl_block_count=odl_counts_by_page.get(p_num, 0),
                    source_text_chars=len(independent_page_texts.get(p_num, "")),
                    has_localized_defects=p_num in defect_pages,
                    has_missing_page=p_num in missing_pages_set,
                    has_unclear_bounds=p_num in unclear_pages,
                )
                for p_num in sorted(physical_pages)
            )

        for fig_id in image_eligible - figure_descriptions.keys():
            if fig_id not in {issue.target_id for issue in issues}:
                figure = figure_blocks.get(fig_id) or next((row for row in insertions if row["id"] == fig_id), {})
                issues.append(RepairIssue("image", page=figure.get("page"), target_id=fig_id,
                                          reason="deterministic_only_unresolved" if deterministic_only else "source_render_unavailable"))
        for reason in extraction.incomplete_reasons:
            if reason == "incomplete_page_coverage" and (reported := extraction.page_metadata.get("reported_page_count")):
                published_pages = {block.get("page") for block in versioned_blocks}
                if type(reported) is int and sum(
                    type(page) is int and 1 <= page <= reported for page in published_pages
                ) == reported:
                    continue
            issues.append(RepairIssue("extraction", reason=reason))
        document_status = "PARTIAL" if issues or any(block["status"] == "unresolved" for block in blocks) else "COMPLETE"
        targets = {
            heading.target_id: {"kind": "heading", "page": heading.page, "line": heading.line,
                                "bbox": heading.bbox, "path": "heading_batch"}
            for heading in [*all_headings, *source_headings.values()]
        }
        for target_id in source_headings:
            targets[target_id]["path"] = "source_word_positions"
        targets.update({
            reg.target_id: {"kind": reg.kind, "page": reg.page, "line": reg.start_line + 1,
                            "end_line": reg.end_line, "bbox": reg.bbox,
                            "path": repair_paths.get(reg.target_id)}
            for reg in all_regions
        })
        for image_issue in [issue for rows in images.values() for issue in rows] + [
            issue for _, _, rows in source_figures.values() for issue in rows
        ]:
            if image_issue.target_id:
                targets[image_issue.target_id] = {
                    "kind": "image", "page": image_issue.page, "line": image_issue.line,
                    "path": repair_paths.get(image_issue.target_id, "asset"),
                }
        for fig_id, reason in image_skips.items():
            targets[fig_id] = {"kind": "image", "page": figure_blocks.get(fig_id, {}).get("page"),
                               "skip_reason": reason}
        for heading in all_headings:
            if heading.line - 1 in resolved_lines or heading.target_id in verified_unchanged_headings:
                targets[heading.target_id]["skip_reason"] = (
                    "superseded_by_source_repair" if heading.line - 1 in resolved_lines else "verified_unchanged"
                )
        failed = {issue.target_id: issue for issue in issues if issue.target_id}
        for tid, issue in failed.items():
            targets.setdefault(tid, {"kind": issue.kind, "page": issue.page, "line": issue.line})
        for outcome in det_report.outcomes:
            if outcome.status == "accepted":
                key = outcome.target_id
                if key in image_skips and image_skips[key] == "source_figure_component":
                    key = f"figure-{outcome.page}-{key}"
                targets.setdefault(key, {"kind": "deterministic", "page": outcome.page, "path": "deterministic_rule"})
                targets[key]["rule_id"] = outcome.rule_id
        target_outcomes = []
        pending_region_ids = {reg.target_id for reg in damaged_regions}
        for tid, row in targets.items():
            issue = failed.get(tid)
            reason = issue.reason if issue else None
            if row["kind"] in {"table", "formula", "missing_page", "key_value"} and tid not in local_tables and tid not in published_regions and not reason:
                if tid not in pending_region_ids:
                    row["skip_reason"] = "superseded_by_source_repair"
                else:
                    reason = "repair_unavailable"
            if row.get("line") in conflicts:
                reason = "edit_conflict"
            skip = row.get("skip_reason")
            if row["kind"] == "image" and tid not in figure_descriptions and not reason and not skip:
                reason = "source_render_unavailable"
            target_outcomes.append({
                **row, "target_id": tid, "queued": tid in queued, "sent": tid in sent,
                "accepted": reason is None and not skip, "unresolved": reason is not None,
                "outcome": "skipped" if skip else "accepted" if reason is None else "rejected" if tid in sent else "skipped",
                "reason": reason or skip,
            })
        return PDFRepairResult(
            final_markdown,
            tuple(sorted(issues, key=lambda issue: (issue.line or 0, issue.page or 0))),
            source_version=active_version,
            published_version=published_version,
            blocks=versioned_blocks,
            headings=versioned_headings,
            figure_descriptions=figure_descriptions,
            telemetry=telemetry,
            page_report=page_report,
            source_sha256=source_sha256,
            document_status=document_status,
            target_outcomes=tuple(target_outcomes),
            image_counts={
                "eligible": len(image_eligible), "skipped": len(image_skips),
                "attempted": len(image_eligible & sent),
                "successful": len(image_eligible & figure_descriptions.keys()),
                "unresolved": len(image_eligible - figure_descriptions.keys()),
            },
            image_requests_avoided=(
                sum(reason != "grouped_source_fragment" for reason in image_skips.values())
                + sum(max(0, len({row.target_id for row in targets}) - 1) for targets in images.values())
            ),
        )

    _repair_headings = staticmethod(_repair_headings)
    _repair_region = staticmethod(_repair_region)
    _repair_fragment_batch = staticmethod(_repair_fragment_batch)
    _describe_image_bytes = staticmethod(FigureDescription._describe_image_bytes)

    def _describe_image_url(self, *args, **kwargs):
        return FigureDescription(self._load_image)._describe_image_url(*args, **kwargs)


def main(argv: list[str] | None = None, *, bedrock_factory: Callable[[], BedrockClient] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Extract an S3 PDF and write repaired Markdown and canonical blocks.")
    parser.add_argument("--s3-key", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-pdf", type=Path, default=None)
    parser.add_argument("--deterministic-only", action="store_true", help="Publish verified repairs without Bedrock calls")
    parser.add_argument("--telemetry-json", type=Path, default=None)
    parser.add_argument("--run-root", type=Path, default=None, help="Write a complete report bundle under the run ID")
    parser.add_argument("--run-sha", default=None, help="Exact source commit when supplied by the runner")
    parser.add_argument("--workspace-id", default="cli")
    parser.add_argument("--max-calls", type=int, default=None)
    parser.add_argument("--max-input-tokens", type=int, default=None)
    parser.add_argument("--max-output-tokens", type=int, default=None)
    parser.add_argument("--max-cost-usd", default=None)
    parser.add_argument("--max-image-requests", type=int, default=None)
    args = parser.parse_args(argv)
    filename = Path(args.s3_key).name
    blocks_path = args.output.with_name(
        "blocks.json" if args.output.name == "repaired.md" else f"{args.output.stem}.blocks.json"
    )
    if args.telemetry_json is not None and args.telemetry_json.resolve() in {args.output.resolve(), blocks_path.resolve()}:
        parser.error("--telemetry-json must have a separate output path")
    budget = None
    if any(x is not None for x in (args.max_calls, args.max_input_tokens, args.max_output_tokens, args.max_cost_usd, args.max_image_requests)):
        budget = Usage(
            calls=args.max_calls if args.max_calls is not None else 1000,
            input_tokens=args.max_input_tokens if args.max_input_tokens is not None else 10_000_000,
            output_tokens=args.max_output_tokens if args.max_output_tokens is not None else 1_000_000,
            cost_usd=Decimal(args.max_cost_usd) if args.max_cost_usd is not None else Decimal("10.00"),
            image_requests=args.max_image_requests if args.max_image_requests is not None else 1000,
        )
    aws = AWSClient()
    t0 = time.perf_counter()
    extraction = PDFExtractor(aws).extract_pdf(settings.S3_BUCKET_NAME, args.s3_key, Path(args.s3_key).stem)
    odl_ms = (time.perf_counter() - t0) * 1000.0
    factory = bedrock_factory or (lambda: BedrockClient(aws.bedrock()))
    result = PDFRepair(factory).repair(
        extraction,
        source_pdf=args.source_pdf,
        workspace_id=args.workspace_id,
        budget=budget,
        ledger=UsageLedger() if budget is not None else None,
        odl_ms=odl_ms,
        deterministic_only=args.deterministic_only,
    )
    reported_pages = extraction.page_metadata.get("reported_page_count")
    result.write_markdown(args.output)
    result.write_blocks(blocks_path, filename=filename, reported_page_count=reported_pages)
    if args.run_root is not None:
        run_dir = result.write_run(args.run_root, extraction.markdown, run_sha=args.run_sha,
                                   filename=filename, reported_page_count=reported_pages)
        print(f"Run report saved to {run_dir / 'report.txt'}")
    if result.telemetry is not None:
        print(result.telemetry.format_summary())
        if args.telemetry_json is not None:
            args.telemetry_json.write_text(result.telemetry.to_json(), encoding="utf-8")
    if result.document_status != "COMPLETE":
        parser.exit(1, f"Wrote {args.output} and {blocks_path} with status {result.document_status}\n")


if __name__ == "__main__":
    main()
