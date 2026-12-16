"""Create a synthetic end-to-end source-to-Passport recorded-evidence demo."""

import argparse
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shutil

from examples.change_assessment_demo import git as fixture_git, main as build_change_demo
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
    source = b"Deny requests at or above the available balance.\n"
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

    # Keep the generated fixture repository clean so the printed replay and
    # fix-check commands reproduce the preserved result after generation.
    fixture_git(repo, "add", "--", "policy.md", "draft.json", "mappings.json",
                "baseline-contract.json", "candidate-contract.json",
                "baseline-observations.json", "candidate-observations.json",
                "change.json", "workflow.json")
    fixture_git(repo, "commit", "-qm", "synthetic workflow review artifacts")

    report = run_workflow(repo / "workflow.json", repo)
    write(output / "workflow-passport.json", report)
    review_steps = (
        '<section><h2>Review and replay this synthetic fixture</h2>'
        '<p>Read <a href="repo/policy.md">the source clause</a>, '
        '<a href="repo/draft.json">intake draft</a>, '
        '<a href="repo/candidate-contract.json">candidate contract</a>, and '
        '<a href="repo/mappings.json">fixture mapping</a>. The mapping is a local '
        'demonstration attestation, not independent policy approval.</p>'
        '<p>From the Veridicta repository root, replay the recorded regression: '
        '<code>python -B -m veridicta verify '
        'dist/workflow-demo/repo/candidate-contract.json '
        'dist/workflow-demo/repo/candidate-observations.json '
        '--case new-regression</code>. Replace <code>dist/workflow-demo</code> '
        'with your chosen output path. Exit 1 is expected for the seeded finding.</p>'
        '<p>Read <a href="fix-check.json">the fix check</a>, which retains the '
        'original finding and checks recorded fixed observations. To rerun it, '
        'use <code>python -B -m veridicta assess-fix '
        'dist/workflow-demo/data/original-manifest.json '
        'dist/workflow-demo/data/fixed-manifest.json '
        '--repo dist/workflow-demo/repo</code> with your chosen output path. '
        'Exit 0 means the recorded fix controls passed; it does not mean '
        'the generated source was executed.</p></section>'
    )
    html = render_html(report).replace("</html>", review_steps + "</html>")
    (output / "workflow-passport.html").write_text(html, encoding="utf-8")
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
