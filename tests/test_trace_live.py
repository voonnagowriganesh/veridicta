"""Actual execution of pinned synthetic trace implementations and fix controls."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from veridicta.trace_live import assess_trace_live, assess_trace_live_fix


ROOT = Path(__file__).resolve().parent.parent


class LiveTraceTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / "fixture"
        subprocess.run([sys.executable, "-B", "-m", "examples.trace_change_demo", str(self.output)],
                       cwd=ROOT, check=True, capture_output=True, text=True)
        self.repo = self.output / "repo"
        self.data = self.output / "data"

    def test_pinned_execution_detects_earlier_real_failure_and_replays_prefix(self):
        report = assess_trace_live(self.data / "live-manifest.json", self.repo)
        self.assertEqual(report["mode"], "trusted_python_git_blobs_sequential")
        self.assertEqual(report["status"], "new_regression")
        self.assertEqual(report["baseline"]["verdict"], "compliant")
        self.assertEqual(report["candidate"]["verdict"], "violation")
        self.assertEqual(report["candidate"]["findings"][0]["position"], 2)
        self.assertEqual(report["candidate"]["findings"][0]["violation_cents"], 20)
        self.assertEqual(len(report["counterexample"]), 2)
        self.assertEqual(report["baseline"]["raw_output"][1]["balance_after_cents"], 70)
        self.assertEqual(report["candidate"]["raw_output"][1]["balance_after_cents"], 120)
        replay = assess_trace_live(self.data / "live-manifest.json", self.repo, through=2)
        self.assertEqual(replay["status"], "new_regression")
        self.assertEqual(replay["candidate"]["events"], report["counterexample"])
        self.assertEqual(report["baseline"]["source_sha256"], replay["baseline"]["source_sha256"])

    def test_fixed_commit_reexecutes_same_operations(self):
        report = assess_trace_live_fix(self.data / "live-manifest.json",
                                       self.data / "fixed-live-manifest.json", self.repo)
        self.assertEqual(report["fix_check"], "passed_executed_controls")
        self.assertEqual(report["fixed"]["candidate"]["final_observed_cents"], 75)
        self.assertEqual(report["original"]["operations_sha256"], report["fixed"]["operations_sha256"])

    def test_trust_gate_and_tampered_operations_rejected(self):
        command = [sys.executable, "-B", "-m", "veridicta", "assess-trace-live",
                   str(self.data / "live-manifest.json"), "--repo", str(self.repo)]
        denied = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(denied.returncode, 2)
        manifest = json.loads((self.data / "fixed-live-manifest.json").read_text())
        manifest["operations"] = "other-operations.json"
        (self.data / "other-operations.json").write_text(
            json.dumps([{"id": "different", "amount_cents": 1}]), encoding="utf-8")
        (self.data / "fixed-live-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "operations hash mismatch"):
            assess_trace_live_fix(self.data / "live-manifest.json",
                                  self.data / "fixed-live-manifest.json", self.repo)

    def test_execution_failure_is_unknown_not_compliant(self):
        (self.repo / "rule.py").write_text("def run(operations):\n    raise RuntimeError('fixture failure')\n",
                                            encoding="utf-8")
        subprocess.run(["git", "-C", str(self.repo), "add", "rule.py"], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.repo), "commit", "-qm", "failing fixture"],
                       check=True, capture_output=True)
        bad_ref = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"],
                                 check=True, capture_output=True, text=True).stdout.strip()
        manifest = json.loads((self.data / "live-manifest.json").read_text())
        manifest["candidate_ref"] = bad_ref
        (self.data / "failure-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        report = assess_trace_live(self.data / "failure-manifest.json", self.repo)
        self.assertEqual(report["status"], "unknown_execution_failure")
        self.assertEqual(report["candidate"]["execution_status"], "execution_failure")
        self.assertEqual(report["candidate"]["verdict"], "unknown")

    def test_modified_input_evidence_is_rejected_before_execution(self):
        path = self.data / "operations.json"
        operations = json.loads(path.read_text(encoding="utf-8"))
        operations[0]["amount_cents"] = 69
        path.write_text(json.dumps(operations), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "operations hash mismatch"):
            assess_trace_live(self.data / "live-manifest.json", self.repo)


if __name__ == "__main__":
    unittest.main()
