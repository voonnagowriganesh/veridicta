"""Bounded, offline RES-003 feasibility probes; not product architecture."""

import hashlib
import json
from pathlib import Path
import subprocess

from veridicta.contracts import validate_contract
from veridicta.verification import verify


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def git_scope(root, base, candidate, declared, reviewed=(), suggestions=None):
    """Read two explicit revisions and report path mapping without guessing ownership."""
    root = Path(root).resolve()
    reviewed = set(reviewed)
    suggestions = suggestions or {}

    def git(*args):
        return subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, text=True,
            encoding="utf-8", check=True,
        ).stdout

    revisions = {name: git("rev-parse", "--verify", f"{ref}^{{commit}}").strip()
                 for name, ref in (("base", base), ("candidate", candidate))}
    dirty = bool(git("status", "--porcelain", "--untracked-files=all"))
    changed = []
    raw = git("diff", "--name-status", "-z", "--find-renames", revisions["base"],
              revisions["candidate"]).split("\0")
    index = 0
    while index < len(raw) and raw[index]:
        status = raw[index]
        if status.startswith("R") or status.startswith("C"):
            old, new = raw[index + 1:index + 3]
            index += 3
        else:
            old = None
            new = raw[index + 1]
            index += 2
        paths = [new] if old is None else [old, new]
        matches = {path: declared[path] for path in paths if path in declared}
        hints = {path: suggestions[path] for path in paths if path in suggestions}
        if matches:
            mapping = "reviewer_verified" if all(path in reviewed for path in matches) else "declared_unverified"
        else:
            mapping = "heuristic_suggestion" if hints else "unmapped"
        changed.append({"status": status, "old": old, "path": new,
                        "mapping": mapping, "requirements": sorted(set(matches.values())),
                        "suggestions": sorted(set(hints.values()))})
    return {"revisions": revisions, "dirty": dirty, "changes": changed,
            "mapping_authority": "reviewed paths require external reviewer evidence; suggestions never count as coverage"}


def paired_observations(base_contract, candidate_contract, baseline, candidate):
    """Classify only matched recorded cases against each revision's own oracle."""
    validate_contract(base_contract)
    validate_contract(candidate_contract)
    base_rows = {row["id"]: row for row in verify(base_contract, baseline)} if baseline else {}
    candidate_rows = {row["id"]: row for row in verify(candidate_contract, candidate)} if candidate else {}
    results = []
    for case in sorted(base_rows.keys() | candidate_rows.keys()):
        before, after = base_rows.get(case), candidate_rows.get(case)
        if before is None or after is None:
            status = "unknown_missing_observation"
        elif before["input"] != after["input"]:
            status = "unknown_input_changed"
        elif not before["match"] and not after["match"]:
            status = "preexisting_violation_persists"
        elif not before["match"]:
            status = "preexisting_violation_fixed"
        elif not after["match"]:
            status = "new_regression"
        elif before["expected"] != after["expected"]:
            status = "approved_change"
        else:
            status = "clean"
        results.append({"id": case, "status": status, "baseline": before,
                        "candidate": after})
    return {"baseline_contract_sha256": digest(base_contract),
            "candidate_contract_sha256": digest(candidate_contract),
            "baseline_observations_sha256": digest(baseline),
            "candidate_observations_sha256": digest(candidate), "results": results}


def refund_invariant(events, maximum_cents):
    """Check a sequential approved-total limit on a recorded, resettable trace."""
    if type(maximum_cents) is not int or maximum_cents < 0:
        raise ValueError("maximum_cents must be a nonnegative integer")
    if not isinstance(events, list) or not events:
        raise ValueError("events must be a nonempty list")
    total = 0
    seen = set()
    findings = []
    for position, event in enumerate(events, 1):
        if not isinstance(event, dict) or set(event) != {"attempt", "order", "amount_cents", "approved"}:
            raise ValueError("event has invalid fields")
        if (not isinstance(event["attempt"], str) or not event["attempt"]
                or event["attempt"] in seen or event["order"] != "synthetic-order"
                or type(event["amount_cents"]) is not int or event["amount_cents"] <= 0
                or type(event["approved"]) is not bool):
            raise ValueError("invalid or duplicate recorded refund event")
        seen.add(event["attempt"])
        if event["approved"]:
            total += event["amount_cents"]
        if total > maximum_cents:
            findings.append({"position": position, "attempt": event["attempt"],
                             "approved_total_cents": total, "limit_cents": maximum_cents})
    return {"trace_sha256": digest(events), "findings": findings,
            "mode": "recorded_sequential_trace"}


def fix_evidence(original, fixed, original_identity, fixed_identity):
    """Preserve original paired evidence and reject changed oracle/workload identity."""
    for label, report in (("original", original), ("fixed", fixed)):
        if report["baseline_contract_sha256"] != original_identity["baseline_contract_sha256"]:
            raise ValueError(f"{label} baseline contract identity mismatch")
        if report["candidate_contract_sha256"] != original_identity["candidate_contract_sha256"]:
            raise ValueError(f"{label} candidate contract identity mismatch")
        if report["baseline_observations_sha256"] != original_identity["baseline_observations_sha256"]:
            raise ValueError(f"{label} baseline workload identity mismatch")
    if fixed["candidate_observations_sha256"] != fixed_identity["candidate_observations_sha256"]:
        raise ValueError("fixed workload identity mismatch")
    if [r["id"] for r in original["results"]] != [r["id"] for r in fixed["results"]]:
        raise ValueError("case IDs changed during fix verification")
    return {"original_report_sha256": digest(original), "fixed_report_sha256": digest(fixed),
            "original_results": original["results"], "fixed_results": fixed["results"]}
