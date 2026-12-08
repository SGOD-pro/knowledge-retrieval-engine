"""Independently reassemble and check the semantic qualification inputs."""

import json
import re
from collections import Counter, defaultdict
from hashlib import sha256

from phase2.embedding.preparation.serializers.evidence import (
    reference_labels,
    references,
)

SENTENCE_END = re.compile(r"""[.!?…][\s"'’”\])}]*$""")


def digest(text):
    return sha256(text.encode()).hexdigest()


def audit(doc, manifest):
    blocks, chunks = doc["blocks"], {str(c["id"]): c for c in doc["chunks"]}
    records = manifest["inputs"]
    eligible = [row for row in records if row["status"] == "eligible"]
    rows_by_anchor = defaultdict(list)
    flags = defaultdict(list)
    failures = []
    seen = defaultdict(int)
    copies = defaultdict(list)
    related = Counter()
    per_type = defaultdict(Counter)
    overlap_by_chunk = defaultdict(int)
    section_changes = 0
    missing_bindings = Counter()
    for item in records:
        ident, source, text, kind = item["id"], item["source"], item["text"], item["type"]
        key = str(source["anchor_id"])
        rows_by_anchor[key].append(item)
        per_type[kind][item["status"]] += 1
        count = item["token_budget"]["utf8_bytes"]
        per_type[kind]["utf8_bytes"] += count
        per_type[kind]["max_input_bytes"] = max(per_type[kind]["max_input_bytes"], count)
        for link in item["relationships"]:
            if link["target_id"] not in blocks and link["target_id"] not in chunks:
                failures.append(f"{ident}: dangling relationship")
        if item["status"] != "eligible":
            if text is not None or not item["reason"]:
                failures.append(f"{ident}: invalid exclusion")
            continue
        if count != len(text.encode()) or count > item["token_budget"]["limit"] or digest(text) != item["content_sha256"]:
            failures.append(f"{ident}: byte count, budget, or hash mismatch")
        if any(str(ref) not in blocks for ref in source["block_ids"]):
            failures.append(f"{ident}: dangling source block")
        if key in blocks and blocks[key]["status"] != "evidence":
            failures.append(f"{ident}: canonical anchor is not evidence")
        related.update(link["kind"] for link in item["relationships"])
        if kind == "narrative":
            c = chunks[key]
            spans = source["spans"]
            if not spans:
                failures.append(f"{ident}: missing narrative spans")
                continue
            body = "\n\n".join(blocks[str(s["block_id"])]["content"][s["start"]:s["end"]] for s in spans)
            expected = [source["title"], *source["heading_path"]]
            prefix = "\n".join(dict.fromkeys(v.strip() for v in expected if v and v.strip())) + "\n\n"
            if text != prefix + body:
                failures.append(f"{ident}: narrative differs from reassembled canonical spans")
            if c["heading_path"] != source["heading_path"]:
                failures.append(f"{ident}: section context differs from canonical chunk")
            first, last = spans[0], spans[-1]
            preceding = blocks[str(first["block_id"])]["content"][:first["start"]].rstrip()
            last_block = blocks[str(last["block_id"])]
            if preceding and not SENTENCE_END.search(preceding):
                flags[ident].append("starts_inside_sentence_boundary_candidate")
            if not SENTENCE_END.search(body) and last["end"] < len(last_block["content"]):
                flags[ident].append("ends_at_interior_non_sentence_boundary")
            elif not SENTENCE_END.search(body) and last_block["type"] in {"paragraph", "text", "text block"}:
                flags[ident].append("source_paragraph_ends_without_sentence_punctuation")
            if len(body.strip().encode()) < 120:
                flags[ident].append("tiny_body_under_120_bytes")
            unique = 0
            for span in spans:
                ref = str(span["block_id"])
                b = blocks[ref]
                if b["status"] != "evidence":
                    failures.append(f"{ident}: non-evidence in narrative span")
                start, end = span["start"], span["end"]
                dup_end = min(end, max(start, seen[ref]))
                overlap_by_chunk[key] += len(b["content"][start:dup_end].encode())
                unique += len(b["content"][dup_end:end].encode())
                seen[ref] = max(seen[ref], end)
            if unique < 100:
                flags[ident].append("less_than_100_new_narrative_bytes")
            body_norm = " ".join(body.split())
            if len(body_norm) >= 30:
                copies[digest(body_norm)].append(ident)
            for link in item["relationships"]:
                if link["strength"] == "proximity" and link["target_id"] in chunks:
                    if chunks[link["target_id"]]["heading_ids"] != c["heading_ids"]:
                        section_changes += 1
                        failures.append(f"{ident}: cross-section narrative neighbor")
        elif kind == "formula":
            raw = blocks[key].get("content") or ""
            if raw not in text:
                failures.append(f"{ident}: expression differs from canonical")
            if not any(link["kind"] in {"referred_to_by", "caption_id"} for link in item["relationships"]):
                flags[ident].append("formula_has_no_explicit_surrounding_prose")
        elif kind == "figure":
            b = blocks[key]
            if not b.get("caption_id") and not b.get("caption"):
                flags[ident].append("figure_has_no_canonical_caption")
            if not source["asset_refs"]:
                flags[ident].append("figure_has_no_asset_locator")
            if b.get("description") and b["description"] not in text:
                failures.append(f"{ident}: canonical description missing")
            for link in item["relationships"]:
                if link["kind"] == "caption_id":
                    cap = blocks[link["target_id"]]
                    if cap["status"] != "evidence" or cap["type"] != "caption":
                        flags[ident].append("figure_caption_target_not_verified_caption")
                    elif (caption := (b.get("caption") if b.get("caption_provenance") == "source_caption_geometry"
                                     else cap["content"])) and caption.strip() not in text:
                        flags[ident].append("linked_figure_caption_missing_from_text")
                    if b.get("page") is not None and cap.get("page") is not None and b["page"] != cap["page"]:
                        flags[ident].append("caption_on_different_page")
            if b.get("description") and b.get("description_provenance") != "source_transcription":
                missing_bindings["unverified_description"] += 1
                failures.append(f"{ident}: figure description lacks source verification")
        if kind in {"figure", "table", "formula"}:
            for name in ("caption_id",):
                if blocks[key].get(name) is not None and not any(link["kind"] == name for link in item["relationships"]):
                    flags[ident].append("missing_link_to_canonical_caption")
        for link in item["relationships"]:
            if link["kind"] != "explicit_reference":
                continue
            b = blocks[link["target_id"]]
            cap = blocks.get(str(b.get("caption_id")), {})
            labels = set(reference_labels(b, cap.get("content") or b.get("caption")))
            if not labels.intersection(references(text)):
                flags[ident].append("explicit_target_label_absent_from_input")
    for ident_list in copies.values():
        if len(ident_list) > 1:
            for ident in ident_list:
                flags[ident].append("duplicate_normalized_narrative_body")
    for item in eligible:
        for link in item["relationships"]:
            key = link["target_id"]
            if link["kind"] == "explicit_reference" and not any(
                row["status"] == "eligible" for row in rows_by_anchor.get(key, [])
            ):
                flags[item["id"]].append("explicit_target_excluded_from_embedding")
    for key, nbytes in overlap_by_chunk.items():
        if nbytes > chunks[key]["overlap_token_upper_bound"]:
            failures.append(f"{key}: overlap exceeds canonical chunk allowance")
    if sum(overlap_by_chunk.values()) != manifest["coverage"]["duplicated_bytes"]:
        failures.append("Narrative overlap total differs from independent reassembly")
    if len({r["id"] for r in records}) != len(records):
        failures.append("Repeated input IDs")
    table_checks = []
    for key, items in rows_by_anchor.items():
        usable = [r for r in items if r["status"] == "eligible"]
        if not usable or usable[0]["type"] != "table":
            continue
        b = blocks[key]
        expected = b.get("rows") or []
        numbers = []
        merged = 0
        for row in usable:
            for match in re.finditer(r"^Row (\d+): (.+)$", row["text"], re.M):
                n = int(match[1])
                cells = json.loads(match[2])
                numbers.append(n)
                raw = expected[n-1]
                raw = raw["cells"] if isinstance(raw, dict) else raw
                if len(raw) != len(cells):
                    failures.append(f"{key}: serialized cell count differs at row {n}")
                for original, cell in zip(raw, cells):
                    if not isinstance(original, dict):
                        if original != cell:
                            failures.append(f"{key}: original scalar differs at row {n}")
                        continue
                    raw_text = original.get("text", original.get("content"))
                    if raw_text is not None and raw_text != cell.get("text"):
                        failures.append(f"{key}: cell text differs at row {n}")
                    for field in ("rowspan", "colspan"):
                        if original.get(field, 1) != cell.get(field, 1):
                            failures.append(f"{key}: {field} differs at row {n}")
                        if str(original.get(field, 1)) != "1":
                            merged += 1
        if numbers != list(range(1, len(expected)+1)):
            failures.append(f"{key}: canonical table rows omitted or reordered")
        header_count = len(b.get("header_rows") or b.get("headers") or [])
        if header_count and not all("Headers: " in row["text"] for row in usable):
            failures.append(f"{key}: missing header context")
        table_checks.append({"block_id": key, "rows": len(numbers), "canonical_rows": len(expected),
                             "header_entries": header_count, "merged_cell_attributes_checked": merged})
    counts = Counter(flag for values in flags.values() for flag in values)
    return {"automated_failures": failures, "automated_flags": dict(flags), "flag_counts": counts,
            "table_checks": table_checks, "relationship_counts": related, "neighbor_section_transitions": section_changes,
            "by_type": dict(per_type), "binding_notes": missing_bindings,
            "eligible_inputs": len(eligible), "excluded_inputs": len(records)-len(eligible),
            "max_input_bytes": max((r["token_budget"]["utf8_bytes"] for r in eligible), default=0),
            "exclusion_reasons": Counter(r["reason"] for r in records if r["status"]=="excluded")}
