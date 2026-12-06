"""Recorded sequential invariant and counterexample controls."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from veridicta.trace import verify_trace


ROOT = Path(__file__).resolve().parent.parent


class TraceTest(unittest.TestCase):
    def setUp(self):
        self.contract = json.loads((ROOT / "examples/synthetic-trace-contract.json").read_text(encoding="utf-8"))
        self.defect = json.loads((ROOT / "examples/synthetic-trace-defect.json").read_text(encoding="utf-8"))
        self.clean = json.loads((ROOT / "examples/synthetic-trace-clean.json").read_text(encoding="utf-8"))

    def test_first_failing_prefix_replays_and_clean_fix(self):
        report = verify_trace(self.contract, self.defect)
        self.assertEqual(report["verdict"], "violation")
        finding = report["findings"][0]
        self.assertEqual((finding["position"], finding["total_before_cents"],
                          finding["total_after_cents"]), (3, 70, 110))
        self.assertEqual(finding["first_failing_prefix"], self.defect[:3])
        self.assertEqual(finding["violation_cents"], 10)
        self.assertEqual(verify_trace(self.contract, finding["first_failing_prefix"])["verdict"], "violation")
        self.assertEqual(verify_trace(self.contract, self.clean)["verdict"], "compliant")

    def test_cli_exit_and_identity_hashes(self):
        command = [sys.executable, "-B", "-m", "veridicta", "verify-trace",
                   "examples/synthetic-trace-contract.json", "examples/synthetic-trace-defect.json"]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(len(report["contract_sha256"]), 64)
        self.assertEqual(len(report["events_sha256"]), 64)
        self.assertIn("replay_args", report)

    def test_invalid_events_and_unapproved_contract_rejected(self):
        duplicate = copy.deepcopy(self.defect)
        duplicate[1]["id"] = duplicate[0]["id"]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            verify_trace(self.contract, duplicate)
        wrong = copy.deepcopy(self.defect)
        wrong[0]["amount_cents"] = True
        with self.assertRaisesRegex(ValueError, "positive integer"):
            verify_trace(self.contract, wrong)
        self.contract["approval"]["version"] = "0"
        with self.assertRaisesRegex(ValueError, "approval"):
            verify_trace(self.contract, self.defect)

    def test_later_invalid_event_is_rejected_after_first_violation(self):
        events = copy.deepcopy(self.defect)
        events[-1]["approved"] = "yes"
        with self.assertRaisesRegex(ValueError, "Boolean"):
            verify_trace(self.contract, events)

    def test_sequential_boundary_and_unsupported_inputs(self):
        exact = [{"id": "exact", "amount_cents": 100, "approved": True}]
        self.assertEqual(verify_trace(self.contract, exact)["verdict"], "compliant")
        one_over = [{"id": "over", "amount_cents": 101, "approved": True}]
        self.assertEqual(verify_trace(self.contract, one_over)["findings"][0]["violation_cents"], 1)
        rejected = [{"id": "rejected", "amount_cents": 101, "approved": False}]
        self.assertEqual(verify_trace(self.contract, rejected)["verdict"], "compliant")
        for events, message in (([], "at least one"),
                                ([{"id": "x", "amount_cents": 1}], "approved"),
                                ([{"id": "x", "amount_cents": 0, "approved": True}], "positive"),
                                ([{"id": "x", "amount_cents": 1, "approved": True,
                                   "resource_id": "other"}], "exactly"),
                                ([{"id": "x", "amount_cents": 1, "approved": True,
                                   "timestamp": "later"}], "exactly")):
            with self.assertRaisesRegex(ValueError, message):
                verify_trace(self.contract, events)
        changed = copy.deepcopy(self.contract)
        changed["version"] = "2"
        with self.assertRaisesRegex(ValueError, "approval"):
            verify_trace(changed, exact)


if __name__ == "__main__":
    unittest.main()
