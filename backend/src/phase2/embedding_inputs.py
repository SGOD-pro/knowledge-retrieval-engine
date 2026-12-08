"""Build versioned Titan embedding inputs from schema 2.0 without model calls."""

import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from phase2.embedding_serializers import compact, reference_labels, references, typed_content
from phase2.embedding_validation import NARRATIVE, validate_document
from token_count import proven_token_upper_bound as byte_count

MODEL_ID = "amazon.titan-embed-text-v2:0"
MAX_MODEL_TOKENS = 8192
MAX_MODEL_CHARACTERS = 50_000
DEFAULT_BUDGET = 4096
_WORD_BOUNDARY = re.compile(r"\s+")
_SENTENCE_BOUNDARY = re.compile(r"\n\n|(?<=[.!?])\s+")


def encode_manifest(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def digest(raw):
    return sha256(raw).hexdigest()


def _narrative_parts(spans, blocks, available):
    texts = [blocks[str(span["block_id"])]["content"][span["start"]:span["end"]] for span in spans]
    text = "\n\n".join(texts)
    positions = []
    start = 0
    for span, value in zip(spans, texts, strict=True):
        positions.append((start, start + len(value), span))
        start += len(value) + 2
    start = 0
    while start < len(text):
        end = start
        size = 0
        for index in range(start, len(text)):
            size += byte_count(text[index])
            if size > available:
                break
            end = index + 1
        if end == start:
            raise ValueError("Narrative context leaves insufficient room for one Unicode character")
        if end < len(text):
            sample = text[start:end]
            for pattern in (_SENTENCE_BOUNDARY, _WORD_BOUNDARY):
                last = max((match.end() for match in pattern.finditer(sample)), default=0)
                if last >= max(1, len(sample) // 2):
                    end = start + last
                    break
        part_spans = [
            {**span, "start": span["start"] + max(start - left, 0),
             "end": span["start"] + min(end, right) - left}
            for left, right, span in positions if left < end and start < right
        ]
        if part_spans:
            yield text[start:end], part_spans
        start = end


def _typed_parts(units, available, separator):
    batch = []
    size = 0
    for unit in units:
        cost = byte_count(unit)
        if batch and size + byte_count(separator) + cost > available:
            yield separator.join(batch), None
            batch, size = [], 0
        if cost > available:
            yield None, "atomic_source_unit_exceeds_budget"
        else:
            size += cost + (byte_count(separator) if batch else 0)
            batch.append(unit)
    if batch:
        yield separator.join(batch), None


def _pages_for_span(block, span):
    source_spans = block.get("source_spans")
    if source_spans:
        return {source["page"] for source in source_spans
                if span["start"] < source["end"] and source["start"] < span["end"]}
    return {block["page"]} if block.get("page") is not None else set()


def build_embedding_inputs(doc, *, max_input_tokens=DEFAULT_BUDGET, artifact_sha256=None, integrity="in_memory"):
    """Return a manifest. UTF-8 bytes budget payloads; Titan token counts are unmeasured."""
    if type(max_input_tokens) is not int or not 16 <= max_input_tokens <= MAX_MODEL_TOKENS:
        raise ValueError(f"Input budget must be between 16 and {MAX_MODEL_TOKENS}")
    memberships, invalid, unsafe = validate_document(doc)
    blocks = doc["blocks"]
    identity = {key: doc[key] for key in ("document_id", "source_version", "published_version", "filename")}
    title = next((b["content"] for b in blocks.values()
                  if b["status"] == "evidence" and b["type"] == "heading" and b.get("level") == 1
                  and str(b["id"]) not in unsafe | invalid), doc["filename"])
    ordered = sorted(blocks.values(), key=lambda block: (block.get("sequence", 0), str(block["id"])))
    issued = []
    labels = defaultdict(set)

    def caption_for(block):
        caption_id = str(block.get("caption_id"))
        if caption_id in invalid | unsafe:
            return None
        linked = blocks.get(caption_id)
        if linked is not None:
            return linked.get("content") if linked["status"] == "evidence" else None
        return block.get("caption")

    for block in ordered:
        key = str(block["id"])
        if block["status"] == "evidence" and key not in invalid | unsafe:
            for ref in reference_labels(block, caption_for(block)):
                labels[ref].add(key)

    def record(kind, anchor, part, heading_ids, refs, pages, links, text=None, reason=None, spans=(), assets=()):
        if text is not None and (byte_count(text) > max_input_tokens or len(text) > MAX_MODEL_CHARACTERS):
            raise ValueError(f"Enriched input exceeds budget: {anchor}")
        content_hash = digest(text.encode()) if text is not None else None
        source = {
            **identity, "title": title, "anchor_id": anchor, "part": part, "heading_ids": heading_ids,
            "heading_path": [blocks[str(ref)]["content"] for ref in heading_ids],
            "page_refs": sorted(pages), "block_ids": list(dict.fromkeys(ref for ref in refs if str(ref) in blocks)),
            "source_lineage_ids": list(dict.fromkeys(refs)), "spans": list(spans),
            "asset_refs": list(assets),
        }
        issued.append({
            "id": "embed-" + digest(compact(["1.0", MODEL_ID, source, kind, content_hash, reason]).encode()),
            "type": kind, "status": "eligible" if reason is None else "excluded", "reason": reason,
            "text": text, "content_sha256": content_hash, "source": source,
            "relationships": [{"kind": k, "target_id": ref, "strength": strength}
                              for k, ref, strength in sorted(set(links))],
            "token_budget": {"utf8_bytes": byte_count(text or ""), "estimated_tokens": None,
                             "provider_tokens": None, "limit": max_input_tokens},
        })

    def context(heading_ids, extras=()):
        names = [title, *(blocks[str(ref)]["content"] for ref in heading_ids), *extras]
        return "\n".join(dict.fromkeys(name.strip() for name in names if name and name.strip())) + "\n\n"

    def explicit_links(text, anchor):
        for ref in set(references(text)):
            candidates = labels.get(ref, ())
            if len(candidates) == 1:
                target = next(iter(candidates))
                if target != str(anchor):
                    yield "explicit_reference", target, "explicit"

    def section_links(heading_ids):
        return [("section", str(ref), "explicit") for ref in heading_ids]

    formula_context = defaultdict(list)
    for row in ordered:
        if row["status"] != "evidence" or row["type"] not in NARRATIVE or str(row["id"]) in invalid | unsafe:
            continue
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])|\n\n", row["content"]):
            for _, target, _ in explicit_links(sentence, row["id"]):
                if blocks[target]["type"] in {"formula", "equation"} and byte_count(sentence.strip()) <= 256:
                    formula_context[target].append((row["id"], sentence.strip()))

    seen = defaultdict(int)
    eligible_seen = defaultdict(int)
    duplicate_bytes = narrative_bytes = eligible_unique_bytes = 0
    for chunk in doc["chunks"]:
        anchor = chunk["id"]
        spans = chunk["spans"]
        heading_ids = chunk["heading_ids"]
        core_links = section_links(heading_ids)
        core_links.extend((field, str(chunk[field]), "proximity") for field in ("previous_chunk_id", "next_chunk_id")
                          if chunk.get(field) is not None)
        prefix = context(heading_ids)
        reason = None
        if doc["status"] == "FAILED":
            reason = "canonical_document_failed"
        elif any(str(ref) in invalid | unsafe for ref in [*heading_ids, *chunk["source_block_ids"]]):
            reason = "unverified_narrative_source"
        elif max_input_tokens - byte_count(prefix) < 4:
            reason = "narrative_context_exceeds_budget"
        parts = [(None, spans)] if reason else _narrative_parts(spans, blocks, max_input_tokens - byte_count(prefix))
        for index, (body, part_spans) in enumerate(parts, 1):
            pages = set()
            for span in part_spans:
                key = str(span["block_id"])
                row = blocks[key]
                left, right = span["start"], span["end"]
                pages.update(_pages_for_span(row, span))
                content = row["content"]
                narrative_bytes += byte_count(content[left:right])
                overlap_end = min(right, max(left, seen[key]))
                duplicate_bytes += byte_count(content[left:overlap_end])
                if body is not None:
                    eligible_unique_bytes += byte_count(content[max(left, eligible_seen[key]):right])
                    eligible_seen[key] = max(eligible_seen[key], right)
                seen[key] = max(seen[key], right)
            parent_links = [
                ("parent_id", str(blocks[str(s["block_id"])]["parent_id"]), "explicit")
                for s in part_spans if str(s["block_id"]) not in invalid
                and blocks[str(s["block_id"])].get("parent_id") is not None
            ]
            record("narrative", anchor, index, heading_ids, [s["block_id"] for s in part_spans], pages,
                   [*core_links, *parent_links, *explicit_links(body or "", anchor)],
                   text=prefix + body if body is not None else None, reason=reason, spans=part_spans)

    typed_ids = set(map(str, doc["typed_evidence_ids"]))
    for block in ordered:
        key = str(block["id"])
        if key not in typed_ids and block["status"] == "evidence" and key not in invalid | unsafe:
            continue
        heading_ids = memberships.get(key, [])
        links = section_links(heading_ids)
        for field in ("caption_id", "parent_id", "continues_block_id"):
            target = str(block.get(field))
            if target in blocks and target != key and key not in invalid:
                links.append((field, target, "explicit"))
        if key not in invalid:
            links.extend(("child", str(ref), "explicit") for ref in block.get("child_ids", ()))
        pages = {block["page"]} if block.get("page") else set()
        refs = [block["id"], *block.get("source_block_ids", ())]
        assets = [source for source in [block.get("source"), *(item.get("source") for item in block.get("source_fragments", ()))]
                  if isinstance(source, str) and source]
        if doc["status"] == "FAILED" or block["status"] != "evidence" or key in invalid | unsafe:
            reason = ("invalid_structural_reference" if key in invalid else "unresolved_canonical_evidence" if key in unsafe
                      else block.get("reason") or f"canonical_{block['status']}")
            record(block["type"], block["id"], 1, heading_ids, refs, pages, links,
                   reason="canonical_document_failed" if doc["status"] == "FAILED" else reason, assets=assets)
            continue
        kind, extras, units, reason = typed_content(block, doc["filename"], caption_for(block))
        if not reason and not any(unit.strip() for unit in units):
            reason = "embedding_text_missing"
        prefix = context(heading_ids, extras)
        if kind == "formula" and formula_context[key]:
            ref, sentence = formula_context[key][0]
            enriched = context(heading_ids, [*extras, sentence])
            if byte_count(enriched) + sum(map(byte_count, units)) <= max_input_tokens:
                prefix = enriched
                refs.append(ref)
                links.append(("referred_to_by", str(ref), "explicit"))
        parts = [(None, reason)] if reason else _typed_parts(units, max_input_tokens - byte_count(prefix),
                                                            "" if kind == "code" else "\n")
        for index, (body, reason) in enumerate(parts, 1):
            record(kind, block["id"], index, heading_ids, refs, pages, links,
                   text=prefix + body if body is not None else None, reason=reason, assets=assets)

    total_unique = sum(byte_count(b["content"]) for b in blocks.values()
                       if b["status"] == "evidence" and b["type"] in NARRATIVE)
    return {
        "schema_version": "1.0", "document": identity, "document_status": doc["status"],
        "canonical_artifact": {"sha256": artifact_sha256 or digest(encode_manifest(doc)), "integrity": integrity},
        "token_budget": {"model_id": MODEL_ID, "max_input_tokens": max_input_tokens,
                         "model_max_tokens": MAX_MODEL_TOKENS, "model_max_characters": MAX_MODEL_CHARACTERS,
                         "method": "utf8_byte_count", "bound_applies_to": "byte_covering_tokenizers",
                         "provider_tokenizer_verified": False},
        "coverage": {"canonical_narrative_bytes": total_unique, "eligible_unique_bytes": eligible_unique_bytes,
                     "missing_narrative_bytes": total_unique - eligible_unique_bytes, "duplicated_bytes": duplicate_bytes,
                     "duplication_ratio": duplicate_bytes / narrative_bytes if narrative_bytes else 0},
        "canonical_issues": doc.get("unresolved", []), "missing_pages": doc.get("missing_pages", []),
        "inputs": issued,
    }


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def load_embedding_inputs(path, *, max_input_tokens=DEFAULT_BUDGET):
    raw = path.read_bytes()
    artifact = json.loads(raw, object_pairs_hook=_unique_object)
    integrity = "chunked_artifact_only"
    if "inputs" in artifact:
        for name, field in (("repaired.md", "markdown_sha256"), ("blocks.json", "blocks_sha256")):
            upstream = (path.parent / name).read_bytes()
            if digest(upstream) != artifact["inputs"].get(field):
                raise ValueError(f"Canonical input digest mismatch: {name}")
            if name == "blocks.json":
                publication = json.loads(upstream, object_pairs_hook=_unique_object)
                for key in ("document_id", "source_version", "published_version", "filename"):
                    if publication.get(key) is not None and publication[key] != artifact.get(key):
                        raise ValueError(f"Canonical upstream {key} mismatch")
        integrity = "upstream_digests_verified"
    return build_embedding_inputs(artifact, max_input_tokens=max_input_tokens,
                                  artifact_sha256=digest(raw), integrity=integrity)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chunked_json", type=Path)
    parser.add_argument("--max-input-tokens", type=int, default=DEFAULT_BUDGET)
    args = parser.parse_args()
    manifest = load_embedding_inputs(args.chunked_json, max_input_tokens=args.max_input_tokens)
    destination = args.chunked_json.with_name("embedding_inputs.json")
    with NamedTemporaryFile(dir=destination.parent, delete=False) as output:
        temporary = Path(output.name)
        try:
            output.write(encode_manifest(manifest))
            output.close()
            temporary.replace(destination)
        finally:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
