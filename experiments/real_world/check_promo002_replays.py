"""Check that independent Docker re-executions reproduce the two seeded defects."""

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "dist/real-world"
PUBLIC = ROOT / "competition/evidence-pack/real-world/promo002-replay-check.json"


def main():
    results = []
    for case_id in ("partial_then_cap", "one_cent_cap"):
        for label in ("baseline", "seeded", "fixed"):
            full = json.loads((LOCAL / f"promo002-{label}-raw.json").read_text(encoding="utf-8"))
            path = LOCAL / f"promo002-{label}-{case_id}-raw.json"
            replay_bytes = path.read_bytes()
            meta = json.loads((LOCAL / f"promo002-{label}-{case_id}-run.json").read_text(encoding="utf-8"))
            replay = json.loads(replay_bytes)
            if hashlib.sha256(replay_bytes).hexdigest() != meta["raw_sha256"] or \
                    replay["source_sha256"] != full["source_sha256"]:
                raise ValueError("replay source or raw hash mismatch")
            original = next(row for row in full["cases"] if row["id"] == case_id)
            current = replay["cases"]
            if len(current) != 1 or current[0]["id"] != case_id:
                raise ValueError("replay case mismatch")
            def decisions(row):
                return [{key: value for key, value in step.items() if key != "duration_ns"}
                        for step in row["steps"]]
            matched = decisions(original) == decisions(current[0])
            results.append({"case_id": case_id, "run": label, "reproduced": matched,
                            "source_sha256": replay["source_sha256"],
                            "raw_sha256": meta["raw_sha256"],
                            "container_wall_ms": meta["container_wall_ms"]})
    report = {"kind": "promo002_actual_upstream_replay_check",
              "project": "mypromotion-engine-core", "upstream_commit": "e7f3c077371a9b9ecea53ca171a607765b322215",
              "seeded_defect": "local derivative bypasses remaining-balance cap; not a historical upstream bug",
              "results": results, "matched": sum(row["reproduced"] for row in results),
              "attempted": len(results)}
    PUBLIC.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"attempted": len(results), "matched": report["matched"]}, sort_keys=True))
    if report["matched"] != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
