"""Phase 2 document chunking: converts Phase 1 repaired.md and blocks.json into a fixed hierarchical JSON schema."""

import argparse
from collections import defaultdict
import json
import logging
from pathlib import Path
import re
from typing import Any

logger = logging.getLogger(__name__)

_BACKEND_DIR = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT_DIR = _BACKEND_DIR / "output"

_ATX_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def _normalize_text(text: str) -> str:
    return " ".join(text.split())


def _parse_markdown_headings(markdown: str) -> list[dict[str, Any]]:
    """Extract ATX headings (H1-H6) with line numbers from repaired.md."""
    headings: list[dict[str, Any]] = []
    in_fence = False
    for line_no, raw_line in enumerate(markdown.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = _ATX_HEADING_RE.match(raw_line)
        if match:
            headings.append({
                "level": len(match.group(1)),
                "text": match.group(2).strip(),
                "line": line_no,
            })
    return headings


def _build_heading_level_lookup(
    md_headings: list[dict[str, Any]],
    json_headings: list[dict[str, Any]],
) -> dict[str, list[int]]:
    """Map normalized heading text to an ordered queue of heading levels."""
    levels_by_text: dict[str, list[int]] = defaultdict(list)
    source = json_headings if json_headings else md_headings
    for item in source:
        text = item.get("text")
        level = item.get("level")
        if isinstance(text, str) and isinstance(level, int) and 1 <= level <= 6:
            levels_by_text[_normalize_text(text)].append(level)
    if json_headings and md_headings:
        for item in md_headings:
            key = _normalize_text(item["text"])
            if key not in levels_by_text:
                levels_by_text[key].append(item["level"])
    return levels_by_text


class ContextAwareChunker:
    """Convert repaired Markdown and blocks.json into a fixed-schema hierarchical JSON."""

    def chunk(
        self,
        text: str,
        blocks_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Build a fixed-schema JSON document with page-by-page and header-children structure."""
        md_headings = _parse_markdown_headings(text)
        data = blocks_data or {}
        raw_blocks = data.get("blocks") or []
        json_headings = data.get("headings") or []

        if not raw_blocks:
            return self._chunk_from_markdown_only(text, md_headings, data)

        levels_by_text = _build_heading_level_lookup(md_headings, json_headings)
        normalized_blocks: list[dict[str, Any]] = []
        seq = 0

        for raw in raw_blocks:
            if not isinstance(raw, dict):
                continue
            btype = str(raw.get("type") or "paragraph")
            content = raw.get("content")
            if not isinstance(content, str) or not content.strip():
                continue

            seq += 1
            clean_content = content.strip()
            block_entry: dict[str, Any] = {
                "sequence": seq,
                "id": str(raw.get("id", f"block-{seq}")),
                "type": btype,
                "page": raw.get("page"),
                "bbox": raw.get("bbox"),
                "content": clean_content,
            }

            if btype == "heading":
                key = _normalize_text(clean_content)
                queue = levels_by_text.get(key)
                level = queue.pop(0) if queue else 2
                block_entry["level"] = level
                block_entry["heading"] = f"{'#' * level} {clean_content}"

            normalized_blocks.append(block_entry)

        return self._assemble_document(normalized_blocks, data)

    def _chunk_from_markdown_only(
        self,
        text: str,
        md_headings: list[dict[str, Any]],
        data: dict[str, Any],
    ) -> dict[str, Any]:
        heading_lines = {h["line"]: h for h in md_headings}
        normalized_blocks: list[dict[str, Any]] = []
        paragraph_buf: list[str] = []
        seq = 0

        def flush_paragraph() -> None:
            nonlocal seq
            if not paragraph_buf:
                return
            seq += 1
            normalized_blocks.append({
                "sequence": seq,
                "id": f"block-{seq}",
                "type": "paragraph",
                "page": 1,
                "bbox": None,
                "content": "\n".join(paragraph_buf).strip(),
            })
            paragraph_buf.clear()

        for line_no, raw_line in enumerate(text.splitlines(), start=1):
            if line_no in heading_lines:
                flush_paragraph()
                h = heading_lines[line_no]
                seq += 1
                normalized_blocks.append({
                    "sequence": seq,
                    "id": f"heading-{line_no}",
                    "type": "heading",
                    "level": h["level"],
                    "heading": f"{'#' * h['level']} {h['text']}",
                    "page": 1,
                    "bbox": None,
                    "content": h["text"],
                })
            elif not raw_line.strip():
                flush_paragraph()
            else:
                paragraph_buf.append(raw_line)
        flush_paragraph()

        return self._assemble_document(normalized_blocks, data)

    def _assemble_document(
        self,
        blocks: list[dict[str, Any]],
        meta: dict[str, Any],
    ) -> dict[str, Any]:
        root_blocks: list[dict[str, Any]] = []
        sections: list[dict[str, Any]] = []
        stack: list[dict[str, Any]] = []
        pages_map: dict[int, list[dict[str, Any]]] = defaultdict(list)

        for block in blocks:
            btype = block["type"]
            page = block.get("page")

            if btype == "heading":
                level = int(block.get("level", 2))
                while stack and stack[-1]["level"] >= level:
                    stack.pop()

                section_node: dict[str, Any] = {
                    "id": block["id"],
                    "type": "section",
                    "level": level,
                    "heading": block["heading"],
                    "title": block["content"],
                    "page": page,
                    "page_range": [page, page] if page is not None else None,
                    "sequence": block["sequence"],
                    "blocks": [],
                    "children": [],
                }
                if stack:
                    stack[-1]["children"].append(section_node)
                else:
                    sections.append(section_node)
                stack.append(section_node)
            else:
                if stack:
                    stack[-1]["blocks"].append(block)
                    self._extend_page_range(stack, page)
                else:
                    root_blocks.append(block)

            if isinstance(page, int):
                page_block = {
                    **block,
                    "section_path": [s["title"] for s in stack],
                }
                pages_map[page].append(page_block)

        pages = [
            {
                "page": page_num,
                "block_count": len(page_blocks),
                "blocks": page_blocks,
            }
            for page_num, page_blocks in sorted(pages_map.items())
        ]

        return {
            "schema_version": "1.0",
            "document_id": meta.get("document_id"),
            "filename": meta.get("filename"),
            "source_version": meta.get("source_version"),
            "published_version": meta.get("published_version"),
            "document_status": meta.get("document_status"),
            "total_pages": len(pages),
            "total_blocks": len(blocks),
            "root_blocks": root_blocks,
            "sections": sections,
            "pages": pages,
        }

    @staticmethod
    def _extend_page_range(stack: list[dict[str, Any]], page: int | None) -> None:
        if page is None:
            return
        for node in stack:
            pr = node.get("page_range")
            if pr is None:
                node["page_range"] = [page, page]
            else:
                pr[0] = min(pr[0], page)
                pr[1] = max(pr[1], page)


def chunk_document_dir(doc_dir: Path, output_filename: str = "chunked.json") -> Path:
    """Read repaired.md and blocks.json from doc_dir and write fixed-schema chunked.json."""
    md_path = doc_dir / "repaired.md"
    blocks_path = doc_dir / "blocks.json"
    if not md_path.is_file():
        raise FileNotFoundError(f"Missing repaired.md in {doc_dir}")
    if not blocks_path.is_file():
        raise FileNotFoundError(f"Missing blocks.json in {doc_dir}")

    markdown = md_path.read_text(encoding="utf-8")
    blocks_data = json.loads(blocks_path.read_text(encoding="utf-8"))
    chunked = ContextAwareChunker().chunk(markdown, blocks_data=blocks_data)

    out_path = doc_dir / output_filename
    out_path.write_text(json.dumps(chunked, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out_path


def chunk_output_directory(
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    docs: list[str] | None = None,
) -> list[Path]:
    """Process all (or selected) Phase 1 document folders in output_dir."""
    if not output_dir.exists():
        raise FileNotFoundError(f"Output directory not found: {output_dir}")

    target_dirs: list[Path] = []
    if docs:
        for name in docs:
            candidate = output_dir / name
            if not candidate.is_dir():
                raise FileNotFoundError(f"Document output folder not found: {candidate}")
            target_dirs.append(candidate)
    else:
        target_dirs = [
            p for p in sorted(output_dir.iterdir())
            if p.is_dir() and (p / "repaired.md").is_file() and (p / "blocks.json").is_file()
        ]

    written: list[Path] = []
    for doc_dir in target_dirs:
        out_path = chunk_document_dir(doc_dir)
        logger.info("phase2.chunked doc=%s output=%s", doc_dir.name, out_path)
        written.append(out_path)
    return written


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    parser = argparse.ArgumentParser(
        description="Chunk Phase 1 repaired.md and blocks.json files into fixed hierarchical JSON.",
    )
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--docs", nargs="*", default=None, help="Specific document folder names in output_dir")
    args = parser.parse_args(argv)

    written = chunk_output_directory(output_dir=args.output_dir, docs=args.docs)
    print(json.dumps([str(p) for p in written], indent=2))


if __name__ == "__main__":
    main()
