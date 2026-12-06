"""Execute explicitly trusted, Git-pinned sequential targets on shared operations."""

import hashlib
import json
from pathlib import Path
import platform
import time

from .change import MAX_ARTIFACT_BYTES, artifact, inspect_git
from .cli import read_json
from .contracts import require_keys, require_text
from .live import _source_at, _target_path
from .trace import validate_trace_contract, verify_trace
from .trusted import collect_source


def _sha(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                      ensure_ascii=False).encode("utf-8")).hexdigest()


def _operations(value):
    if not isinstance(value, list) or not value:
        raise ValueError("live trace operations must be a nonempty list")
    seen = set()
    for row in value:
        require_keys(row, ("id", "amount_cents"), "live trace operation")
        require_text(row["id"], "live trace operation ID")
        if row["id"] in seen:
            raise ValueError("duplicate live trace operation ID")
        seen.add(row["id"])
        if type(row["amount_cents"]) is not int or row["amount_cents"] <= 0:
            raise ValueError("live trace amount must be a positive integer")


def _normalized(raw, operations):
    if not isinstance(raw, list) or len(raw) != len(operations):
        raise ValueError("target did not return one event per input operation")
    events = []
    before = 0
    for requested, row in zip(operations, raw):
        require_keys(row, ("id", "amount_cents", "approved", "balance_before_cents",
                           "balance_after_cents"), "executed trace event")
        if row["id"] != requested["id"] or type(row["amount_cents"]) is not int or \
                row["amount_cents"] != requested["amount_cents"]:
            raise ValueError("returned trace event does not match requested operation")
        if type(row["approved"]) is not bool or type(row["balance_before_cents"]) is not int or \
                type(row["balance_after_cents"]) is not int:
            raise ValueError("returned trace decision or state has the wrong type")
        expected_after = before + row["amount_cents"] if row["approved"] else before
        if row["balance_before_cents"] != before or row["balance_after_cents"] != expected_after:
            raise ValueError("returned trace state transition is inconsistent")
        before = expected_after
        events.append({"id": row["id"], "amount_cents": row["amount_cents"],
                       "approved": row["approved"]})
    return events


def _spec(manifest_path):
    path = Path(manifest_path).resolve()
    if path.stat().st_size > MAX_ARTIFACT_BYTES:
        raise ValueError("live trace manifest exceeds the 1 MB limit")
    spec, digest = read_json(path)
    require_keys(spec, ("schema_version", "id", "base_ref", "candidate_ref", "contract",
                        "contract_sha256", "operations", "operations_file_sha256",
                        "baseline", "candidate", "path_mappings", "suggestions"),
                 "live trace manifest")
    if type(spec["schema_version"]) is not int or spec["schema_version"] != 1:
        raise ValueError("unsupported live trace manifest version")
    require_text(spec["id"], "live trace ID")
    for field in ("contract", "operations"):
        require_text(spec[field], f"live trace {field} path")
    for side in ("baseline", "candidate"):
        require_keys(spec[side], ("target", "function"), f"{side} trusted target")
        _target_path(spec[side]["target"])
        if not isinstance(spec[side]["function"], str) or not spec[side]["function"].isidentifier():
            raise ValueError("trusted trace function must be a Python identifier")
    for field, keys in (("path_mappings", ("path", "requirement", "reviewer")),
                        ("suggestions", ("path", "requirement"))):
        if not isinstance(spec[field], list):
            raise ValueError(f"{field} must be a list")
        for row in spec[field]:
            require_keys(row, keys, field)
            for value in row.values():
                require_text(value, f"{field} value")
    return path, spec, digest


