"""Regenerate chunk and manifest review artifacts from local sources only."""

import argparse
import json
import subprocess
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from main import _publish_artifacts, replay_document
from phase1.extraction.offline_pdf import extract_positioned_pdf
from phase2.embedding.preparation.builder import (
    build_embedding_inputs,
    encode_manifest,
    load_embedding_inputs,
)
from qualify_embedding_inputs import ROOT, dataset, measure
from replay_structural_holdout import PDF as HOLDOUT_PDF
from replay_structural_holdout import replay as replay_holdout
from semantic_evidence_audit import audit

BASELINE = "75186144497cfde97abbf336c430cf7efc23984c"
SOURCE_EXTENSIONS = {".pdf", ".csv", ".xls", ".xlsx", ".xlsm"}


def committed(revision, path):
    found = subprocess.run(
        ["git", "show", f"{revision}:{path}"], cwd=ROOT, capture_output=True, check=False,
    )
    return found.stdout if found.returncode == 0 else None


def canonical_pdf(pdf, destination, scratch, revision):
    if pdf == HOLDOUT_PDF:
        metrics, publication, _, result = replay_holdout(scratch / pdf.stem)
        if metrics["source_checks_passed"] != metrics["source_checks_total"] or metrics["contamination"]:
            raise ValueError("Frozen source checks failed")
        _publish_artifacts(destination, result.markdown, publication)
        (destination / "source_verification.json").write_bytes(encode_manifest(metrics))
        return "frozen native extraction and source-transcribed visual fixtures", metrics["provider"]["stub_requests"]

    prior = {name: committed(revision, f"backend/output/{pdf.stem}/{name}")
             for name in ("blocks.json", "repaired.md", "chunked.json")}
    if prior["blocks.json"] is not None and prior["repaired.md"] is not None:
        source = scratch / pdf.stem
        source.mkdir()
        for name, content in prior.items():
            if content is not None:
                (source / name).write_bytes(content)
        replay_document(source, destination, source_pdf=pdf)
        return "versioned native extraction replayed against the original PDF", 0

    markdown, publication = extract_positioned_pdf(pdf)
    _publish_artifacts(destination, markdown, publication)
    return "local positioned PDF text recovery with partial layout coverage", 0


def native_dataset(path, destination):
    artifact = dataset(path)
    artifact["source_sha256"] = sha256(path.read_bytes()).hexdigest()
    with (destination / "chunked.json").open("w", encoding="utf-8") as target:
        json.dump(artifact, target, separators=(",", ":"), ensure_ascii=False, default=str)
        target.write("\n")
    return "native worksheet or CSV extraction", 0


def read_prior(revision, stem):
    raw = committed(revision, f"backend/output/{stem}/qualification.json")
    if raw is None:
        return {"status": "not_reviewed"}
    prior = json.loads(raw)
    return {key: prior[key] for key in (
        "status", "canonical_status", "eligible_inputs", "excluded_inputs", "coverage", "by_type",
        "relationship_counts", "flag_counts", "exclusion_reasons", "canonical_issues", "missing_pages",
    ) if key in prior}


