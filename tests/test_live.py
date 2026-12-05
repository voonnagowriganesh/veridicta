"""Controlled live validation of explicitly trusted, pinned synthetic Git code."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from examples.change_assessment_demo import main as build_demo


ROOT = Path(__file__).resolve().parent.parent


class LiveChangeTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name) / "demo"
        build_demo(self.output)
        self.data = self.output / "data"
        self.repo = self.output / "repo"

    def call(self, *args):
        return subprocess.run([sys.executable, "-B", "-m", "veridicta", *args],
                              cwd=ROOT, capture_output=True, text=True, encoding="utf-8")

    def test_pinned_live_verdict_and_fix(self):
        original = self.call("assess-live", str(self.data / "live-manifest.json"),
                             "--repo", str(self.repo), "--trust-local-code")
        self.assertEqual(original.returncode, 1, original.stderr)
        report = json.loads(original.stdout)
        self.assertEqual(report["mode"], "trusted_python_git_blobs")
        self.assertEqual({row["id"]: row["status"] for row in report["cases"]},
                         {"approved-change": "approved_change", "clean": "clean",
                          "missing": "clean", "new-regression": "new_regression",
                          "preexisting": "preexisting_violation_persists"})
        self.assertEqual(report["execution"]["candidate"]["target_path"], "leave_policy.py")
        fixed = self.call("assess-live-fix", str(self.data / "live-manifest.json"),
                          str(self.data / "fixed-live-manifest.json"),
                          "--repo", str(self.repo), "--trust-local-code")
        self.assertEqual(fixed.returncode, 0, fixed.stderr)
        self.assertEqual(json.loads(fixed.stdout)["fix_check"], "passed_recorded_controls")

    def test_explicit_trust_and_pinned_source(self):
        no_trust = self.call("assess-live", str(self.data / "live-manifest.json"),
                             "--repo", str(self.repo))
        self.assertEqual(no_trust.returncode, 2)
        self.assertIn("--trust-local-code", no_trust.stderr)
        (self.repo / "leave_policy.py").write_text("def decide(**kwargs): return 'invalid'\n",
                                                      encoding="utf-8")
        pinned = self.call("assess-live", str(self.data / "live-manifest.json"),
                           "--repo", str(self.repo), "--trust-local-code")
        report = json.loads(pinned.stdout)
        self.assertIn("dirty_worktree", report["risk_flags"])
        self.assertEqual(next(row for row in report["cases"] if row["id"] == "new-regression")["status"],
                         "new_regression")
        manifest = json.loads((self.data / "live-manifest.json").read_text(encoding="utf-8"))
        manifest["candidate"]["target"] = "../leave_policy.py"
        (self.data / "bad-live-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        rejected = self.call("assess-live", str(self.data / "bad-live-manifest.json"),
                             "--repo", str(self.repo), "--trust-local-code")
        self.assertEqual(rejected.returncode, 2)


if __name__ == "__main__":
    unittest.main()
