"""Measure the builder against committed canonical PDFs and local data fixtures."""

import argparse
import gzip
import subprocess
import time
import tracemalloc
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from phase1.extraction.service import _extract_csv, _extract_xls, _extract_xlsx
from phase1.publication import publication_version
from phase2.chunking.service import ContextAwareChunker
from phase2.embedding.preparation.builder import (
    build_embedding_inputs,
    encode_manifest,
    load_embedding_inputs,
)

ROOT = Path(__file__).resolve().parents[2]
BASELINE = "480153c1f9ed0a1c0cce56edabfa080708d79d06"
FROZEN = ROOT / "docs/reviews/structural-repair-2412/chunked.json.gz"


def committed(path):
    result = subprocess.run(["git", "show", f"{BASELINE}:{path}"], cwd=ROOT, capture_output=True)
    return result.stdout if result.returncode == 0 else None


def dataset(path):
    raw = path.read_bytes()
    extract = {".csv": _extract_csv, ".xls": _extract_xls, ".xlsx": _extract_xlsx, ".xlsm": _extract_xlsx}[
        path.suffix.lower()
    ]
    markdown, native, blocks = extract(raw)
    version = sha256(raw).hexdigest()
    return ContextAwareChunker().chunk(markdown, {
        "publication_schema": 2, "document_id": path.stem, "source_version": version,
        "published_version": publication_version(path.stem, version, markdown, blocks, {}),
        "filename": path.name, "blocks": blocks, "native_structure": native,
    })


def measure(build, path):
    tracemalloc.start()
    started = time.perf_counter()
    try:
        manifest = build()
        elapsed = (time.perf_counter() - started) * 1000
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    encoded = encode_manifest(manifest)
    if encoded != encode_manifest(build()):
        raise ValueError("Manifest is not byte reproducible")
    groups = defaultdict(Counter)
    for record in manifest["inputs"]:
        group = groups[record["type"]]
        group[record["status"]] += 1
        count = record["token_budget"]["utf8_bytes"]
        group["utf8_bytes"] += count
        group["max_input_bytes"] = max(group["max_input_bytes"], count)
        if record["status"] == "eligible":
            assert 0 < count <= manifest["token_budget"]["max_input_tokens"]
            assert record["content_sha256"] == sha256(record["text"].encode()).hexdigest()
        else:
            assert record["text"] is None and record["reason"]
    ids = [record["id"] for record in manifest["inputs"]]
    assert len(set(ids)) == len(ids)
    return {
        "file": path.name, "canonical_status": manifest["document_status"],
        "integrity": manifest["canonical_artifact"]["integrity"], "build_ms_traced": round(elapsed, 1),
        "peak_traced_bytes": peak, "manifest_sha256": sha256(encoded).hexdigest(),
        "coverage": manifest["coverage"], "by_type": groups,
        "exclusions": Counter(r["reason"] for r in manifest["inputs"] if r["status"] == "excluded"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--artifact-root", type=Path, action="append", default=[])
    args = parser.parse_args()
    results = []
    with TemporaryDirectory(prefix="kre-embedding-qualification-") as scratch:
        folder = Path(scratch)
        for path in sorted((ROOT / "data").rglob("*")):
            if path.suffix not in {".pdf", ".csv", ".xlsx"}:
                continue
            try:
                if path.suffix != ".pdf":
                    artifact = dataset(path)
                    build = lambda: build_embedding_inputs(artifact)
                else:
                    supplied = next((root / path.stem / "chunked.json" for root in args.artifact_root
                                     if (root / path.stem / "chunked.json").is_file()), None)
                    if supplied is not None:
                        build = lambda: load_embedding_inputs(supplied)
                    elif path.stem == "2412.20875v1" and FROZEN.is_file():
                        target = folder / "chunked.json"
                        target.write_bytes(gzip.decompress(FROZEN.read_bytes()))
                        build = lambda: load_embedding_inputs(target)
                    else:
                        artifacts = {name: committed(f"backend/output/{path.stem}/{name}")
                                     for name in ("chunked.json", "blocks.json", "repaired.md")}
                        if artifacts["chunked.json"] is None:
                            results.append({"file": path.name, "status": "missing_canonical_fixture"})
                            continue
                        for name, data in artifacts.items():
                            (folder / name).write_bytes(data)
                        build = lambda: load_embedding_inputs(folder / "chunked.json")
                results.append(measure(build, path))
            except (ValueError, KeyError, OSError, TypeError) as error:
                results.append({"file": path.name, "status": "blocked", "reason": str(error)})
    args.output.write_bytes(encode_manifest({"baseline": BASELINE, "model_calls": 0, "documents": results}))


if __name__ == "__main__":
    main()
