"""Export a public-safe summary from the locally checked PROMO-002 Passport."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "dist/real-world/promo002-git-source-bound-passport.json"
PUBLIC = ROOT / "competition/evidence-pack/real-world"


def main():
    report = json.loads(LOCAL.read_text(encoding="utf-8"))
    scope = report["git_source_scope"]
    link = report["source_link"]
    if report["fix_check"] != "passed_recorded_controls" or \
            report["execution_evidence_mode"] != "restricted_docker_run_raw_mapping_checked" or \
            not scope["executed_source_hashes_match_git_blobs"] or \
            len(link["links"]) != 2 or len(link["unmapped_clause_ids"]) != 5:
        raise ValueError("checked source/contract/Git comparison is incomplete")
    summary = {
        "kind": "promo002_checked_source_scope_summary", "schema_version": 1,
        "contract_id": report["contract_id"], "contract_version": report["contract_version"],
        "contract_sha256": report["contract_sha256"],
        "source_link": link, "git_source_scope": scope,
        "execution_evidence_mode": report["execution_evidence_mode"],
        "execution_source_sha256": {side: report["execution_provenance"][side]["source_sha256"]
                                     for side in ("baseline", "candidate", "fixed")},
        "observation_hashes": report["observation_hashes"],
        "fix_check": report["fix_check"],
        "classifications": {status: sum(row["classification"] == status for row in report["comparisons"])
                            for status in ("clean_control", "seeded_regression_fixed", "invalid_initial_control")},
        "limitations": ["Docker outputs and full checked run metadata remain in ignored local evidence; "
                        "the public summary does not independently authenticate their producer.",
                        "Isolated Git commits were created after execution and were not themselves executed.",
                        "The isolated source-only Git repository is ignored locally; commit objects are not distributed in this summary.",
                        "The two approved README links are related context only; exact sequential semantics "
                        "remain under the developer-approved contract interpretation."]}
    encoded = json.dumps(summary, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    if any(marker in encoded.lower() for marker in ("c:\\users\\", "appdata", ".private\\")):
        raise ValueError("public summary contains a local personal path")
    (PUBLIC / "promo002-source-git-scope.json").write_text(encoded, encoding="utf-8")
    print(json.dumps({"scenario_count": sum(summary["classifications"].values()),
                      "linked_spans": len(link["links"]), "unmapped_clauses": len(link["unmapped_clause_ids"]),
                      "source_blobs_checked": len(summary["execution_source_sha256"])}, sort_keys=True))


if __name__ == "__main__":
    main()
