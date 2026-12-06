"""Execute the reviewed upstream refund module in a restricted offline container."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / ".private/mypromotion-engine-core/promotion_engine/refund.py"
FIXTURES = ROOT / "experiments/real_world"
OUTPUT = ROOT / "dist/real-world/promotion-sequence-raw.json"
METADATA = ROOT / "dist/real-world/promotion-sequence-run.json"
IMAGE = "sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34"
SOURCE_SHA256 = "d561b2fa088b00cdce2ae78a4b1c55bb12a1f9c545655590b1e539c276a19b92"


def main():
    if OUTPUT.exists() or METADATA.exists():
        raise ValueError("choose a fresh run output; existing evidence will not be replaced")
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("upstream source hash changed")
    command = ["docker", "run", "--rm", "--network", "none", "--read-only",
               "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
               "--pids-limit", "64", "--memory", "256m", "--cpus", "1",
               "--tmpfs", "/tmp:rw,nosuid,noexec,size=32m", "--user", "65534:65534",
               "--mount", f"type=bind,source={SOURCE},target=/source/refund.py,readonly",
               "--mount", f"type=bind,source={FIXTURES},target=/fixtures,readonly",
               IMAGE, "timeout", "30s", "python", "/fixtures/promotion_refund_sequence.py",
               "/fixtures/promotion_refund_sequence_cases.json"]
    started = time.perf_counter_ns()
    result = subprocess.run(command, cwd=ROOT, capture_output=True, timeout=35)
    duration_ms = round((time.perf_counter_ns() - started) / 1_000_000, 3)
    if result.returncode != 0:
        raise RuntimeError(f"container exit {result.returncode}: {result.stderr.decode('utf-8', 'replace')}")
    data = json.loads(result.stdout.decode("utf-8"))
    if data.get("source_sha256") != SOURCE_SHA256:
        raise ValueError("container returned a different upstream source hash")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(result.stdout)
    METADATA.write_text(json.dumps({"image": IMAGE, "source_sha256": SOURCE_SHA256,
                                    "command": command, "container_wall_ms": duration_ms,
                                    "stdout_sha256": hashlib.sha256(result.stdout).hexdigest(),
                                    "stderr": result.stderr.decode("utf-8", "replace")},
                                   indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"cases": len(data["cases"]),
                      "steps": sum(len(row["steps"]) for row in data["cases"]),
                      "container_wall_ms": duration_ms,
                      "raw_sha256": hashlib.sha256(result.stdout).hexdigest()}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("usage: python -B experiments/real_world/run_promotion_sequence.py")
    main()
