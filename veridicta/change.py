"""Recorded change assessment with explicit approval and unknown states."""

import hashlib
import json
from pathlib import Path
import re
import subprocess

from .cli import read_json
from .contracts import require_keys, require_text, validate_contract
from .verification import verify


MAX_ARTIFACT_BYTES = 1_000_000
REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]*\Z")


def artifact(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute() or ".." in Path(name).parts:
        raise ValueError("artifact path must be relative without parent traversal")
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError("artifact path leaves the manifest directory")
    if path.stat().st_size > MAX_ARTIFACT_BYTES:
        raise ValueError("artifact exceeds the 1 MB limit")
    return read_json(path)


def inspect_git(root, base_ref, candidate_ref, mappings, suggestions):
    root = Path(root).resolve()
    for ref in (base_ref, candidate_ref):
        if not isinstance(ref, str) or not REF.fullmatch(ref) or ".." in ref or ref.endswith("."):
            raise ValueError("unsupported Git ref")

    def git(*args):
        completed = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, timeout=10,
        )
        if completed.returncode:
            raise ValueError("Git inspection failed; check repository root and refs")
        return completed.stdout

    actual = Path(git("rev-parse", "--show-toplevel").decode("utf-8").strip()).resolve()
    if actual != root:
        raise ValueError("selected path must be the repository root")
    base = git("rev-parse", "--verify", "--end-of-options", f"{base_ref}^{{commit}}").decode().strip()
    candidate = git("rev-parse", "--verify", "--end-of-options", f"{candidate_ref}^{{commit}}").decode().strip()
    raw = git("diff", "--no-ext-diff", "--name-status", "-z", "--find-renames", base, candidate)
    tokens = raw.decode("utf-8", "surrogateescape").split("\0")
    changed = []
    index = 0
    while index < len(tokens) and tokens[index]:
        status = tokens[index]
        if status.startswith(("R", "C")):
            old, new = tokens[index + 1:index + 3]
            index += 3
        else:
            old, new = None, tokens[index + 1]
            index += 2
        paths = (old, new) if old else (new,)
        mapped = sorted({row["requirement"] for row in mappings if row["path"] in paths})
        hinted = sorted({row["requirement"] for row in suggestions if row["path"] in paths})
        changed.append({"status": status, "old_path": old, "path": new,
                        "mapping_status": "reviewer_attested" if mapped else
                                          "suggested" if hinted else "unmapped",
                        "requirements": mapped, "suggestions": hinted})
    return {"root": "user_selected", "base_commit": base, "candidate_commit": candidate,
            "dirty": bool(git("status", "--porcelain", "-z", "--untracked-files=all")),
            "changes": changed,
            "mapping_limit": "reviewer names are local attestations, not authenticated identities"}


def validate_manifest(manifest):
    require_keys(manifest, ("schema_version", "id", "base_ref", "candidate_ref",
                            "baseline", "candidate", "path_mappings", "suggestions",
                            "approved_changes"), "change manifest")
    if type(manifest["schema_version"]) is not int or manifest["schema_version"] != 1:
        raise ValueError("unsupported change manifest version")
    require_text(manifest["id"], "change ID")
    for side in ("baseline", "candidate"):
        require_keys(manifest[side], ("contract", "observations", "provenance"), side)
        require_text(manifest[side]["contract"], f"{side} contract artifact")
        require_text(manifest[side]["observations"], f"{side} observations artifact")
        provenance = manifest[side]["provenance"]
        require_keys(provenance, ("producer", "declared_commit", "method"), "observation provenance")
        for value in provenance.values():
            require_text(value, "observation provenance value")
    for field in ("path_mappings", "suggestions", "approved_changes"):
        if not isinstance(manifest[field], list):
            raise ValueError(f"{field} must be a list")
    for row in manifest["path_mappings"]:
        require_keys(row, ("path", "requirement", "reviewer"), "path mapping")
        for value in row.values():
            require_text(value, "path mapping value")
    for row in manifest["suggestions"]:
        require_keys(row, ("path", "requirement"), "suggestion")
        for value in row.values():
            require_text(value, "suggestion value")
    ids = set()
    for row in manifest["approved_changes"]:
        require_keys(row, ("id", "baseline_expected", "candidate_expected", "reviewer", "reason"),
                     "approved change")
        require_text(row["id"], "approved change ID")
        require_text(row["reviewer"], "approved change reviewer")
        require_text(row["reason"], "approved change reason")
        if row["id"] in ids or type(row["baseline_expected"]) not in (str, int, bool) or \
                type(row["candidate_expected"]) not in (str, int, bool):
            raise ValueError("duplicate or unsupported approved change")
        ids.add(row["id"])


