"""Create a synthetic end-to-end source-to-Passport recorded-evidence demo."""

import argparse
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shutil

from examples.change_assessment_demo import main as build_change_demo
from veridicta.intake import intake_requirements
from veridicta.passport import render_html
from veridicta.workflow import run_workflow


ROOT = Path(__file__).resolve().parents[1]


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(output):
    output = Path(output).resolve()
    if output.exists():
        raise ValueError(f"choose a new output directory: {output}")

    # This fixture creates synthetic Git revisions and recorded observations;
    # it does not execute the generated target implementation.
    # The lower-level demo prints its machine-specific output path; keep this
    # entry point's console output portable and safe to copy into public logs.
    with redirect_stdout(StringIO()):
        build_change_demo(output)
    repo, data = output / "repo", output / "data"
    source = b"Deny requests that exceed the available balance.\n"
    (repo / "policy.md").write_bytes(source)
    draft = intake_requirements(source, "synthetic leave policy fixture")
    write(repo / "draft.json", draft)
    write(repo / "mappings.json", [{
        "clause_id": "L-OVER-BALANCE",
        "span_id": "span-1",
        "reviewer": "Synthetic fixture mapping",
        "reason": "Demonstration mapping only; not a real policy attestation.",
    }])

    change = json.loads((data / "original-manifest.json").read_text(encoding="utf-8"))
    for side in ("baseline", "candidate"):
        change[side]["contract"] = Path(change[side]["contract"]).name
        change[side]["observations"] = Path(change[side]["observations"]).name
    artifact_names = (
        "baseline-contract.json", "candidate-contract.json",
        "baseline-observations.json", "candidate-observations.json",
    )
    for name in artifact_names:
        shutil.copyfile(data / name, repo / name)
    write(repo / "change.json", change)
    write(repo / "workflow.json", {
        "schema_version": 1,
        "kind": "approved_requirement_workflow",
        "mode": "paired_git_recorded",
        "source": "policy.md",
        "draft": "draft.json",
        "contract": "candidate-contract.json",
        "mappings": "mappings.json",
        "verification": {"change_manifest": "change.json"},
    })

    report = run_workflow(repo / "workflow.json", repo)
    write(output / "workflow-passport.json", report)
    (output / "workflow-passport.html").write_text(render_html(report), encoding="utf-8")
    summary = {
        "mode": report["workflow"]["mode"],
        "verification_mode": report.get("mode"),
        "counts": report.get("counts"),
        "source_link_count": len(report.get("source_link", {}).get("links", [])),
        "unmapped_clause_ids": report.get("source_link", {}).get("unmapped_clause_ids", []),
        "passport_json": "workflow-passport.json",
        "passport_html": "workflow-passport.html",
        "claim_limit": "Synthetic recorded observations; generated source was not executed.",
    }
    print(json.dumps(summary, indent=2))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("dist/workflow-demo"),
                        help="new output directory (must not already exist)")
    main(parser.parse_args().output)
