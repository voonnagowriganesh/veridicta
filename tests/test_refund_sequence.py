"""Product-level PROMO-002 exact-cent and classification checks."""

import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from veridicta.passport import render_refund_html
from veridicta.refund_evidence import attach_refund_execution
from veridicta.refund_sequence import assess_refund_fix, verify_refund_sequence


ROOT = Path(__file__).resolve().parent.parent


class RefundSequenceTest(unittest.TestCase):
    def setUp(self):
        self.contract = json.loads((ROOT / "experiments/real_world/promotion_refund_sequence_contract_v2.json").read_text())
        self.clean = [{"id": "one", "total_paid_cents": 100, "initial_refunded_cents": 0,
                       "operations": [{"id": "A", "item_id": "A", "quantity": 1,
                                       "selected_net_cents": 100,
                                       "observation": {"refund_cents": 100,
                                                       "new_refunded_total_cents": 100}}]}]

    def test_exact_zero_and_clause_coverage(self):
        report = verify_refund_sequence(self.contract, self.clean)
        self.assertEqual(report["counts"]["compliant"], 1)
        self.assertEqual(report["cases"][0]["final_expected_total_cents"], 100)
        self.assertTrue(all(value == 1 for value in report["coverage"].values()))
        zero = copy.deepcopy(self.clean)
        zero[0]["initial_refunded_cents"] = 100
        zero[0]["operations"][0]["observation"] = {"refund_cents": 0,
                                                   "new_refunded_total_cents": 100}
        self.assertEqual(verify_refund_sequence(self.contract, zero)["counts"]["compliant"], 1)

    def test_one_cent_violation_and_first_prefix(self):
        bad = copy.deepcopy(self.clean)
        bad[0]["initial_refunded_cents"] = 99
        bad[0]["operations"][0]["observation"] = {"refund_cents": 2,
                                                  "new_refunded_total_cents": 101}
        row = verify_refund_sequence(self.contract, bad)["cases"][0]
        self.assertEqual(row["status"], "violation")
        self.assertEqual(row["first_violation"]["position"], 1)
        self.assertEqual(row["first_violation"]["refund_difference_cents"], 1)
        self.assertEqual(row["last_compliant_total_cents"], 99)
        self.assertEqual(row["expected_total_at_first_violation_cents"], 100)
        self.assertIsNone(row["final_expected_total_cents"])
        self.assertFalse(row["operations"][0]["checks"]["PROMO2-PAID-LIMIT"])

    def test_invalid_initial_missing_observation_and_unsupported_repeat(self):
        invalid = copy.deepcopy(self.clean)
        invalid[0]["initial_refunded_cents"] = 101
        self.assertEqual(verify_refund_sequence(self.contract, invalid)["cases"][0]["status"],
                         "invalid_initial_state")
        unknown = copy.deepcopy(self.clean)
        unknown[0]["operations"][0]["observation"] = {"refund_cents": 100}
        self.assertEqual(verify_refund_sequence(self.contract, unknown)["cases"][0]["status"],
                         "unknown_result")
        repeated = copy.deepcopy(self.clean)
        repeated[0]["operations"].append(copy.deepcopy(repeated[0]["operations"][0]))
        repeated[0]["operations"][1]["id"] = "second"
        self.assertEqual(verify_refund_sequence(self.contract, repeated)["cases"][0]["status"],
                         "unsupported_scenario")

    def test_version_change_requires_new_approval(self):
        changed = copy.deepcopy(self.contract)
        changed["version"] = "promo-002-v3"
        with self.assertRaisesRegex(ValueError, "not approved"):
            verify_refund_sequence(changed, self.clean)

    def test_three_way_fix_check_rejects_workload_change(self):
        defect = copy.deepcopy(self.clean)
        defect[0]["initial_refunded_cents"] = 99
        baseline = copy.deepcopy(defect)
        baseline[0]["operations"][0]["observation"] = {
            "refund_cents": 1, "new_refunded_total_cents": 100}
        defect[0]["operations"][0]["observation"] = {
            "refund_cents": 100, "new_refunded_total_cents": 199}
        result = assess_refund_fix(self.contract, baseline, defect, copy.deepcopy(baseline))
        self.assertEqual(result["fix_check"], "passed_recorded_controls")
        self.assertEqual(result["comparisons"][0]["classification"], "seeded_regression_fixed")
        changed = copy.deepcopy(defect)
        changed[0]["operations"][0]["selected_net_cents"] = 99
        with self.assertRaisesRegex(ValueError, "workload inputs changed"):
            assess_refund_fix(self.contract, baseline, changed, copy.deepcopy(baseline))

    def test_baseline_violation_is_not_assumed_correct(self):
        violating = copy.deepcopy(self.clean)
        violating[0]["operations"][0]["observation"] = {
            "refund_cents": 101, "new_refunded_total_cents": 101}
        report = assess_refund_fix(self.contract, violating, violating, self.clean)
        self.assertEqual(report["comparisons"][0]["classification"], "baseline_violation")
        self.assertEqual(report["fix_check"], "needs_review")

    def test_later_unknown_does_not_erase_prior_violation(self):
        rows = copy.deepcopy(self.clean)
        rows[0]["operations"][0]["observation"] = {
            "refund_cents": 101, "new_refunded_total_cents": 100}
        rows[0]["operations"].append({"id": "B", "item_id": "B", "quantity": 1,
                                      "selected_net_cents": 0, "observation": None})
        report = verify_refund_sequence(self.contract, rows)
        self.assertEqual(report["cases"][0]["status"], "violation_with_unknown_suffix")
        self.assertEqual(report["cases"][0]["first_violation"]["position"], 1)

    def test_reviewer_html_escapes_case_content_and_cli_writes_it(self):
        rows = copy.deepcopy(self.clean)
        rows[0]["id"] = "<script>alert(1)</script>"
        report = verify_refund_sequence(self.contract, rows)
        page = render_refund_html(report)
        self.assertIn("Business authority and derived clauses", page)
        self.assertIn("developer_approved_interpretation", page)
        self.assertIn("No README context link independently", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>", page)
        self.assertIn("Per-sequence verification", page)
        with tempfile.TemporaryDirectory() as folder:
            html = Path(folder) / "review.html"
            command = [sys.executable, "-B", "-m", "veridicta", "assess-refund-sequence-fix",
                       "experiments/real_world/promotion_refund_sequence_contract_v2.json",
                       "competition/evidence-pack/real-world/promo002-baseline-observations.json",
                       "competition/evidence-pack/real-world/promo002-seeded-observations.json",
                       "competition/evidence-pack/real-world/promo002-fixed-observations.json",
                       "--html", str(html)]
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Baseline, candidate and correction", html.read_text(encoding="utf-8"))

    def test_reviewer_summary_invalid_state_and_replay(self):
        baseline = json.loads((ROOT / "competition/evidence-pack/real-world/promo002-baseline-observations.json").read_text())
        candidate = json.loads((ROOT / "competition/evidence-pack/real-world/promo002-seeded-observations.json").read_text())
        fixed = json.loads((ROOT / "competition/evidence-pack/real-world/promo002-fixed-observations.json").read_text())
        report = assess_refund_fix(self.contract, baseline, candidate, fixed)
        report["replay_args"] = ["assess-refund-sequence-fix",
                                 "experiments/real_world/promotion_refund_sequence_contract_v2.json",
                                 "competition/evidence-pack/real-world/promo002-baseline-observations.json",
                                 "competition/evidence-pack/real-world/promo002-seeded-observations.json",
                                 "competition/evidence-pack/real-world/promo002-fixed-observations.json"]
        page = render_refund_html(report)
        for label in ("Total scenarios", "Clean controls", "Seeded regressions detected",
                      "Corrected observations verified", "Invalid initial-state controls",
                      "No execution metadata supplied", "First failing operation", "Clause coverage",
                      "Invalid starting state; no compliance verdict", "Matching baseline and corrected"):
            self.assertIn(label, page)
        self.assertIn("<b>7</b><span>Total scenarios", page)
        self.assertIn("<b>4</b><span>Clean controls", page)
        self.assertIn("<b>2</b><span>Seeded regressions detected", page)
        self.assertIn("<b>1</b><span>Invalid initial-state controls", page)
        self.assertIn("Recorded-observation replay", page)
        self.assertIn("python -B -m &#x27;veridicta&#x27; verify-refund-sequence", page)
        command = [sys.executable, "-B", "-m", "veridicta", "verify-refund-sequence",
                   report["replay_args"][1], report["replay_args"][3], "--case", "one_cent_cap"]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)

    def test_raw_mapping_rejects_modified_evidence_and_labels_provenance(self):
        rows = copy.deepcopy(self.clean)
        report = assess_refund_fix(self.contract, rows, rows, rows)
        raw = {"source_sha256": "source-a", "cases": [{"id": "one", "steps": [{
            "id": "A", "status": "executed", "result": {
                "refund_amount": "1.00", "refunded_total": "1.00"}}]}]}
        raw_hash = hashlib.sha256(json.dumps(raw).encode()).hexdigest()
        base_meta = {"repository_url": "https://example.org/repo", "upstream_commit": "abc",
                     "executed_revision": "abc", "source_sha256": "source-a",
                     "raw_sha256": raw_hash, "cases_sha256": "fixture", "command": ["docker", "run"],
                     "started_utc": "start", "finished_utc": "finish", "container_wall_ms": 1,
                     "exit_code": 0, "host_environment": {}, "isolation": [], "image": "image"}
        meta = {side: dict(base_meta) for side in ("baseline", "candidate", "fixed")}
        meta["candidate"]["source_sha256"] = "source-b"
        meta["candidate"]["seeded_change_id"] = "remaining_balance_cap_bypass"
        data = {side: copy.deepcopy(raw) for side in meta}
        data["candidate"]["source_sha256"] = "source-b"
        hashes = {side: raw_hash for side in meta}
        attach_refund_execution(report, {side: rows for side in meta}, meta, data, hashes, "fixture")
        self.assertIn("restricted_docker_run_raw_mapping_checked", render_refund_html(report))
        self.assertIn("two detections of one seeded defect", render_refund_html(report))
        self.assertIn("restores the original upstream implementation", render_refund_html(report))
        self.assertIn("Actual implementation re-execution", render_refund_html(report))
        self.assertNotIn("No execution metadata supplied", render_refund_html(report))
        tampered = copy.deepcopy(data)
        tampered["candidate"]["cases"][0]["steps"][0]["result"]["refund_amount"] = "1.01"
        with self.assertRaisesRegex(ValueError, "raw result differs"):
            attach_refund_execution(report, {side: rows for side in meta}, meta, tampered, hashes, "fixture")
        bad_meta = copy.deepcopy(meta)
        bad_meta["baseline"]["raw_sha256"] = "tampered"
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            attach_refund_execution(report, {side: rows for side in meta}, bad_meta, data, hashes, "fixture")


if __name__ == "__main__":
    unittest.main()