def assess(manifest_path, repo_root):
    manifest_path = Path(manifest_path).resolve()
    if manifest_path.stat().st_size > MAX_ARTIFACT_BYTES:
        raise ValueError("manifest exceeds the 1 MB limit")
    manifest, manifest_hash = read_json(manifest_path)
    validate_manifest(manifest)
    root = manifest_path.parent
    loaded = {}
    for side in ("baseline", "candidate"):
        contract, contract_hash = artifact(root, manifest[side]["contract"])
        observations, observations_hash = artifact(root, manifest[side]["observations"])
        validate_contract(contract)
        if not isinstance(observations, list):
            raise ValueError("observations must be a list")
        loaded[side] = {"contract": contract, "contract_sha256": contract_hash,
                        "contract_id": contract["id"], "contract_version": contract["version"],
                        "observations_sha256": observations_hash,
                        "provenance": manifest[side]["provenance"],
                        "results": {row["id"]: row for row in verify(contract, observations)}
                        if observations else {}}
    git = inspect_git(repo_root, manifest["base_ref"], manifest["candidate_ref"],
                      manifest["path_mappings"], manifest["suggestions"])
    approvals = {row["id"]: row for row in manifest["approved_changes"]}
    cases = []
    used = set()
    before = loaded["baseline"]["results"]
    after = loaded["candidate"]["results"]
    for case_id in sorted(before.keys() | after.keys()):
        base, candidate = before.get(case_id), after.get(case_id)
        approved = approvals.get(case_id)
        if base is None or candidate is None:
            status = "unknown_missing_observation"
        elif base["input"] != candidate["input"]:
            status = "unknown_input_changed"
        elif not base["match"] and not candidate["match"]:
            status = "preexisting_violation_persists"
        elif not base["match"]:
            status = "preexisting_violation_fixed"
        elif not candidate["match"]:
            status = "new_regression"
        elif type(base["expected"]) is not type(candidate["expected"]) or base["expected"] != candidate["expected"]:
            if (approved and type(approved["baseline_expected"]) is type(base["expected"])
                    and approved["baseline_expected"] == base["expected"]
                    and type(approved["candidate_expected"]) is type(candidate["expected"])
                    and approved["candidate_expected"] == candidate["expected"]):
                status = "approved_change"
                used.add(case_id)
            else:
                status = "unapproved_expected_change"
        else:
            status = "clean"
        cases.append({"id": case_id, "status": status, "baseline": base,
                      "candidate": candidate,
                      "change_approval": approved if status == "approved_change" else None})
    unused = sorted(approvals.keys() - used)
    counts = {status: sum(row["status"] == status for row in cases)
              for status in sorted({row["status"] for row in cases})}
    flags = []
    if git["dirty"]:
        flags.append("dirty_worktree")
    for side, commit_key in (("baseline", "base_commit"), ("candidate", "candidate_commit")):
        if loaded[side]["provenance"]["declared_commit"] != git[commit_key]:
            flags.append(f"{side}_provenance_revision_mismatch")
    if any(row["mapping_status"] != "reviewer_attested" for row in git["changes"]):
        flags.append("unverified_change_scope")
    if unused:
        flags.append("unused_change_approvals")
    if not cases:
        flags.append("no_recorded_cases")
    if any(row["status"] in {"new_regression", "unapproved_expected_change"}
           or row["status"].startswith("unknown") or row["status"] == "preexisting_violation_persists"
           for row in cases):
        flags.append("findings_or_unknowns")
    return {"schema_version": 1, "kind": "software_change_passport",
            "change_id": manifest["id"], "manifest_sha256": manifest_hash,
            "mode": "paired_recorded_observations", "git": git,
            "baseline": {key: loaded["baseline"][key] for key in ("contract_id", "contract_version", "contract_sha256", "observations_sha256", "provenance")},
            "candidate": {key: loaded["candidate"][key] for key in ("contract_id", "contract_version", "contract_sha256", "observations_sha256", "provenance")},
            "cases": cases, "counts": counts, "unused_change_approvals": unused,
            "coverage": {"recorded_case_count": len(cases),
                         "untested_changed_requirements": "UNKNOWN"},
            "risk_flags": flags, "review_state": "human_review_required",
            "limitations": ["Recorded observations may be stale or fabricated.",
                            "Reviewer names are local attestations, not authenticated identities.",
                            "This report does not execute changed code or establish complete coverage."]}


