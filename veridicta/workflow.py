"""One bounded source-to-verdict handoff for existing approved contract modes."""

import hashlib
import json
from pathlib import Path

from .change import MAX_ARTIFACT_BYTES, assess
from .cli import attach_source_link, read_json
from .refund_sequence import assess_refund_fix
from .source_link import link_requirements


def run_workflow(manifest_path, workspace):
    workspace = Path(workspace).resolve()
    manifest_path = Path(manifest_path).resolve()
    if not workspace.is_dir() or not manifest_path.is_relative_to(workspace) or \
            manifest_path.stat().st_size > MAX_ARTIFACT_BYTES:
        raise ValueError("workflow manifest must be a bounded file inside the selected workspace")
    manifest, manifest_hash = read_json(manifest_path)
    if not isinstance(manifest, dict) or type(manifest.get("schema_version")) is not int or \
            manifest["schema_version"] != 1 or \
            manifest.get("kind") != "approved_requirement_workflow" or \
            manifest.get("mode") not in {"paired_git_recorded", "refund_sequence_recorded"}:
        raise ValueError("unsupported workflow manifest")

    def selected(name):
        if not isinstance(name, str) or not name or Path(name).is_absolute() or \
                ".." in Path(name).parts or "\\" in name or ":" in name:
            raise ValueError("workflow artifact path must be relative to the selected workspace")
        path = (workspace / name).resolve()
        if not path.is_relative_to(workspace) or not path.is_file() or \
                path.stat().st_size > MAX_ARTIFACT_BYTES:
            raise ValueError("workflow artifact is missing, oversized or outside the workspace")
        return path

    required = {"source", "draft", "contract", "mappings", "verification"}
    if not required.issubset(manifest) or not isinstance(manifest["verification"], dict):
        raise ValueError("workflow manifest is missing source or verification artifacts")
    source = selected(manifest["source"])
    draft, draft_hash = read_json(selected(manifest["draft"]))
    contract, contract_hash = read_json(selected(manifest["contract"]))
    mappings, mappings_hash = read_json(selected(manifest["mappings"]))
    link = link_requirements(source.read_bytes(), draft, contract, mappings)
    link["contract_sha256"] = contract_hash
    link["mappings_sha256"] = mappings_hash
    link_hash = hashlib.sha256((json.dumps(link, sort_keys=True) + "\n").encode()).hexdigest()
    verification = manifest["verification"]
    if manifest["mode"] == "paired_git_recorded":
        if set(verification) != {"change_manifest"}:
            raise ValueError("paired Git workflow requires one change manifest")
        report = assess(selected(verification["change_manifest"]), workspace)
        candidate = report["candidate"]
        attach_source_link(report, link, link_hash, contract_hash,
                           candidate["contract_id"], candidate["contract_version"])
    else:
        if set(verification) != {"baseline", "candidate", "fixed"}:
            raise ValueError("refund workflow requires baseline, candidate and fixed observations")
        loaded = {side: read_json(selected(verification[side])) for side in
                  ("baseline", "candidate", "fixed")}
        report = assess_refund_fix(contract, *[loaded[side][0] for side in
                                            ("baseline", "candidate", "fixed")])
        report["contract_sha256"] = contract_hash
        report["observation_hashes"] = {side: loaded[side][1] for side in loaded}
        attach_source_link(report, link, link_hash, contract_hash)
        report["replay_args"] = ["assess-refund-sequence-fix", manifest["contract"],
                                 verification["baseline"], verification["candidate"],
                                 verification["fixed"]]
    report["workflow"] = {"kind": "approved_requirement_workflow", "mode": manifest["mode"],
                          "manifest_sha256": manifest_hash, "source_sha256": link["source_sha256"],
                          "draft_sha256": draft_hash, "contract_sha256": contract_hash,
                          "mappings_sha256": mappings_hash,
                          "stages": ["exact_source_intake_checked", "approved_contract_checked",
                                     "locally_attested_source_links_checked", "recorded_behavior_verified"],
                          "limitations": ["The workflow consumes existing approved contracts; it does not draft or approve them.",
                                          "Recorded observations are not direct target execution or authenticated provenance.",
                                          "Source links are local reviewer attestations, not semantic proof."]}
    return report
