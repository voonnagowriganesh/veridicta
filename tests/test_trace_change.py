"""Paired recorded trace, fix identity, and reviewer export controls."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from veridicta.trace_change import assess_trace, assess_trace_fix
from veridicta.passport import render_trace_html


ROOT = Path(__file__).resolve().parent.parent


class TraceChangeTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "repo"
        self.data = self.root / "data"
        self.repo.mkdir()
        self.data.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Synthetic Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        for name in ("base", "candidate", "fixed"):
            (self.repo / "rule.py").write_text(name, encoding="utf-8")
            self.git("add", "rule.py")
            self.git("commit", "-qm", name)
            setattr(self, f"{name}_ref", self.git("rev-parse", "HEAD"))
        contract = json.loads((ROOT / "examples/synthetic-trace-contract.json").read_text(encoding="utf-8"))
        contract["source"]["text"] = "Synthetic cap <script>alert(1)</script>"
        self.write("contract.json", contract)
        self.write("baseline.json", [{"id": "first", "amount_cents": 70, "approved": True},
                                     {"id": "second", "amount_cents": 40, "approved": False}])
        self.write("candidate.json", [{"id": "first", "amount_cents": 70, "approved": True},
                                      {"id": "second", "amount_cents": 40, "approved": True}])
        self.write("fixed.json", [{"id": "first", "amount_cents": 70, "approved": True},
                                  {"id": "second", "amount_cents": 40, "approved": False}])
        self.manifest = {"schema_version": 1, "id": "synthetic-trace-change",
                         "base_ref": self.base_ref, "candidate_ref": self.candidate_ref,
                         "contract": "contract.json",
                         "baseline": {"events": "baseline.json", "provenance": self.provenance(self.base_ref)},
                         "candidate": {"events": "candidate.json", "provenance": self.provenance(self.candidate_ref)},
                         "path_mappings": [{"path": "rule.py", "requirement": "SYNTHETIC-TRACE-001",
                                            "reviewer": "fixture reviewer"}], "suggestions": []}
        self.write("original-manifest.json", self.manifest)
        self.fixed_manifest = copy.deepcopy(self.manifest)
        self.fixed_manifest["candidate_ref"] = self.fixed_ref
        self.fixed_manifest["candidate"] = {"events": "fixed.json", "provenance": self.provenance(self.fixed_ref)}
        self.write("fixed-manifest.json", self.fixed_manifest)

    def provenance(self, commit):
        return {"producer": "synthetic fixture", "declared_commit": commit,
                "method": "recorded sequential events"}

    def write(self, name, value):
        (self.data / name).write_text(json.dumps(value), encoding="utf-8")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True,
                              capture_output=True, text=True).stdout.strip()

    def test_regression_fix_and_escaped_passport(self):
        original = assess_trace(self.data / "original-manifest.json", self.repo)
        self.assertEqual(original["status"], "new_regression")
        self.assertEqual(len(original["counterexample"]), 2)
        self.assertEqual(original["risk_flags"], ["trace_violation"])
        self.assertEqual(original["decision_changes"], ["second"])
        markup = render_trace_html(original)
        self.assertIn("&lt;script&gt;", markup)
        self.assertNotIn("<script>alert(1)</script>", markup)
        fix = assess_trace_fix(self.data / "original-manifest.json",
                               self.data / "fixed-manifest.json", self.repo)
        self.assertEqual(fix["fix_check"], "passed_recorded_controls")
        self.assertEqual(fix["fixed"]["status"], "clean")

    def test_fix_rejects_changed_intent_and_baseline(self):
        events = json.loads((self.data / "fixed.json").read_text())
        events[1]["amount_cents"] = 41
        self.write("fixed.json", events)
        with self.assertRaisesRegex(ValueError, "intent/order differ"):
            assess_trace_fix(self.data / "original-manifest.json",
                             self.data / "fixed-manifest.json", self.repo)
        events[1]["amount_cents"] = 40
        self.write("fixed.json", events)
        self.fixed_manifest["baseline"]["events"] = "candidate.json"
        self.write("fixed-manifest.json", self.fixed_manifest)
        with self.assertRaisesRegex(ValueError, "baseline trace changed"):
            assess_trace_fix(self.data / "original-manifest.json",
                             self.data / "fixed-manifest.json", self.repo)

    def test_cli_exits_and_path_escape_rejected(self):
        command = [sys.executable, "-B", "-m", "veridicta", "assess-trace",
                   str(self.data / "original-manifest.json"), "--repo", str(self.repo)]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "new_regression")
        self.manifest["contract"] = "../outside.json"
        self.write("original-manifest.json", self.manifest)
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)

    def test_compliant_but_changed_decision_needs_review(self):
        events = json.loads((self.data / "candidate.json").read_text())
        events[0]["approved"] = False
        self.write("candidate.json", events)
        report = assess_trace(self.data / "original-manifest.json", self.repo)
        self.assertEqual(report["status"], "clean")
        self.assertIn("changed_decisions_review_required", report["risk_flags"])


if __name__ == "__main__":
    unittest.main()
