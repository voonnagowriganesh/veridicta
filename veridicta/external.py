"""Import recorded upstream evidence without executing its producer or adapter."""

import hashlib
import json
from pathlib import Path

from .change import MAX_ARTIFACT_BYTES
from .cli import read_json
from .contracts import require_keys, require_text, validate_contract
from .verification import verify


STATUSES = {"executed", "invalid_input", "execution_failure", "unsupported_scenario", "unknown_result"}


def _load(root, spec):
    raw, digest = _bytes(root, spec)
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                           parse_constant=_reject_constant)
    except (ValueError, RecursionError) as exc:
        raise ValueError(f"invalid external JSON: {exc}") from exc
    return value, digest


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError(f"unsupported JSON constant {value}")


def _bytes(root, spec):
    require_keys(spec, ("path", "sha256"), "external artifact")
    name, expected = spec["path"], spec["sha256"]
    require_text(name, "external artifact path")
    if not isinstance(expected, str) or len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
        raise ValueError("external artifact requires a lowercase SHA-256")
    relative = Path(name)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("external artifact path must stay inside the selected root")
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError("external artifact path leaves the selected root")
    if path.stat().st_size > MAX_ARTIFACT_BYTES:
        raise ValueError("external artifact exceeds the 1 MB limit")
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != expected:
        raise ValueError(f"external artifact hash mismatch: {name}")
    return raw, digest


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                      ensure_ascii=False).encode("utf-8")).hexdigest()


def import_external(manifest_path, artifact_root):
    """Verify a pinned import; declared upstream provenance is not authenticated."""
    root = Path(artifact_root).resolve()
    manifest_path = Path(manifest_path).resolve()
    if not manifest_path.is_relative_to(root) or manifest_path.stat().st_size > MAX_ARTIFACT_BYTES:
        raise ValueError("external manifest must be inside the selected root and at most 1 MB")
    manifest, manifest_hash = read_json(manifest_path)
    require_keys(manifest, ("schema_version", "id", "contract", "observations", "raw_output",
                            "adapter", "provenance"), "external manifest")
    if type(manifest["schema_version"]) is not int or manifest["schema_version"] != 1:
        raise ValueError("unsupported external manifest version")
    require_text(manifest["id"], "external import ID")
    provenance = manifest["provenance"]
    require_keys(provenance, ("project", "repository", "license", "release", "commit",
                              "artifact_sha256", "rule_source", "execution_command",
                              "environment", "approval_scope"), "external provenance")
    for key, value in provenance.items():
        require_text(value, f"external provenance {key}")
    contract, contract_hash = _load(root, manifest["contract"])
    observations, observations_hash = _load(root, manifest["observations"])
    raw, raw_hash = _load(root, manifest["raw_output"])
    _, adapter_hash = _bytes(root, manifest["adapter"])
    validate_contract(contract)
    if not isinstance(observations, list):
        raise ValueError("external observations must be a list")
    raw_rows = raw if isinstance(raw, list) else raw.get("observations") if isinstance(raw, dict) else None
    if not isinstance(raw_rows, list) or not raw_rows:
        raise ValueError("external raw output must contain a nonempty case list")
    raw_by_id = {}
    for row in raw_rows:
        if not isinstance(row, dict):
            raise ValueError("external raw case must be an object")
        case_id = row.get("id")
        require_text(case_id, "external raw case ID")
        if case_id in raw_by_id:
            raise ValueError(f"duplicate external raw case {case_id!r}")
        raw_by_id[case_id] = row
    obs_by_id = {}
    for row in observations:
        if not isinstance(row, dict):
            raise ValueError("external observation must be an object")
        case_id = row.get("id")
        require_text(case_id, "external observation ID")
        require_keys(row, ("id", "input", "observed"), "external observation")
        if case_id in obs_by_id or case_id not in raw_by_id:
            raise ValueError(f"duplicate or unmatched external observation {case_id!r}")
        obs_by_id[case_id] = row
    executed = []
    cases = []
    for case_id, raw_row in raw_by_id.items():
        status = raw_row.get("status", "executed")
        if not isinstance(status, str) or status not in STATUSES:
            raise ValueError(f"unsupported external case status for {case_id!r}")
        observation = obs_by_id.get(case_id)
        if (status == "executed") != (observation is not None):
            raise ValueError(f"external case/observation status mismatch for {case_id!r}")
        if observation is not None:
            if "input" in raw_row and raw_row["input"] != observation["input"]:
                raise ValueError(f"external raw input mismatch for {case_id!r}")
            if "observed" in raw_row and (type(raw_row["observed"]) is not type(observation["observed"])
                                          or raw_row["observed"] != observation["observed"]):
                raise ValueError(f"external raw outcome mismatch for {case_id!r}")
            executed.append(observation)
        cases.append({"id": case_id, "status": status, "raw_sha256": _digest(raw_row),
                      "raw": raw_row, "normalized": observation,
                      "normalized_sha256": _digest(observation) if observation is not None else None})
    results = {row["id"]: row for row in verify(contract, executed)} if executed else {}
    for row in cases:
        result = results.get(row["id"])
        row["verdict"] = ("compliant" if result["match"] else "violation") if result else row["status"]
        row["verification"] = result
    counts = {label: sum(row["verdict"] == label for row in cases)
              for label in sorted({row["verdict"] for row in cases})}
    return {"schema_version": 1, "kind": "external_observation_passport",
            "mode": "imported_external_observations", "id": manifest["id"],
            "manifest_sha256": manifest_hash, "contract_id": contract["id"],
            "contract_version": contract["version"], "contract_sha256": contract_hash,
            "observations_sha256": observations_hash, "raw_output_sha256": raw_hash,
            "adapter_sha256": adapter_hash, "provenance": provenance,
            "provenance_status": "declared_unverified", "cases": cases, "counts": counts,
            "review_state": "human_review_required",
            "limitations": ["Local hashes pin imported files; they do not authenticate upstream execution.",
                            "The adapter's semantic mapping from raw output to normalized observations is not independently verified here.",
                            "Only the approved scalar contract determines Veridicta verdicts.",
                            "No third-party code was executed by this import."]}