def assess_fix(original_manifest, fixed_manifest, repo_root):
    """Reassess a distinct fix revision while preserving original results."""
    original = assess(original_manifest, repo_root)
    fixed = assess(fixed_manifest, repo_root)
    return compare_fix_reports(original, fixed)


def compare_fix_reports(original, fixed):
    """Pin identities and classify fix evidence from two complete passports."""
    for side in ("baseline", "candidate"):
        if original[side]["contract_sha256"] != fixed[side]["contract_sha256"]:
            raise ValueError("contract identity changed during fix verification")
    if original["baseline"]["observations_sha256"] != fixed["baseline"]["observations_sha256"]:
        raise ValueError("baseline workload identity changed during fix verification")
    if original["git"]["base_commit"] != fixed["git"]["base_commit"]:
        raise ValueError("base revision changed during fix verification")
    if original["git"]["candidate_commit"] == fixed["git"]["candidate_commit"]:
        raise ValueError("fixed candidate must identify a distinct commit")
    before = {row["id"]: row for row in original["cases"]}
    after = {row["id"]: row for row in fixed["cases"]}
    if before.keys() != after.keys():
        raise ValueError("case IDs changed during fix verification")
    outcomes = []
    for case_id in sorted(before):
        old, new = before[case_id], after[case_id]
        for side in ("baseline", "candidate"):
            old_row, new_row = old[side], new[side]
            if (old_row is None) != (new_row is None) or \
                    (old_row and old_row["input"] != new_row["input"]):
                raise ValueError("case input or presence changed during fix verification")
        outcomes.append({"id": case_id, "original_status": old["status"],
                         "fixed_status": new["status"],
                         "resolved": old["status"] == "new_regression" and new["status"] == "clean"})
    new_failures = [row["id"] for row in outcomes
                    if row["fixed_status"] in {"new_regression", "unapproved_expected_change"}
                    and row["original_status"] not in {"new_regression", "unapproved_expected_change"}]
    unresolved = [row["id"] for row in outcomes if row["original_status"] == "new_regression"
                  and not row["resolved"]]
    original_regressions = [row["id"] for row in outcomes
                            if row["original_status"] == "new_regression"]
    original_digest = hashlib.sha256(json.dumps(original, sort_keys=True,
                                                 separators=(",", ":")).encode()).hexdigest()
    fixed_digest = hashlib.sha256(json.dumps(fixed, sort_keys=True,
                                              separators=(",", ":")).encode()).hexdigest()
    blocking_flags = sorted(set(fixed["risk_flags"]) - {"findings_or_unknowns"})
    return {"schema_version": 1, "kind": "software_change_fix_check",
            "original_passport_sha256": original_digest, "fixed_passport_sha256": fixed_digest,
            "original": original, "fixed": fixed, "case_outcomes": outcomes,
            "original_regressions": original_regressions,
            "new_failures": new_failures, "unresolved_regressions": unresolved,
            "fixed_identity_or_scope_flags": blocking_flags,
            "fix_check": "passed_recorded_controls" if original_regressions and not new_failures and not unresolved
                         and not blocking_flags else
                         "needs_review", "review_state": "human_review_required"}
