"""Product-level PROMO-002 exact-cent and classification checks."""

import copy
import json
from pathlib import Path
import unittest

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


if __name__ == "__main__":
    unittest.main()
