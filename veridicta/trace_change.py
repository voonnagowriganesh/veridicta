"""Git-scoped comparison of recorded sequential traces and a later fix."""

import hashlib
import json
from pathlib import Path

from .change import MAX_ARTIFACT_BYTES, artifact, inspect_git
from .cli import read_json
from .contracts import require_keys, require_text
from .trace import validate_trace_contract, verify_trace


def _manifest(path):
    path = Path(path).resolve()
    if path.stat().st_size > MAX_ARTIFACT_BYTES:
        raise ValueError("trace change manifest exceeds the 1 MB limit")
    spec, digest = read_json(path)
    require_keys(spec, ("schema_version", "id", "base_ref", "candidate_ref", "contract",
                        "baseline", "candidate", "path_mappings", "suggestions"),
                 "trace change manifest")
    if type(spec["schema_version"]) is not int or spec["schema_version"] != 1:
        raise ValueError("unsupported trace change manifest version")
    require_text(spec["id"], "trace change ID")
    require_text(spec["contract"], "trace contract path")
    for side in ("baseline", "candidate"):
        require_keys(spec[side], ("events", "provenance"), f"{side} trace")
        require_text(spec[side]["events"], f"{side} trace path")
        require_keys(spec[side]["provenance"], ("producer", "declared_commit", "method"),
                     f"{side} trace provenance")
        for value in spec[side]["provenance"].values():
            require_text(value, f"{side} provenance value")
    for field, keys in (("path_mappings", ("path", "requirement", "reviewer")),
                        ("suggestions", ("path", "requirement"))):
        if not isinstance(spec[field], list):
            raise ValueError(f"{field} must be a list")
        for row in spec[field]:
            require_keys(row, keys, field)
            for value in row.values():
                require_text(value, f"{field} value")
    return path, spec, digest


def _intent(events):
    return [(row["id"], row["amount_cents"]) for row in events]


def assess_trace(manifest_path, repo_root):
    path, spec, manifest_hash = _manifest(manifest_path)
    root = path.parent
    contract, contract_hash = artifact(root, spec["contract"])
    validate_trace_contract(contract)
    scope = inspect_git(repo_root, spec["base_ref"], spec["candidate_ref"],
                        spec["path_mappings"], spec["suggestions"])
    sides = {}
    intents = {}
    for side in ("baseline", "candidate"):
        events, events_hash = artifact(root, spec[side]["events"])
        result = verify_trace(contract, events)
        intents[side] = _intent(events)
        sides[side] = {"events_sha256": events_hash, "events": events,
                       "provenance": spec[side]["provenance"],
                       "verdict": result["verdict"], "event_count": result["event_count"],
                       "checked_prefix_count": result["checked_prefix_count"],
                       "findings": result["findings"]}
    if intents["baseline"] != intents["candidate"]:
        raise ValueError("baseline and candidate trace event intent/order differ")
    before, after = sides["baseline"]["verdict"], sides["candidate"]["verdict"]
    decision_changes = [row["id"] for row, other in zip(sides["baseline"]["events"],
                                                          sides["candidate"]["events"])
                        if row["approved"] is not other["approved"]]
    status = {("compliant", "compliant"): "clean",
              ("compliant", "violation"): "new_regression",
              ("violation", "compliant"): "preexisting_violation_fixed",
              ("violation", "violation"): "preexisting_violation_persists"}[(before, after)]
    flags = []
    if scope["dirty"]:
        flags.append("dirty_worktree")
    if any(row["mapping_status"] != "reviewer_attested" for row in scope["changes"]):
        flags.append("unverified_change_scope")
    for side, commit_key in (("baseline", "base_commit"), ("candidate", "candidate_commit")):
        if sides[side]["provenance"]["declared_commit"] != scope[commit_key]:
            flags.append(f"{side}_provenance_revision_mismatch")
    if status in ("new_regression", "preexisting_violation_persists"):
        flags.append("trace_violation")
    if status == "clean" and decision_changes:
        flags.append("changed_decisions_review_required")
    return {"schema_version": 1, "kind": "software_change_trace_passport",
            "mode": "paired_recorded_sequential_trace", "change_id": spec["id"],
            "manifest_sha256": manifest_hash, "contract_id": contract["id"],
            "contract_version": contract["version"], "contract_sha256": contract_hash,
            "contract_approval": contract["approval"], "maximum_cents": contract["maximum_cents"],
            "source": contract["source"], "git": scope, "baseline": sides["baseline"],
            "candidate": sides["candidate"], "status": status,
            "counterexample": sides["candidate"]["findings"][0]["first_failing_prefix"]
                              if status == "new_regression" else None,
            "event_intent": intents["baseline"], "decision_changes": decision_changes,
            "risk_flags": flags,
            "review_state": "human_review_required",
            "limitations": ["Recorded traces and reviewer names are unauthenticated local attestations.",
                            "This checks sequential order for one resource, not concurrency or total workload coverage."]}


def assess_trace_fix(original_manifest, fixed_manifest, repo_root):
    original = assess_trace(original_manifest, repo_root)
    fixed = assess_trace(fixed_manifest, repo_root)
    if original["contract_sha256"] != fixed["contract_sha256"]:
        raise ValueError("trace contract changed during fix verification")
    if original["git"]["base_commit"] != fixed["git"]["base_commit"]:
        raise ValueError("baseline trace revision changed during fix verification")
    if original["baseline"]["events_sha256"] != fixed["baseline"]["events_sha256"]:
        raise ValueError("baseline trace changed during fix verification")
    if original["event_intent"] != fixed["event_intent"]:
        raise ValueError("trace event intent/order changed during fix verification")
    if original["git"]["candidate_commit"] == fixed["git"]["candidate_commit"]:
        raise ValueError("fixed trace candidate must use a distinct commit")
    passed = (original["status"] == "new_regression" and fixed["status"] == "clean"
              and not fixed["risk_flags"])
    def digest(report):
        return hashlib.sha256(json.dumps(report, sort_keys=True, separators=(",", ":"))
                              .encode("utf-8")).hexdigest()
    return {"schema_version": 1, "kind": "software_change_trace_fix_check",
            "original_passport_sha256": digest(original), "fixed_passport_sha256": digest(fixed),
            "original": original, "fixed": fixed,
            "fix_check": "passed_recorded_controls" if passed else "needs_review",
            "review_state": "human_review_required"}
