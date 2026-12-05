"""Explicitly trusted, Git-pinned local change assessment."""

import json
from pathlib import Path
import re
import subprocess
import tempfile

from .change import MAX_ARTIFACT_BYTES, artifact, assess, compare_fix_reports, inspect_git
from .cli import read_json
from .contracts import require_keys, require_text
from .trusted import collect_source


HEX = re.compile(r"[0-9a-f]{40,64}\Z")


def _target_path(value):
    if (not isinstance(value, str) or not value.endswith(".py") or "\\" in value
            or ":" in value or any(ord(char) < 32 for char in value)
            or value.startswith(("/", "-")) or any(part in ("", ".", "..") for part in value.split("/"))):
        raise ValueError("trusted target must be a relative Python path in the selected Git revision")
    return value


def _git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, timeout=10)
    if result.returncode:
        raise ValueError("Git blob inspection failed")
    return result.stdout


def _source_at(root, commit, target):
    target = _target_path(target)
    entry = _git(root, "ls-tree", "-z", commit, "--", target)
    try:
        header, path = entry.removesuffix(b"\0").split(b"\t", 1)
        mode, kind, blob_id = header.decode("ascii").split(" ")
    except (ValueError, UnicodeDecodeError):
        raise ValueError("trusted target path is missing or ambiguous in Git") from None
    if path.decode("utf-8") != target or mode not in ("100644", "100755") or kind != "blob" or not HEX.fullmatch(blob_id):
        raise ValueError("trusted target must be an ordinary Python file at the pinned revision")
    size = int(_git(root, "cat-file", "-s", blob_id).strip())
    if size > MAX_ARTIFACT_BYTES:
        raise ValueError("trusted target exceeds the 1 MB limit")
    source = _git(root, "cat-file", "blob", blob_id)
    if len(source) != size:
        raise ValueError("trusted Git source size changed")
    return source, blob_id


def _write(path, value):
    path.write_text(json.dumps(value, sort_keys=True, ensure_ascii=False), encoding="utf-8")


def assess_live(manifest_path, repo_root):
    """Run explicitly trusted Git blobs on one shared, recorded case set."""
    manifest_path = Path(manifest_path).resolve()
    repo_root = Path(repo_root).resolve()
    if manifest_path.stat().st_size > MAX_ARTIFACT_BYTES:
        raise ValueError("live manifest exceeds the 1 MB limit")
    spec, spec_hash = read_json(manifest_path)
    require_keys(spec, ("schema_version", "id", "base_ref", "candidate_ref", "baseline",
                        "candidate", "cases", "path_mappings", "suggestions", "approved_changes"),
                 "live manifest")
    if type(spec["schema_version"]) is not int or spec["schema_version"] != 1:
        raise ValueError("unsupported live manifest version")
    cases, cases_hash = artifact(manifest_path.parent, spec["cases"])
    if not isinstance(cases, list) or not cases:
        raise ValueError("live cases must be a nonempty list")
    seen = set()
    for case in cases:
        require_keys(case, ("id", "input"), "live case")
        require_text(case["id"], "live case ID")
        if case["id"] in seen or not isinstance(case["input"], dict):
            raise ValueError("duplicate live case ID or invalid input")
        seen.add(case["id"])
    scope = inspect_git(repo_root, spec["base_ref"], spec["candidate_ref"],
                        spec["path_mappings"], spec["suggestions"])
    source_details = {}
    generated = {"schema_version": 1, "id": spec["id"],
                 "base_ref": scope["base_commit"], "candidate_ref": scope["candidate_commit"],
                 "path_mappings": spec["path_mappings"], "suggestions": spec["suggestions"],
                 "approved_changes": spec["approved_changes"]}
    with tempfile.TemporaryDirectory() as directory:
        temp = Path(directory)
        for side, commit_key in (("baseline", "base_commit"), ("candidate", "candidate_commit")):
            require_keys(spec[side], ("contract", "target", "function"), side)
            contract, contract_hash = artifact(manifest_path.parent, spec[side]["contract"])
            function = spec[side]["function"]
            if not isinstance(function, str) or not function.isidentifier():
                raise ValueError("trusted function must be a Python identifier")
            target = _target_path(spec[side]["target"])
            source, blob_id = _source_at(repo_root, scope[commit_key], target)
            observations, target_hash = collect_source(
                source, f"git:{scope[commit_key]}:{target}", function, cases)
            _write(temp / f"{side}-contract.json", contract)
            _write(temp / f"{side}-observations.json", observations)
            generated[side] = {"contract": f"{side}-contract.json",
                               "observations": f"{side}-observations.json",
                               "provenance": {"producer": "local_trusted_git_blob_execution",
                                              "declared_commit": scope[commit_key],
                                              "method": "trusted Python execution on pinned Git source"}}
            source_details[side] = {"target_path": target, "function": function,
                                    "git_blob": blob_id, "source_sha256": target_hash,
                                    "input_contract_sha256": contract_hash}
        _write(temp / "manifest.json", generated)
        report = assess(temp / "manifest.json", repo_root)
    report["mode"] = "trusted_python_git_blobs"
    report["live_manifest_sha256"] = spec_hash
    report["cases_sha256"] = cases_hash
    report["execution"] = source_details
    report["limitations"] = ["Trusted target code ran with the current user's permissions.",
                             "Imports and other side effects of trusted code are not isolated.",
                             "Generated cases do not establish complete requirement coverage.",
                             "Reviewer names are local attestations, not authenticated identities."]
    return report


def assess_live_fix(original_manifest, fixed_manifest, repo_root):
    original = assess_live(original_manifest, repo_root)
    fixed = assess_live(fixed_manifest, repo_root)
    if original["cases_sha256"] != fixed["cases_sha256"]:
        raise ValueError("live case set changed during fix verification")
    if original["execution"]["baseline"] != fixed["execution"]["baseline"]:
        raise ValueError("baseline trusted source changed during fix verification")
    return compare_fix_reports(original, fixed)
