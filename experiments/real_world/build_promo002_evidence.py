"""Publish public-safe PROMO-002 snapshots from verified ignored local runs."""

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "dist/real-world"
PUBLIC = ROOT / "competition/evidence-pack/real-world"


def main():
    passport = json.loads((LOCAL / "promo002-fix-passport-provenance.json").read_text(encoding="utf-8"))
    if passport["fix_check"] != "passed_recorded_controls":
        raise ValueError("fix comparison did not pass")
    public = {key: value for key, value in passport.items() if key != "execution_provenance"}
    public["execution_provenance"] = {}
    for label, key in (("baseline", "baseline"), ("seeded", "candidate"), ("fixed", "fixed")):
        meta = passport["execution_provenance"][key]
        raw = (LOCAL / f"promo002-{label}-raw.json").read_bytes()
        observations = (LOCAL / f"promo002-{label}-observations.json").read_bytes()
        if hashlib.sha256(raw).hexdigest() != meta["raw_sha256"] or \
                hashlib.sha256(observations).hexdigest() != passport["observation_hashes"][key]:
            raise ValueError("local evidence hash mismatch")
        public["execution_provenance"][key] = {field: meta[field] for field in
                                               ("label", "provenance", "upstream_commit", "image",
                                                "source_sha256", "pristine_source_sha256",
                                                "cases_sha256", "raw_sha256", "container_wall_ms")}
        (PUBLIC / f"promo002-{label}-observations.json").write_bytes(observations)
    public["provenance_limit"] = "Host commands and paths are retained in ignored local run metadata; public fields are local attestations."
    (PUBLIC / "promo002-change-passport.json").write_text(
        json.dumps(public, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"cases": len(public["comparisons"]),
                      "seeded_regressions_fixed": sum(row["classification"] == "seeded_regression_fixed"
                                                      for row in public["comparisons"])}, sort_keys=True))


if __name__ == "__main__":
    main()
