"""Bind completed figure descriptions to the source line or canonical figure."""


from concurrent.futures import Future
from hashlib import sha256

from phase1.repair.contracts import (
    RepairIssue,
    _ImageAsset,
)
from phase1.repair.dispatch import _LedgerAdapter
from phase1.repair.plan import FigureTargets, RepairChanges
from phase1.repair.reconcile import ResolvedTargets
from phase1.repair.source import RepairSource
from phase1.repair.vision.description import DESCRIPTION_LABEL


def apply_descriptions(
    source: RepairSource, figures_to_repair: FigureTargets, changes: RepairChanges, resolved: ResolvedTargets,
    adapter: _LedgerAdapter, image_jobs: dict[_ImageAsset, Future[str | None]],
    source_fig_jobs: dict[str, Future[str | None]], active_version: str, rendered_crops: dict[str, bytes],
) -> None:
    for asset, future in image_jobs.items():
        description = future.result()
        for issue in figures_to_repair.images[asset]:
            if description is None:
                changes.issues.append(RepairIssue("image", issue.line, issue.page, target_id=issue.target_id, reason=adapter.target_reasons.get(issue.target_id or "", "vision_failed")))
            elif issue.line is not None:
                if issue.target_id:
                    changes.figure_descriptions[issue.target_id] = {
                        "figure_id": issue.target_id,
                        "page": issue.page,
                        "description": description,
                        "source_version": active_version,
                        "generation_origin": "source_asset",
                        "source_asset": asset.uri,
                    }
                if issue.line in figures_to_repair.table_image_lines:
                    continue
                row = issue.line - 1
                source_line = source.lines[row].rstrip("\r\n")
                changes.edits[row] = f"{source_line}\n\n{DESCRIPTION_LABEL} {description}"
                if issue.line < len(source.lines) and source.lines[issue.line].strip():
                    changes.edits[row] += "\n"

    for fig_id, future in source_fig_jobs.items():
        description = future.result()
        figure = figures_to_repair.source_figures[fig_id]
        for issue in figure.issues:
            if description is None:
                changes.issues.append(RepairIssue("image", issue.line, figure.page, target_id=fig_id, reason=adapter.target_reasons.get(issue.target_id or "", "vision_failed")))
            else:
                changes.figure_descriptions[fig_id] = {
                    "figure_id": fig_id,
                    "page": figure.page,
                    "description": description,
                    "source_version": active_version,
                }
                record = changes.figure_descriptions[fig_id]
                if fig_id in rendered_crops:
                    record.update(generation_origin="source_crop", crop_sha256=sha256(rendered_crops[fig_id]).hexdigest())
                elif fig_id in figures_to_repair.source_figure_assets:
                    record.update(generation_origin="source_asset",
                                  source_asset=figures_to_repair.source_figure_assets[fig_id].uri)
                if issue.line is None:
                    group = resolved.geometric_figures[fig_id]
                    changes.figure_descriptions[fig_id].update(caption=group["caption"], caption_id=group["caption_id"])
                    for index, (start, end, replacement) in enumerate(changes.range_edits):
                        if start == group["_repair_origin"]:
                            changes.range_edits[index] = (
                                start, end, f"{replacement}\n{DESCRIPTION_LABEL} {description}\n",
                            )
                            break
                    continue
                if issue.line in figures_to_repair.table_image_lines:
                    continue
                row = issue.line - 1
                source_line = source.lines[row].rstrip("\r\n")
                if fig_id in figures_to_repair.figure_groups:
                    caption, fragment_id = figures_to_repair.figure_groups[fig_id]
                    changes.figure_descriptions[fig_id].update(caption=caption, fragment_ids=[fragment_id])
                changes.edits[row] = f"{source_line}\n\n{DESCRIPTION_LABEL} {description}"
                if issue.line < len(source.lines) and source.lines[issue.line].strip():
                    changes.edits[row] += "\n"
