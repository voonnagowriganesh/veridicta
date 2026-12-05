"""Create a public-safe Passport for the approved promotion refund cap run."""

import hashlib
from decimal import Decimal
from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist/real-world"
EVIDENCE = ROOT / "competition/evidence-pack/real-world"
FIXTURES = ROOT / "experiments/real_world"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    cases_file = FIXTURES / "promotion_refund_cases.json"
    expected_file = FIXTURES / "promotion_refund_expectations.json"
    contract_file = FIXTURES / "promotion_refund_cap_contract_proposal.json"
    raw = read(DIST / "promotion-refund-approved-raw.json")
    report = read(DIST / "promotion-refund-veridicta.json")
    cases = {row["id"]: row for row in read(cases_file)}
    expected = {row["id"]: row for row in read(expected_file)}
    upstream = {row["id"]: row for row in raw["observations"]}
    verified = {row["id"]: row for row in report["results"]}
    if not (cases.keys() == expected.keys() == upstream.keys() == verified.keys()
            and len(cases) == len(raw["observations"]) == len(report["results"])):
        raise ValueError("case identities differ")
    rows = []
    for case_id in cases:
        case = cases[case_id]
        truth = expected[case_id]
        result = upstream[case_id]
        verdict = verified[case_id]
        if result["status"] != "executed" or verdict["expected"] is not truth["expected_cap"]:
            raise ValueError(f"execution or oracle mismatch: {case_id}")
        actual_cents = Decimal(result["result"]["refund_amount"]) * 100
        if actual_cents != actual_cents.to_integral_value() or verdict["observed"] != (
                int(actual_cents) < truth["gross_refund_cents"]):
            raise ValueError(f"normalization mismatch: {case_id}")
        rows.append({"id": case_id, "input": case, "independent_expectation": truth,
                     "upstream_output": result, "normalized_observation": verdict["observed"],
                     "veridicta_expected": verdict["expected"], "veridicta_match": verdict["match"],
                     "replay_args": ["python", "-B", "-m", "veridicta", "verify",
                                     "experiments/real_world/promotion_refund_cap_contract_proposal.json",
                                     "dist/real-world/promotion-refund-observations.json", "--case", case_id]})
    if any(not row["veridicta_match"] for row in rows):
        raise ValueError("unexpected Veridicta discrepancy")
    passport = {
        "schema_version": 1, "kind": "software_change_passport",
        "mode": "external_upstream_recorded_observations", "change_id": "PROMO-001-pristine-baseline",
        "project": "mypromotion-engine-core", "repository": "https://github.com/faqtong39/mypromotion-engine-core",
        "license": "Apache-2.0", "project_version": "0.1.0 (untagged source snapshot)",
        "commit": "e7f3c077371a9b9ecea53ca171a607765b322215",
        "source_path": "promotion_engine/refund.py", "source_sha256": raw["source_sha256"],
        "rule_sources": ["https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/README.en.md",
                         "https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/tests/test_refund.py"],
        "contract_id": report["contract_id"], "contract_version": report["contract_version"],
        "contract_sha256": sha(contract_file), "case_set_sha256": sha(cases_file),
        "independent_expectations_sha256": sha(expected_file),
        "environment": "Windows laptop, Docker Desktop 29.0.1, pinned Python 3.11 Linux image, network none, read-only root/source/fixture mounts, no capabilities, no-new-privileges, UID 65534, 256 MiB, 1 CPU, 64 PID limit, 32 MiB tmpfs, 30s timeout",
        "observation_source": "actual pinned upstream refund.py via importlib; imported into Veridicta verify",
        "container_wall_ms": 1959.7574,
        "metrics": {"scenarios_attempted": len(rows), "successfully_executed": len(rows),
                    "execution_failures": 0, "unsupported_scenarios": 0,
                    "known_correct_controls": len(rows), "false_positives": 0,
                    "false_negatives": "UNAVAILABLE: no known defective implementation tested",
                    "detection_precision": "UNAVAILABLE: no positive detection target",
                    "detection_recall": "UNAVAILABLE: no known defective implementation tested",
                    "replay_success": "UNAVAILABLE: no discrepancy to replay",
                    "contract_clauses_exercised": 2, "contract_clauses_total": 2},
        "cases": rows,
        "limitations": ["The README describes refund allocation; the exact cap is evidenced primarily by the repository's own test, then separately approved by the developer.",
                        "The snapshot has no release tag, so commit and source hash are the primary identity.",
                        "No historical or seeded defect was tested for PROMO-001; zero discrepancies does not establish detection recall.",
                        "The categorical cap contract does not prove every refund amount is correct; an independent amount check covered these six cases."]}
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "promotion-promo001-passport.json").write_text(json.dumps(passport, indent=2) + "\n", encoding="utf-8")
    table = "".join("<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
        escape(row["id"]), row["independent_expectation"]["expected_refund_cents"],
        escape(row["upstream_output"]["result"]["refund_amount"]), row["veridicta_match"]) for row in rows)
    html = ("<!doctype html><html lang='en'><meta charset='utf-8'><title>PROMO-001 validation passport</title>"
            "<style>body{font:16px system-ui;max-width:1000px;margin:2rem auto;color:#182a37}"
            "table{border-collapse:collapse}th,td{border:1px solid #aab;padding:.5rem}</style>"
            "<h1>Software Change Passport: PROMO-001</h1><p>Actual upstream refund module at pinned commit;"
            " observations imported into Veridicta verify. Human review required.</p>"
            f"<p>Contract SHA-256: <code>{sha(contract_file)}</code></p>"
            "<table><tr><th>Case</th><th>Expected amount (cents)</th><th>Upstream amount</th><th>Veridicta match</th></tr>"
            + table + "</table><p>See the adjacent JSON for exact inputs, outputs, hashes, replay args and limits.</p></html>")
    (EVIDENCE / "promotion-promo001-passport.html").write_text(html, encoding="utf-8")
    print(json.dumps(passport["metrics"], sort_keys=True))


if __name__ == "__main__":
    main()
