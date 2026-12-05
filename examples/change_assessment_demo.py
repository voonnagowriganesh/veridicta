"""Build a public-safe, replayable local change-assessment demonstration."""

import copy
import json
from pathlib import Path
import subprocess

from veridicta.change import assess, assess_fix
from veridicta.passport import render_html


ROOT = Path(__file__).resolve().parent.parent


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True, text=True, encoding="utf-8").stdout.strip()


def row(case, requested, observed):
    return {"id": case, "input": {"requested_days": requested, "balance_days": 5},
            "observed": observed}


def main(output=None):
    output = Path(output or ROOT / "dist" / "change-demo").resolve()
    if output.exists():
        raise ValueError(f"choose a new output directory: {output}")
    repo, data = output / "repo", output / "data"
    repo.mkdir(parents=True)
    data.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.name", "Synthetic Veridicta Fixture")
    git(repo, "config", "user.email", "fixture@example.invalid")
    (repo / "leave_rule.py").write_text(
        "def decide(requested_days, balance_days):\n"
        "    if min(requested_days, balance_days) < 0:\n"
        "        return 'invalid'\n"
        "    return 'approve'\n", encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "synthetic baseline")
    base_ref = git(repo, "rev-parse", "HEAD")
    git(repo, "mv", "leave_rule.py", "leave_policy.py")
    (repo / "leave_policy.py").write_text(
        "def decide(requested_days, balance_days):\n"
        "    if min(requested_days, balance_days) < 0:\n"
        "        return 'invalid'\n"
        "    if requested_days == balance_days or requested_days == 2:\n"
        "        return 'deny'\n"
        "    return 'approve'\n", encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "synthetic candidate")
    candidate_ref = git(repo, "rev-parse", "HEAD")
    (repo / "leave_policy.py").write_text(
        "def decide(requested_days, balance_days):\n"
        "    if min(requested_days, balance_days) < 0:\n"
        "        return 'invalid'\n"
        "    return 'deny' if requested_days == balance_days else 'approve'\n",
        encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "synthetic fix")
    fixed_ref = git(repo, "rev-parse", "HEAD")

    baseline = json.loads((ROOT / "examples" / "leave-contract.json").read_text(encoding="utf-8"))
    candidate = copy.deepcopy(baseline)
    candidate["version"] = "2"
    candidate["approval"]["version"] = "2"
    candidate["rules"][2]["when"][0]["op"] = "gte"
    candidate["rules"][2]["source"]["text"] = "Deny requests at or above balance."
    write(data / "baseline-contract.json", baseline)
    write(data / "candidate-contract.json", candidate)
    write(data / "baseline-observations.json", [
        row("clean", 1, "approve"), row("preexisting", 6, "approve"),
        row("approved-change", 5, "approve"), row("new-regression", 2, "approve"),
        row("missing", 3, "approve")])
    write(data / "candidate-observations.json", [
        row("clean", 1, "approve"), row("preexisting", 6, "approve"),
        row("approved-change", 5, "deny"), row("new-regression", 2, "deny")])
    write(data / "fixed-observations.json", [
        row("clean", 1, "approve"), row("preexisting", 6, "approve"),
        row("approved-change", 5, "deny"), row("new-regression", 2, "approve")])

    manifest = {"schema_version": 1, "id": "synthetic-leave-change",
                "base_ref": base_ref, "candidate_ref": candidate_ref,
                "baseline": {"contract": "baseline-contract.json",
                             "observations": "baseline-observations.json",
                             "provenance": {"producer": "Synthetic fixture generator",
                                            "declared_commit": base_ref,
                                            "method": "manually authored recording"}},
                "candidate": {"contract": "candidate-contract.json",
                              "observations": "candidate-observations.json",
                              "provenance": {"producer": "Synthetic fixture generator",
                                             "declared_commit": candidate_ref,
                                             "method": "manually authored recording"}},
                "path_mappings": [{"path": "leave_rule.py", "requirement": "L-OVER-BALANCE",
                                   "reviewer": "Synthetic fixture reviewer"}],
                "suggestions": [],
                "approved_changes": [{"id": "approved-change",
                                      "baseline_expected": "approve",
                                      "candidate_expected": "deny",
                                      "reviewer": "Synthetic fixture reviewer",
                                      "reason": "Synthetic change to equal-balance policy"}]}
    write(data / "original-manifest.json", manifest)
    fixed_manifest = copy.deepcopy(manifest)
    fixed_manifest["candidate_ref"] = fixed_ref
    fixed_manifest["candidate"]["observations"] = "fixed-observations.json"
    fixed_manifest["candidate"]["provenance"]["declared_commit"] = fixed_ref
    fixed_manifest["path_mappings"].append({"path": "leave_policy.py",
                                            "requirement": "L-OVER-BALANCE",
                                            "reviewer": "Synthetic fixture reviewer"})
    write(data / "fixed-manifest.json", fixed_manifest)

    live_cases = [{"id": item["id"], "input": item["input"]}
                  for item in json.loads((data / "baseline-observations.json").read_text(encoding="utf-8"))]
    write(data / "live-cases.json", live_cases)
    live_manifest = {"schema_version": 1, "id": "synthetic-live-leave-change",
                     "base_ref": base_ref, "candidate_ref": candidate_ref,
                     "baseline": {"contract": "baseline-contract.json", "target": "leave_rule.py",
                                  "function": "decide"},
                     "candidate": {"contract": "candidate-contract.json", "target": "leave_policy.py",
                                   "function": "decide"},
                     "cases": "live-cases.json",
                     "path_mappings": fixed_manifest["path_mappings"], "suggestions": [],
                     "approved_changes": manifest["approved_changes"]}
    write(data / "live-manifest.json", live_manifest)
    fixed_live_manifest = copy.deepcopy(live_manifest)
    fixed_live_manifest["candidate_ref"] = fixed_ref
    write(data / "fixed-live-manifest.json", fixed_live_manifest)

    original = assess(data / "original-manifest.json", repo)
    fix = assess_fix(data / "original-manifest.json", data / "fixed-manifest.json", repo)
    write(data / "passport.json", original)
    write(output / "fix-check.json", fix)
    (output / "passport.html").write_text(render_html(original), encoding="utf-8")
    print(f"Demo: {output}\nOriginal verdict counts: {original['counts']}\n"
          f"Fix check: {fix['fix_check']} (pre-existing finding remains)")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Create a synthetic local change-assessment review fixture")
    parser.add_argument("--output", type=Path, default=Path("dist/change-demo"), help="new output directory")
    main(parser.parse_args().output)
