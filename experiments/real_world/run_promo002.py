"""Run pinned public refund source or labeled seed in restricted offline Docker."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import platform
import re
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[2]
PRISTINE = ROOT / ".private/mypromotion-engine-core/promotion_engine/refund.py"
SEED = ROOT / "dist/real-world/promo002-seeded-refund.py"
CASES = ROOT / "experiments/real_world/promotion_refund_sequence_cases_v2.json"
OUT = ROOT / "dist/real-world"
IMAGE = "sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34"
PRISTINE_SHA = "d561b2fa088b00cdce2ae78a4b1c55bb12a1f9c545655590b1e539c276a19b92"
NEEDLE = b'if refund_amount > remaining:'
REPLACEMENT = b'if refund_amount > total_paid:  # SEEDED DEFECT: bypass remaining-balance cap'


def main(label, case_id=None, suffix=None, tag=None):
    if label not in ("baseline", "seeded", "fixed"):
        raise ValueError("choose baseline, seeded, or fixed")
    if suffix is not None and suffix != "review":
        raise ValueError("only the reviewed evidence suffix is supported")
    if tag is not None and not re.fullmatch(r"[a-z0-9-]{1,40}", tag):
        raise ValueError("run tag must be 1–40 lowercase letters, digits or hyphens")
    if hashlib.sha256(PRISTINE.read_bytes()).hexdigest() != PRISTINE_SHA:
        raise ValueError("pinned upstream source changed")
    OUT.mkdir(parents=True, exist_ok=True)
    selected_cases = None
    if case_id is not None:
        if case_id not in ("partial_then_cap", "one_cent_cap"):
            raise ValueError("replay is restricted to the two known seeded discrepancies")
        matches = [row for row in json.loads(CASES.read_text(encoding="utf-8")) if row["id"] == case_id]
        if len(matches) != 1:
            raise ValueError("replay case identity mismatch")
        selected_cases = OUT / f"promo002-replay-{case_id}-cases.json"
        expected_bytes = (json.dumps(matches, indent=2) + "\n").encode("utf-8")
        if selected_cases.exists() and selected_cases.read_bytes() != expected_bytes:
            raise ValueError("replay fixture changed")
        if not selected_cases.exists():
            selected_cases.write_bytes(expected_bytes)
    if label == "seeded":
        source = PRISTINE.read_bytes()
        if source.count(NEEDLE) != 1:
            raise ValueError("seed insertion target changed")
        derived = source.replace(NEEDLE, REPLACEMENT)
        if SEED.exists() and SEED.read_bytes() != derived:
            raise ValueError("seed source changed")
        if not SEED.exists():
            SEED.write_bytes(derived)
        target = SEED
    else:
        target = PRISTINE
    output_suffix = f"-{case_id}" if case_id else f"-{suffix}" if suffix else ""
    if tag:
        output_suffix += f"-{tag}"
    raw_path = OUT / f"promo002-{label}{output_suffix}-raw.json"
    meta_path = OUT / f"promo002-{label}{output_suffix}-run.json"
    if raw_path.exists() or meta_path.exists():
        raise ValueError("existing run evidence will not be replaced")
    target_hash = hashlib.sha256(target.read_bytes()).hexdigest()
    command = ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
               "--security-opt", "no-new-privileges", "--pids-limit", "64", "--memory", "256m",
               "--cpus", "1", "--tmpfs", "/tmp:rw,nosuid,noexec,size=32m", "--user", "65534:65534",
               "--mount", f"type=bind,source={target},target=/source/refund.py,readonly",
               "--mount", f"type=bind,source={CASES.parent},target=/fixtures,readonly",
               IMAGE, "timeout", "30s", "python", "/fixtures/promotion_refund_sequence.py",
               "/fixtures/promotion_refund_sequence_cases_v2.json"]
    if selected_cases is not None:
        command[-1] = "/replay.json"
        command[command.index(IMAGE):command.index(IMAGE)] = [
            "--mount", f"type=bind,source={selected_cases},target=/replay.json,readonly"]
    started_utc = datetime.now(timezone.utc).isoformat()
    started = time.perf_counter_ns()
    result = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=35)
    elapsed_ms = round((time.perf_counter_ns() - started) / 1_000_000, 3)
    finished_utc = datetime.now(timezone.utc).isoformat()
    if result.returncode:
        raise RuntimeError(f"Docker exit {result.returncode}: {result.stderr.decode('utf-8', 'replace')}")
    raw = json.loads(result.stdout)
    if raw["source_sha256"] != target_hash:
        raise ValueError("container source hash mismatch")
    raw_path.write_bytes(result.stdout)
    meta = {"label": label, "provenance": "public upstream" if label != "seeded" else "deliberately seeded local derivative",
            "source_role": "seeded cap-bypass derivative" if label == "seeded" else
                           "original upstream" if label == "baseline" else "restored original upstream",
            "seeded_change_id": "remaining_balance_cap_bypass" if label == "seeded" else None,
            "repository_url": "https://github.com/faqtong39/mypromotion-engine-core",
            "license": "Apache-2.0",
            "upstream_commit": "e7f3c077371a9b9ecea53ca171a607765b322215",
            "executed_revision": "e7f3c077371a9b9ecea53ca171a607765b322215" if label != "seeded" else
                                 "NO_GIT_COMMIT: local derivative of e7f3c077371a9b9ecea53ca171a607765b322215",
            "image": IMAGE, "source_sha256": target_hash, "pristine_source_sha256": PRISTINE_SHA,
            "cases_sha256": hashlib.sha256(CASES.read_bytes()).hexdigest(),
            "replay_case": case_id,
            "executed_cases_sha256": hashlib.sha256((selected_cases or CASES).read_bytes()).hexdigest(),
            "raw_sha256": hashlib.sha256(result.stdout).hexdigest(), "command": command,
            "container_wall_ms": elapsed_ms, "started_utc": started_utc,
            "finished_utc": finished_utc, "exit_code": result.returncode,
            "host_environment": {"platform": platform.platform(), "python": platform.python_version()},
            "isolation": ["network none", "read-only root filesystem", "read-only source and fixture mounts",
                          "nonroot UID/GID 65534", "all capabilities dropped", "no-new-privileges",
                          "64 PID limit", "256 MiB memory limit", "1 CPU limit",
                          "30-second container timeout", "35-second host timeout"],
            "stderr": result.stderr.decode("utf-8", "replace")}
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"label": label, "cases": len(raw["cases"]),
                      "steps": sum(len(c["steps"]) for c in raw["cases"]),
                      "source_sha256": target_hash, "raw_sha256": meta["raw_sha256"],
                      "duration_ms": elapsed_ms}, sort_keys=True))


if __name__ == "__main__":
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("label", choices=("baseline", "seeded", "fixed"))
    parser.add_argument("case_id", nargs="?")
    parser.add_argument("suffix", nargs="?")
    parser.add_argument("--tag")
    args = parser.parse_args()
    main(args.label, args.case_id if args.case_id != "review" else None,
         "review" if "review" in (args.case_id, args.suffix) else args.suffix, args.tag)
