import logging
import re
import time

from schemas.models import Chunk

logger = logging.getLogger(__name__)


def compress_chunks(query: str, chunks: list[Chunk]) -> str:
    """
    Stage 8: Compression
    Extracts relevant snippets from chunks to minimize token count while preserving evidence.
    Pure Python logic.

    Guarantees:
      - Interleaves chunks across documents (round-robin) to prevent single-document starvation in multi-hop queries.
      - Never drops semantic prose chunks simply because exact query keywords are paraphrased.
      - Condenses wide tabular rows by keeping identifying context plus query-matching columns without overflowing context.
      - Bounds total context to ~5500 chars, ensuring all selected chunks fit within LLM context budget.
    """
    start_time = time.perf_counter()

    if not chunks:
        return ""

    _TABULAR_FORMATS = {"csv", "xlsx", "xls"}
    _TABULAR_ELEMENT_TYPES = {"table_row", "cell", "table", "header_row", "row"}

    _COMPRESSION_STOPWORDS = {
        "what", "when", "where", "which", "who", "how", "does", "did",
        "is", "are", "was", "were", "the", "this", "that", "with",
        "from", "into", "for", "and", "but", "not", "you", "all",
        "can", "had", "her", "his", "has", "have", "will", "been",
        "tell", "give", "about", "using", "across", "between",
        "in", "to", "each",
    }
    query_words = set(
        w.lower()
        for w in re.findall(r"[A-Za-z0-9]+", query)
        if w.lower() not in _COMPRESSION_STOPWORDS and len(w) > 1
    )
    struct_m = re.search(r"\b(table\s+\d+|figure\s+\d+)\b", query, re.I)
    target_struct = struct_m.group(1).lower() if struct_m else None

    # 1. Round-robin interleave chunks across documents
    from collections import defaultdict
    doc_chunks = defaultdict(list)
    for c in chunks:
        doc_chunks[str(getattr(c, "document_id", ""))].append(c)

    interleaved_chunks = []
    if len(doc_chunks) > 1:
        queues = [list(c_list) for c_list in doc_chunks.values()]
        while any(queues):
            for q in queues:
                if q:
                    interleaved_chunks.append(q.pop(0))
    else:
        interleaved_chunks = list(chunks)

    # 2. Allocate fair character budget per chunk
    num_chunks = len(interleaved_chunks)
    budget_per_chunk = min(1800, max(800, 5500 // max(1, num_chunks)))
    MAX_TOTAL_CHARS = 5500

    compressed_text = []
    cur_len = 0

    for c in interleaved_chunks:
        c_text = c.text.strip()
        if not c_text:
            continue

        if len(c_text) <= budget_per_chunk:
            snippet = c_text
        else:
            is_tabular = (
                getattr(c, "source_format", "") in _TABULAR_FORMATS
                or getattr(c, "element_type", "") in _TABULAR_ELEMENT_TYPES
            )

            snippet = ""
            if is_tabular:
                # Wide tabular row: split into parts (header: value pairs)
                parts = [p.strip() for p in c_text.replace("\n", ". ").split(". ") if p.strip()]
                if len(parts) <= 3:
                    snippet = c_text[:budget_per_chunk].rsplit(" ", 1)[0]
                else:
                    # Keep first 2 identifying fields (e.g. District, State, Year, Industry)
                    kept_indices = {0, 1}
                    if len(parts) > 2 and ":" in parts[2]:
                        kept_indices.add(2)
                    # Keep fields matching query words or numbers
                    for idx, p in enumerate(parts):
                        p_lower = p.lower()
                        if any(w in p_lower for w in query_words):
                            kept_indices.add(idx)
                    # Reconstruct row preserving order
                    selected_parts = [parts[i] for i in sorted(kept_indices) if i < len(parts)]
                    snippet = ". ".join(selected_parts)
                    if not snippet.endswith("."):
                        snippet += "."
                    if len(snippet) > budget_per_chunk:
                        snippet = snippet[:budget_per_chunk].rsplit(" ", 1)[0] + "."
            else:
                # Prose / PDF chunks: score sentences to center snippet on key evidence window
                # Normalize single newlines inside sentences so formulas and clauses remain intact
                norm_c_text = re.sub(r"(?<![.?!:\n])\n(?!\n)", " ", c_text)
                raw_sents = [s.strip() for s in re.split(r"(?<=[.?!])\s+|\n\s*\n+", norm_c_text) if len(s.strip()) > 10]
                if not raw_sents:
                    raw_sents = [s.strip() for s in re.split(r"(?<=[.?!])\s+|\n+", c_text) if len(s.strip()) > 10]
                if not raw_sents:
                    raw_sents = [c_text]

                # Score sentences against query words (rare/longer words get higher weight)
                scored_sents = []
                for idx, s in enumerate(raw_sents):
                    score = 0
                    s_lower = s.lower()
                    if target_struct and target_struct in s_lower:
                        score += 25
                    for w in query_words:
                        w_stem = w[:-1] if w.endswith("s") and len(w) > 3 else w
                        if w in s_lower or (w_stem and w_stem in s_lower):
                            score += 3 if (len(w) > 3 or any(ch.isdigit() for ch in w)) else 1
                    if re.search(r"\b\d+\.?\s+[A-Za-z]+.*\d+\b", s):
                        score += 2
                    scored_sents.append((idx, score))

                scored_sents.sort(key=lambda x: x[1], reverse=True)
                best_idx = scored_sents[0][0] if scored_sents and scored_sents[0][1] > 0 else 0

                # Preserve high-scoring sentences within budget_per_chunk
                selected_indices = {best_idx}
                curr_len_sent = len(raw_sents[best_idx])
                for s_item in scored_sents[1:]:
                    if s_item[1] <= 0:
                        break
                    cand_idx = s_item[0]
                    if cand_idx not in selected_indices and curr_len_sent + len(raw_sents[cand_idx]) + 1 <= budget_per_chunk:
                        selected_indices.add(cand_idx)
                        curr_len_sent += len(raw_sents[cand_idx]) + 1

                # If best_idx matches a structural target (table/figure), include immediately following rows
                if target_struct and target_struct in raw_sents[best_idx].lower():
                    for f_idx in range(best_idx + 1, min(len(raw_sents), best_idx + 5)):
                        f_line = raw_sents[f_idx]
                        if f_idx not in selected_indices and curr_len_sent + len(f_line) + 1 <= budget_per_chunk:
                            selected_indices.add(f_idx)
                            curr_len_sent += len(f_line) + 1

                # Expand window around best_idx until budget_per_chunk is filled
                left = best_idx
                right = best_idx

                # Check if the very first lines contain header / column / date metadata
                if left > 1 and len(raw_sents) > 3:
                    for h_idx in range(min(4, left)):
                        h_line = raw_sents[h_idx]
                        h_lower = h_line.lower()
                        if any(kw in h_lower for kw in ["months ended", "quarter", "statement", "unaudited", "table", "year", "date"]):
                            if h_idx not in selected_indices and curr_len_sent + len(h_line) + 1 <= budget_per_chunk:
                                selected_indices.add(h_idx)
                                curr_len_sent += len(h_line) + 1
                                if "table" in h_lower:
                                    for row_idx in range(h_idx + 1, min(len(raw_sents), h_idx + 4)):
                                        if row_idx not in selected_indices and curr_len_sent + len(raw_sents[row_idx]) + 1 <= budget_per_chunk:
                                            selected_indices.add(row_idx)
                                            curr_len_sent += len(raw_sents[row_idx]) + 1

                while True:
                    expanded = False
                    if left > 0:
                        cand = raw_sents[left - 1]
                        if (left - 1) not in selected_indices and curr_len_sent + len(cand) + 1 <= budget_per_chunk:
                            selected_indices.add(left - 1)
                            curr_len_sent += len(cand) + 1
                            left -= 1
                            expanded = True
                        elif (left - 1) in selected_indices:
                            left -= 1
                    if right < len(raw_sents) - 1:
                        cand = raw_sents[right + 1]
                        if (right + 1) not in selected_indices and curr_len_sent + len(cand) + 1 <= budget_per_chunk:
                            selected_indices.add(right + 1)
                            curr_len_sent += len(cand) + 1
                            right += 1
                            expanded = True
                        elif (right + 1) in selected_indices:
                            right += 1
                    if not expanded:
                        break

                curr_sents = [raw_sents[i] for i in sorted(selected_indices)]

                prefix = "..." if left > 0 and raw_sents[0] not in curr_sents else ""
                suffix = "..." if right < len(raw_sents) - 1 else ""
                snippet = f"{prefix} {' '.join(curr_sents)} {suffix}".strip()
                if len(snippet) > budget_per_chunk:
                    snippet = snippet[:budget_per_chunk].rsplit(" ", 1)[0] + "..."

        if not snippet:
            continue

        part_str = f"[{c.id}] {snippet}"
        if cur_len + len(part_str) > MAX_TOTAL_CHARS and compressed_text:
            remaining = MAX_TOTAL_CHARS - cur_len - len(f"[{c.id}] ")
            if remaining > 200:
                best_sent_text = raw_sents[best_idx] if ('raw_sents' in locals() and 'best_idx' in locals() and best_idx < len(raw_sents)) else ""
                best_pos = snippet.find(best_sent_text) if best_sent_text else -1
                if best_pos != -1 and best_pos + len(best_sent_text) > remaining:
                    start = max(0, best_pos + len(best_sent_text) // 2 - remaining // 2)
                    if start + remaining > len(snippet):
                        start = max(0, len(snippet) - remaining)
                    trimmed = "..." + snippet[start:start + remaining].strip() + "..."
                else:
                    trimmed = snippet[:remaining].rsplit(" ", 1)[0] + "..."
                compressed_text.append(f"[{c.id}] {trimmed}")
            break

        compressed_text.append(part_str)
        cur_len += len(part_str) + 2

    final_text = "\n\n".join(compressed_text)

    # Fallback if somehow empty
    if not final_text and chunks:
        fallback_parts = []
        cur_len = 0
        for c in interleaved_chunks:
            part = f"[{c.id}] {c.text.strip()[:budget_per_chunk]}"
            if cur_len + len(part) > MAX_TOTAL_CHARS:
                break
            fallback_parts.append(part)
            cur_len += len(part) + 2
        final_text = "\n\n".join(fallback_parts)

    latency_ms = (time.perf_counter() - start_time) * 1000.0
    logger.info(
        "compressor.latency_ms=%.2f compressor.confidence_score=1.00 chunks_in=%d chunks_out=%d len=%d",
        latency_ms,
        len(chunks),
        len(compressed_text),
        len(final_text),
    )

    return final_text



class Compressor:
    """Wrapper class providing object-oriented interface for token compression."""

    def compress(
        self,
        chunks: list[Chunk],
        query: str = "",
        max_tokens: int = 1200,
    ) -> str:
        q_words = set(query.lower().split()) if query else set()
        sorted_chunks = sorted(
            chunks,
            key=lambda c: sum(1 for w in q_words if w in c.text.lower()),
            reverse=True,
        )
        text = compress_chunks(query, sorted_chunks)
        char_limit = max_tokens * 4
        if len(text) > char_limit:
            text = text[:char_limit].rsplit("\n", 1)[0]
        return text

