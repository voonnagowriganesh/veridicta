"""Create a reproducible local synthetic trace change and fix review fixture."""

import json
import hashlib
from pathlib import Path
import subprocess
import sys

from veridicta.passport import render_trace_html
from veridicta.trace_change import assess_trace, assess_trace_fix


ROOT = Path(__file__).resolve().parent.parent


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def provenance(commit):
    return {"producer": "synthetic fixture", "declared_commit": commit,
            "method": "manually recorded ordered events"}


def target_source(defective, label):
    decision = "total < 100" if defective else "total + amount <= 100"
    return (f"# {label}: synthetic trusted target for a 100-cent limit\n"
            "def run(operations):\n"
            "    total = 0\n"
            "    events = []\n"
            "    for operation in operations:\n"
            "        amount = operation['amount_cents']\n"
            "        before = total\n"
            f"        approved = {decision}\n"
            "        if approved:\n"
            "            total += amount\n"
            "        events.append({'id': operation['id'], 'amount_cents': amount,\n"
            "                       'approved': approved, 'balance_before_cents': before,\n"
            "                       'balance_after_cents': total})\n"
            "    return events\n")


def main(output):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    repo, data = output / "repo", output / "data"
    repo.mkdir()
    data.mkdir()
    git(repo, "init", "-q")
    git(repo, "config", "user.name", "Synthetic Fixture")
    git(repo, "config", "user.email", "fixture@example.invalid")
    refs = {}
    for name in ("base", "candidate", "fixed"):
        (repo / "rule.py").write_text(target_source(name == "candidate", name), encoding="utf-8")
        git(repo, "add", "rule.py")
        git(repo, "commit", "-qm", name)
        refs[name] = git(repo, "rev-parse", "HEAD")
    contract = json.loads((ROOT / "examples/synthetic-trace-contract.json").read_text(encoding="utf-8"))
    baseline = json.loads((ROOT / "examples/synthetic-trace-clean.json").read_text(encoding="utf-8"))
    candidate = json.loads((ROOT / "examples/synthetic-trace-defect.json").read_text(encoding="utf-8"))
    fixed = baseline
    for name, value in (("contract", contract), ("baseline", baseline),
                        ("candidate", candidate), ("fixed", fixed)):
        write(data / f"{name}.json", value)
    operations = [{"id": row["id"], "amount_cents": row["amount_cents"]} for row in baseline]
    write(data / "operations.json", operations)
    shared = {"schema_version": 1, "id": "synthetic-sequential-change",
              "base_ref": refs["base"], "contract": "contract.json",
              "baseline": {"events": "baseline.json", "provenance": provenance(refs["base"])},
              "path_mappings": [{"path": "rule.py", "requirement": contract["id"],
                                 "reviewer": "synthetic fixture"}], "suggestions": []}
    original = {**shared, "candidate_ref": refs["candidate"],
                "candidate": {"events": "candidate.json", "provenance": provenance(refs["candidate"])}}
    corrected = {**shared, "candidate_ref": refs["fixed"],
                 "candidate": {"events": "fixed.json", "provenance": provenance(refs["fixed"])}}
    write(data / "original-manifest.json", original)
    write(data / "fixed-manifest.json", corrected)
    live_shared = {"schema_version": 1, "id": "synthetic-executed-sequential-change",
                   "base_ref": refs["base"], "contract": "contract.json",
                   "contract_sha256": hashlib.sha256((data / "contract.json").read_bytes()).hexdigest(),
                   "operations": "operations.json",
                   "operations_file_sha256": hashlib.sha256((data / "operations.json").read_bytes()).hexdigest(),
                   "baseline": {"target": "rule.py", "function": "run"},
                   "path_mappings": shared["path_mappings"], "suggestions": []}
    write(data / "live-manifest.json", {**live_shared, "candidate_ref": refs["candidate"],
                                        "candidate": {"target": "rule.py", "function": "run"}})
    write(data / "fixed-live-manifest.json", {**live_shared, "candidate_ref": refs["fixed"],
                                              "candidate": {"target": "rule.py", "function": "run"}})
    passport = assess_trace(data / "original-manifest.json", repo)
    fix_check = assess_trace_fix(data / "original-manifest.json", data / "fixed-manifest.json", repo)
    write(output / "passport.json", passport)
    (output / "passport.html").write_text(render_trace_html(passport), encoding="utf-8")
    write(output / "fix-check.json", fix_check)
    print(json.dumps({"passport": str(output / "passport.html"), "status": passport["status"],
                      "counterexample_events": len(passport["counterexample"]),
                      "fix_check": fix_check["fix_check"]}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -B -m examples.trace_change_demo OUTPUT_DIRECTORY")
    main(sys.argv[1])
