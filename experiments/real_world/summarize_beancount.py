"""Build an external-source Passport from captured upstream and Veridicta reports."""

import hashlib
from html import escape
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "competition/evidence-pack/real-world"
DIST = ROOT / "dist/real-world"
CASES = ROOT / "experiments/real_world/beancount_cases_proposal.json"
CONTRACT = ROOT / "experiments/real_world/beancount_balance_contract_proposal.json"
BASE_IMAGE = "sha256:b21a4ba0af6fba384c1b5711b9f20aa522669bfb92faa98a9104e0f9a31a1383"
SEEDED_IMAGE = "sha256:4518eaf62c70b77f7bbc25e2518f2860476f44f180cdc0cda4c822f01c4c31f2"


def load(path, encoding="utf-8"):
    return json.loads(path.read_text(encoding=encoding))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def by_id(rows):
    result = {row["id"]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError("duplicate case ID")
    return result


def main():
    cases = load(CASES)
    expected_by_id = {case["id"]: case["expected"] for case in cases}
    base_raw = by_id(load(DIST / "beancount-bc001-raw.json"))
    seeded_raw = by_id(load(DIST / "beancount-seeded-raw.json"))
    fixed_raw = by_id(load(DIST / "beancount-fix-raw.json"))
    base = by_id(load(DIST / "beancount-bc001-veridicta.json")["results"])
    seeded = by_id(load(DIST / "beancount-seeded-veridicta.json")["results"])
    fixed = by_id(load(DIST / "beancount-fix-veridicta.json")["results"])
    ids = {case["id"] for case in cases}
    if any(set(group) != ids for group in (base_raw, seeded_raw, fixed_raw, base, seeded, fixed)):
        raise ValueError("case sets differ across images or Veridicta reports")
    rows = []
    for case in cases:
        case_id = case["id"]
        expected = sum(case["postings_cents"]) == case["asserted_cents"]
        if expected is not case["expected"] or sum(case["postings_cents"]) != case["calculated_cents"]:
            raise ValueError(f"independent oracle changed for {case_id}")
        originals = (base_raw[case_id], seeded_raw[case_id], fixed_raw[case_id])
        if len({row["ledger_sha256"] for row in originals}) != 1:
            raise ValueError(f"upstream ledger changed across images for {case_id}")
        verification = (base[case_id], seeded[case_id], fixed[case_id])
        if any(row["expected"] is not expected or row["observed"] is not raw["observed"]
               for row, raw in zip(verification, originals)):
            raise ValueError(f"upstream and verifier mismatch for {case_id}")
        rows.append({"id": case_id, "input": case, "expected": expected,
                     "ledger_sha256": originals[0]["ledger_sha256"],
                     "baseline": {"observed": originals[0]["observed"], "errors": originals[0]["upstream_errors"],
                                  "veridicta_match": verification[0]["match"]},
                     "seeded_candidate": {"observed": originals[1]["observed"], "errors": originals[1]["upstream_errors"],
                                          "veridicta_match": verification[1]["match"]},
                     "fixed": {"observed": originals[2]["observed"], "errors": originals[2]["upstream_errors"],
                               "veridicta_match": verification[2]["match"]},
                     "upstream_replay_args": ["python", "/fixtures/beancount_adapter_proposal.py",
                                              "/fixtures/beancount_cases_proposal.json", case_id],
                     "veridicta_replay_args": ["python", "-B", "-m", "veridicta", "verify",
                                               "experiments/real_world/beancount_balance_contract_proposal.json",
                                               "dist/real-world/beancount-seeded-observations.json", "--case", case_id]})
    replay_ids = [row["id"] for row in rows if not row["seeded_candidate"]["veridicta_match"]]
    replays = []
    for case_id in replay_ids:
        observed = {}
        for variant in ("seeded", "pristine"):
            file = DIST / f"replay-{variant}-{case_id}.json"
            replay = load(file, "utf-16")
            if len(replay) != 1 or replay[0]["id"] != case_id or replay[0]["ledger_sha256"] != seeded_raw[case_id]["ledger_sha256"]:
                raise ValueError(f"replay identity mismatch for {case_id}")
            observed[variant] = replay[0]["observed"]
        replays.append({"id": case_id, "seeded_observed": observed["seeded"],
                        "pristine_observed": observed["pristine"],
                        "reproduced": observed["seeded"] is seeded_raw[case_id]["observed"],
                        "fixed": observed["pristine"] is expected_by_id[case_id]
                                 and observed["pristine"] is base_raw[case_id]["observed"]})
    exploratory = load(DIST / "beancount-exploratory-raw.json")
    # The pristine run is an independently checked control. A seeded effect is
    # an observed behavior change, regardless of the contract's Boolean value.
    seeded_effects = {row["id"] for row in rows
                      if row["seeded_candidate"]["observed"] is not row["baseline"]["observed"]}
    true_positives = sum(row["id"] in seeded_effects and not row["seeded_candidate"]["veridicta_match"]
                         for row in rows)
    false_positives = sum(row["id"] not in seeded_effects and not row["seeded_candidate"]["veridicta_match"]
                          for row in rows)
    false_negatives = sum(row["id"] in seeded_effects and row["seeded_candidate"]["veridicta_match"]
                          for row in rows)
    metrics = {
        "unique_scenarios_attempted": len(cases) + len(exploratory),
        "bc001_cases": len(cases), "exploratory_cases": len(exploratory),
        "recorded_case_evaluations": len(cases) * 3 + len(exploratory) + len(replays) * 2,
        "execution_failures": sum(row["status"] == "execution_failure" for row in exploratory),
        "invalid_input_cases": sum(row["topic"] == "invalid_input" for row in exploratory),
        "unsupported_contract_cases": sum(row["topic"] == "unsupported" for row in exploratory),
        "known_correct_baseline_controls": sum(row["baseline"]["veridicta_match"] for row in rows),
        "seeded_violations": len(seeded_effects),
        "seeded_defects_detected": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "detection_precision": true_positives / (true_positives + false_positives)
                               if true_positives + false_positives else None,
        "detection_recall": true_positives / (true_positives + false_negatives)
                            if true_positives + false_negatives else None,
        "counterexample_replay_success": sum(row["reproduced"] for row in replays),
        "fix_verification_success": sum(row["fixed"] for row in replays),
        "contract_clauses_exercised": 2,
        "contract_clauses_total": 2,
        "historical_upstream_defects_reproduced": 0,
        "historical_upstream_defect_metric": "UNAVAILABLE: no eligible affected/fixed version pair executed",
        "container_wall_ms": {"baseline": 1130.7495, "exploratory": 1432.7317,
                              "seeded_candidate": 2187.9112, "fixed": 1102.5493,
                              "six_replay_runs_total": 9824.2442},
    }
    if (any(not row["baseline"]["veridicta_match"] or not row["fixed"]["veridicta_match"] for row in rows)
            or len(replay_ids) != 3 or not all(row["reproduced"] and row["fixed"] for row in replays)):
        raise ValueError("control, replay or fix validation failed")
    passport = {
        "schema_version": 1, "kind": "software_change_passport",
        "mode": "external_upstream_recorded_observations",
        "change_id": "BC-001-seeded-balance-check-bypass",
        "rule_source": "https://beancount.github.io/docs/balance_assertions_in_beancount/",
        "repository": "https://github.com/beancount/beancount", "license": "GPL-2.0-only",
        "release": "3.2.3", "commit": "eeda2aa2a3204ffb980dab11220b2abde5e80b38",
        "package_wheel_sha256": "94a7d1713191af4645c27431b190248cc6aa3bd7535926be479723e93604459e",
        "contract_id": "BC-001-single-currency-balance-assertion", "contract_version": "bc-001-v1",
        "contract_sha256": digest(CONTRACT), "case_set_sha256": digest(CASES),
        "baseline_image": BASE_IMAGE, "seeded_candidate_image": SEEDED_IMAGE, "fixed_image": BASE_IMAGE,
        "seeded_change": "Only the tagged wheel's balance.py comparator was disabled in an isolated derivative image; this is not an upstream bug.",
        "seeded_source_before_sha256": "1f59427c8b6782f013a30b956bbdf322fff1448f2b4e2a0dfd6a0dea5c5d8206",
        "seeded_source_after_sha256": "e040a01a055c0d98bd03d3446b36a8923380ac4bb2c22c8443d6509dbc08cd4d",
        "environment": "Windows laptop, Docker Desktop 29.0.1, Linux amd64 image; network none, read-only root, no capabilities, no-new-privileges, UID 65534, 512 MiB, 1 CPU, 64 PID limit, 64 MiB tmpfs, 30s timeout, read-only fixture mount",
        "observation_source": "actual upstream beancount.loader.load_string via restricted container; imported into Veridicta verify",
        "metrics": metrics, "cases": rows, "replays": replays,
        "exploratory": exploratory,
        "limitations": ["BC-001 covers only an exact single USD account assertion after earlier integer-cent postings.",
                        "Exploratory cases have no approved expanded contract or Veridicta Boolean verdict.",
                        "The seeded bypass is an artificial defect, not a historical upstream defect.",
                        "Image rollback to the pristine upstream package is the fix control; no upstream code change is claimed.",
                        "Container wall times are single local measurements, not a general performance benchmark."]}
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    (EVIDENCE / "beancount-bc001-passport.json").write_text(json.dumps(passport, indent=2) + "\n", encoding="utf-8")
    table = "".join("<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
        escape(row["id"]), row["expected"], row["baseline"]["observed"],
        row["seeded_candidate"]["observed"], row["fixed"]["observed"]) for row in rows)
    html = ("<!doctype html><html lang='en'><meta charset='utf-8'><title>BC-001 external validation passport</title>"
            "<style>body{font:16px system-ui;max-width:1000px;margin:2rem auto;color:#182a37}"
            "table{border-collapse:collapse}th,td{border:1px solid #aab;padding:.5rem}</style>"
            "<h1>Software Change Passport: BC-001</h1><p>Actual upstream Beancount 3.2.3; candidate is a labeled seeded defect."
            " Observations were imported into Veridicta verify. Human review required.</p>"
            f"<p>Contract SHA-256: <code>{digest(CONTRACT)}</code></p>"
            f"<p>Seeded violations detected: {len(replay_ids)}/3; replay: {metrics['counterexample_replay_success']}/3;"
            f" fix: {metrics['fix_verification_success']}/3; false positives: {metrics['false_positives']}.</p>"
            "<table><tr><th>Case</th><th>Expected</th><th>Pristine upstream</th><th>Seeded candidate</th><th>Fixed pristine</th></tr>"
            + table + "</table><p>See the adjacent JSON for exact ledgers, errors, hashes, commands, limits and exploratory results.</p></html>")
    (EVIDENCE / "beancount-bc001-passport.html").write_text(html, encoding="utf-8")
    print(json.dumps(metrics, sort_keys=True))


if __name__ == "__main__":
    main()