def assess_trace_live(manifest_path, repo_root, through=None):
    """Run trusted pinned targets; a Python environment is not a sandbox."""
    path, spec, manifest_hash = _spec(manifest_path)
    contract, contract_hash = artifact(path.parent, spec["contract"])
    if contract_hash != spec["contract_sha256"]:
        raise ValueError("live trace contract hash mismatch")
    validate_trace_contract(contract)
    operations, operations_file_hash = artifact(path.parent, spec["operations"])
    if operations_file_hash != spec["operations_file_sha256"]:
        raise ValueError("live trace operations hash mismatch")
    _operations(operations)
    if through is not None:
        if type(through) is not int or not 1 <= through <= len(operations):
            raise ValueError("trace replay position is outside the operation sequence")
        operations = operations[:through]
    operations_hash = _sha(operations)
    scope = inspect_git(repo_root, spec["base_ref"], spec["candidate_ref"],
                        spec["path_mappings"], spec["suggestions"])
    sides = {}
    for side, commit_key in (("baseline", "base_commit"), ("candidate", "candidate_commit")):
        target = spec[side]["target"]
        source, blob = _source_at(repo_root, scope[commit_key], target)
        source_hash = hashlib.sha256(source).hexdigest()
        started = time.perf_counter_ns()
        entry = {"commit": scope[commit_key], "target_path": target,
                 "function": spec[side]["function"], "git_blob": blob,
                 "source_sha256": source_hash, "operations_sha256": operations_hash}
        try:
            observations, actual_hash = collect_source(
                source, f"git:{scope[commit_key]}:{target}", spec[side]["function"],
                [{"id": "trace", "input": {"operations": operations}}])
            if actual_hash != source_hash or len(observations) != 1:
                raise ValueError("trusted source or result identity changed")
        except ValueError as exc:
            entry.update({"execution_status": "execution_failure", "error": str(exc),
                          "verdict": "unknown", "findings": []})
        else:
            raw = observations[0]["observed"]
            entry["raw_output"] = raw
            try:
                entry["raw_output_sha256"] = _sha(raw)
                events = _normalized(raw, operations)
                result = verify_trace(contract, events)
            except (TypeError, ValueError) as exc:
                entry.update({"execution_status": "unknown_result", "error": str(exc),
                              "verdict": "unknown", "findings": []})
            else:
                entry.update({"execution_status": "executed", "events": events,
                              "events_sha256": _sha(events), "verdict": result["verdict"],
                              "findings": result["findings"],
                              "final_observed_cents": raw[-1]["balance_after_cents"]})
        entry["duration_ms"] = round((time.perf_counter_ns() - started) / 1_000_000, 3)
        sides[side] = entry
    statuses = {side: entry["execution_status"] for side, entry in sides.items()}
    if any(value != "executed" for value in statuses.values()):
        status = "unknown_execution_failure" if "execution_failure" in statuses.values() else "unknown_result"
        changes = []
    else:
        before, after = sides["baseline"]["verdict"], sides["candidate"]["verdict"]
        status = {("compliant", "compliant"): "clean",
                  ("compliant", "violation"): "new_regression",
                  ("violation", "compliant"): "preexisting_violation_fixed",
                  ("violation", "violation"): "preexisting_violation_persists"}[(before, after)]
        changes = [row["id"] for row, other in zip(sides["baseline"]["events"],
                                                    sides["candidate"]["events"])
                   if row["approved"] is not other["approved"]]
    flags = []
    if scope["dirty"]:
        flags.append("dirty_worktree")
    if any(row["mapping_status"] != "reviewer_attested" for row in scope["changes"]):
        flags.append("unverified_change_scope")
    if status in ("new_regression", "preexisting_violation_persists"):
        flags.append("trace_violation")
    if status == "clean" and changes:
        flags.append("changed_decisions_review_required")
    if status.startswith("unknown"):
        flags.extend(sorted({value for value in statuses.values() if value != "executed"}))
    replay = ["assess-trace-live", str(manifest_path), "--repo", str(repo_root),
              "--trust-local-code"]
    if through is not None:
        replay.extend(["--through", str(through)])
    first_failure = (sides["candidate"]["findings"][0]
                     if status == "new_regression" else None)
    return {"schema_version": 1, "kind": "software_change_trace_passport",
            "mode": "trusted_python_git_blobs_sequential", "change_id": spec["id"],
            "manifest_sha256": manifest_hash, "contract_id": contract["id"],
            "contract_version": contract["version"], "contract_sha256": contract_hash,
            "contract_approval": contract["approval"], "maximum_cents": contract["maximum_cents"],
            "source": contract["source"],
            "operations": operations, "operations_sha256": operations_hash,
            "operations_file_sha256": operations_file_hash,
            "git": scope, "baseline": sides["baseline"], "candidate": sides["candidate"],
            "status": status, "decision_changes": changes, "risk_flags": flags,
            "counterexample": first_failure["first_failing_prefix"] if first_failure else None,
            "environment": {"platform": platform.system(), "python": platform.python_version()},
            "replay_args": replay,
            "prefix_replay_args": ["assess-trace-live", str(manifest_path), "--repo", str(repo_root),
                                   "--trust-local-code", "--through", str(first_failure["position"])]
                                  if first_failure else None,
            "review_state": "human_review_required",
            "limitations": ["Pinned source ran with the current user's permissions; this is not a sandbox.",
                            "Returned state was checked for internal consistency, not independently observed inside the target.",
                            "The synthetic contract checks one ordered resource; concurrency is not verified."]}


def assess_trace_live_fix(original_manifest, fixed_manifest, repo_root):
    original = assess_trace_live(original_manifest, repo_root)
    fixed = assess_trace_live(fixed_manifest, repo_root)
    if original["contract_sha256"] != fixed["contract_sha256"]:
        raise ValueError("trace contract changed during live fix verification")
    if original["operations_sha256"] != fixed["operations_sha256"]:
        raise ValueError("trace operations changed during live fix verification")
    if original["baseline"]["commit"] != fixed["baseline"]["commit"] or \
            original["baseline"]["source_sha256"] != fixed["baseline"]["source_sha256"]:
        raise ValueError("baseline trusted source changed during live fix verification")
    if original["candidate"]["commit"] == fixed["candidate"]["commit"]:
        raise ValueError("fixed candidate must identify a distinct commit")
    if original["baseline"].get("events_sha256") != fixed["baseline"].get("events_sha256"):
        raise ValueError("baseline execution changed during live fix verification")
    passed = (original["status"] == "new_regression" and fixed["status"] == "clean"
              and not fixed["risk_flags"])
    return {"schema_version": 1, "kind": "software_change_trace_fix_check",
            "mode": "trusted_python_git_blobs_sequential", "original": original, "fixed": fixed,
            "original_passport_sha256": _sha(original), "fixed_passport_sha256": _sha(fixed),
            "fix_check": "passed_executed_controls" if passed else "needs_review",
            "review_state": "human_review_required"}