def write_review(path, summary, destination):
    covered = summary["coverage"]
    lines = [
        f"# Chunk review for {path.name}", "",
        f"Source SHA-256: `{summary['source_sha256']}`", "",
        f"Recovery: {summary['artifact_origin']}. Canonical status: **{summary['canonical_status']}**.",
        "",
        f"Eligible inputs: {summary['eligible_inputs']}. Excluded inputs: {summary['excluded_inputs']}.",
        f"Narrative bytes covered: {covered['eligible_unique_bytes']} of {covered['canonical_narrative_bytes']}. "
        f"Overlap: {covered['duplication_ratio']:.2%}.",
        f"Missing text-layer pages: {', '.join(map(str, summary['missing_pages'])) or 'none'}.", "",
        "| Eligible type | Inputs |", "|---|---:|",
        *[f"| {kind} | {counts.get('eligible', 0)} |" for kind, counts in sorted(summary["by_type"].items())],
        "", "## Unresolved evidence", "",
        *[f"- {reason}: {count}" for reason, count in sorted(summary["canonical_issue_counts"].items())],
        "", "## Review flags", "",
        *[f"- {flag}: {count}" for flag, count in sorted(summary["flag_counts"].items())],
        "", "Open [canonical chunks](chunked.json), [prepared inputs](embedding_inputs.json), and "
        "[qualification details](qualification.json) for exact offsets, payloads, and before/after counts.",
        "The review requires manual chunk approval before embedding generation.", "",
    ]
    if summary["canonical_status"] == "PARTIAL" and path.suffix == ".pdf":
        lines.extend([
            "Positioned text is available for the recorded spans. OCR, visual descriptions, and "
            "unverified table grids require separate source qualification where listed.", "",
        ])
    (destination / "chunk_review.md").write_text("\n".join(lines), encoding="utf-8")


def qualify(path, destination, scratch, revision, prior_measurements):
    destination.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    if path.suffix.lower() == ".pdf":
        origin, stub_calls = canonical_pdf(path, destination, scratch, revision)
    else:
        origin, stub_calls = native_dataset(path, destination)
    recovery_ms = round((perf_counter() - started) * 1000, 2)
    canonical_path = destination / "chunked.json"
    canonical = json.loads(canonical_path.read_bytes())

    if path.suffix.lower() == ".pdf":
        measurements = measure(lambda: load_embedding_inputs(canonical_path), path)
    else:
        measurements = measure(lambda: build_embedding_inputs(canonical), path)
    manifest = load_embedding_inputs(canonical_path)
    encoded = encode_manifest(manifest)
    if encoded != encode_manifest(load_embedding_inputs(canonical_path)):
        raise ValueError(f"{path.name}: stored manifest is not reproducible")
    evidence = audit(canonical, manifest)
    if evidence["automated_failures"]:
        raise ValueError(f"{path.name}: {evidence['automated_failures'][:5]}")
    before = read_prior(revision, path.stem)
    if (prior := prior_measurements.get(path.name)) is not None and "build_ms_traced" in prior:
        before["build_ms_traced"] = prior["build_ms_traced"]
    summary = {
        **measurements, **evidence, "document": path.name, "status": "pending_manual_review",
        "artifact_origin": origin, "source_sha256": sha256(path.read_bytes()).hexdigest(),
        "integrity": manifest["canonical_artifact"]["integrity"], "manifest_sha256": sha256(encoded).hexdigest(),
        "before": before, "missing_pages": canonical["missing_pages"],
        "canonical_issues": len(canonical["unresolved"]),
        "canonical_issue_counts": Counter(row["reason"] for row in canonical["unresolved"]),
        "recovery_ms": recovery_ms, "model_calls": 0, "offline_stub_requests": stub_calls,
        "provider_tokens": None, "reproducible": True,
    }
    (destination / "embedding_inputs.json").write_bytes(encoded)
    (destination / "qualification.json").write_bytes(encode_manifest(summary))
    write_review(path, summary, destination)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--baseline", default=BASELINE)
    parser.add_argument("--baseline-measurements", type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    prior_measurements = {}
    if args.baseline_measurements:
        measured = json.loads(args.baseline_measurements.read_bytes())
        prior_measurements = {record["file"]: record for record in measured["documents"]}
    with TemporaryDirectory(prefix="kre-semantic-sources-") as work:
        for path in sorted((ROOT / "data").rglob("*")):
            if path.suffix.lower() in SOURCE_EXTENSIONS:
                result = qualify(path, args.output_dir / path.stem, Path(work), args.baseline, prior_measurements)
                print(f"{path.name}: {result['canonical_status']}, {result['eligible_inputs']} eligible", flush=True)
                results.append(result)
    print(f"{len(results)} reviewed fixtures, zero paid calls and zero embeddings generated.")


if __name__ == "__main__":
    main()
