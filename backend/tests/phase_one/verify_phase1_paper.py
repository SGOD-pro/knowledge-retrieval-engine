"""Write and verify a Phase One paper bundle. Live inference is opt-in."""

import argparse
from collections import Counter
from dataclasses import asdict
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess

from aws.payroll import Usage
from tests.phase_one.test_phase1_repair_output_and_tables import (
    ODL_PATH,
    PDF_PATH,
    PaperReplayRuntime,
    assert_paper_equations,
    assert_paper_figures,
    assert_paper_headings,
    assert_paper_tables_and_usage,
    assert_visible_figure_details,
    load_paper_extraction,
    repair_paper,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--live", action="store_true", help="Send one bounded job to Bedrock")
    args = parser.parse_args()

    repo = PDF_PATH.parents[2]
    git = ["git", "-C", str(repo)]
    candidate_sha = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    if subprocess.run([*git, "diff", "--quiet", "HEAD", "--"], check=False).returncode:
        parser.error("Run from a checkout of the exact candidate with no tracked changes.")
    subprocess.run([*git, "ls-files", "--error-unmatch", str(ODL_PATH)], check=True, stdout=subprocess.DEVNULL)

    budget = Usage(
        calls=24, input_tokens=180_000, output_tokens=40_000,
        image_requests=16, cost_usd=Decimal("0.05"),
    ) if args.live else None
    runtime = None if args.live else PaperReplayRuntime()
    result = repair_paper(runtime, budget=budget)
    run_dir = result.write_run(args.output_dir, load_paper_extraction().markdown, run_sha=candidate_sha)
    print(f"Evidence saved to {run_dir}", flush=True)

    def verify_written_outputs():
        assert (run_dir / "published.md").read_bytes() == result.markdown.encode()
        structured = json.loads((run_dir / "blocks.json").read_text())
        assert structured["blocks"] == json.loads(json.dumps(result.blocks))
        assert structured["headings"] == list(result.headings)
        assert structured["figures"] == result.figure_descriptions
        for rows in (result.blocks, result.headings):
            assert all(row["published_version"] == structured["published_version"] for row in rows)
            assert all(row["source_version"] == result.source_version for row in rows)
        outcomes = json.loads((run_dir / "outcomes.json").read_text())
        assert outcomes["run_sha"] == candidate_sha
        assert outcomes["source_sha256"] == hashlib.sha256(PDF_PATH.read_bytes()).hexdigest()
        assert outcomes["targets"] == json.loads(json.dumps(result.target_outcomes))
        assert json.loads((run_dir / "telemetry.json").read_text()) == json.loads(result.telemetry.to_json())
        assert result.document_status == "COMPLETE", result.unresolved
        assert len(result.page_report) == 15

    checks = {
        "both_complete_equations": lambda: assert_paper_equations(result),
        "figures_and_captions": lambda: assert_paper_figures(result),
        "source_visual_details": lambda: assert_visible_figure_details(result),
        "headings_and_prose": lambda: assert_paper_headings(result),
        "complete_repaired_tables_and_model_calls": lambda: assert_paper_tables_and_usage(result),
        "written_publication_and_provenance": verify_written_outputs,
    }
    checks_passed = {}
    for name, check in checks.items():
        try:
            check()
        except (AssertionError, KeyError, ValueError, StopIteration) as error:
            checks_passed[name] = False
            print(f"FAIL {name} ({error!r})")
        else:
            checks_passed[name] = True
            print(f"PASS {name}")

    baseline = json.loads((ODL_PATH.parent.parent / "output/1706.03762v7_telemetry.json").read_text())
    call_counts = Counter(record.repair_kind for record in result.telemetry.call_records)
    passed = all(checks_passed.values())
    status = "PHASE ONE CLOSED" if args.live and passed else "LIVE VERIFICATION PENDING"
    receipt = {
        "status": status,
        "mode": "live" if args.live else "offline replay",
        "candidate_sha": candidate_sha,
        "source_sha256": result.source_sha256,
        "odl_sha256": hashlib.sha256(ODL_PATH.read_bytes()).hexdigest(),
        "offline_formula_crop_pixels": getattr(runtime, "formula_crop_size", None),
        "checks": checks_passed,
        "calls": dict(call_counts),
        "total_calls": result.telemetry.calls_attempted,
        "baseline_job": baseline["job_id"],
        "baseline_calls": baseline["calls_attempted"],
        "baseline_calls_by_kind": {row["repair_kind"]: row["calls_attempted"] for row in baseline["usage_by_model_and_kind"]},
        "calls_delta": result.telemetry.calls_attempted - baseline["calls_attempted"],
        "budget": {**asdict(budget), "cost_usd": str(budget.cost_usd)} if budget else None,
    }
    (run_dir / "verification.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(status)
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
