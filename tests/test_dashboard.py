"""Offline dashboard indexes verdicts without executing or altering them."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from veridicta.dashboard import render_dashboard, summarize


ROOT = Path(__file__).resolve().parent.parent
REFUND = ROOT / "competition/evidence-pack/real-world/promo002-change-passport.json"


class DashboardTest(unittest.TestCase):
    def test_refund_summary_uses_report_data(self):
        report = json.loads(REFUND.read_text(encoding="utf-8"))
        row = summarize(REFUND.name, report)
        self.assertEqual(len(row["cases"]), 7)
        self.assertEqual(row["findings"], 2)
        self.assertEqual(row["mode"], "recorded_observations_only")
        self.assertIn("2 finding or review cases", render_dashboard([row]))

    def test_escapes_untrusted_values_and_rejects_malformed(self):
        report = {"kind": "software_change_passport", "change_id": "<script>alert(1)</script>",
                  "mode": "paired_recorded_observations", "cases": [{"id": "<img>", "status": "clean"}],
                  "risk_flags": [], "limitations": ["<unsafe>"]}
        html = render_dashboard([summarize("<report>.json", report)])
        self.assertNotIn("<img>", html)
        self.assertNotIn("<unsafe>", html)
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;img&gt;", html)
        with self.assertRaises(ValueError):
            summarize("broken.json", {**report, "cases": [{"id": "a", "status": "clean"},
                                                      {"id": "a", "status": "clean"}]})
        with self.assertRaises(ValueError):
            summarize("unknown.json", {"kind": "unknown"})
        with self.assertRaises(ValueError):
            summarize("broken.json", {**report, "limitations": "not a list"})

    def test_cli_writes_new_dashboard_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "dashboard.html"
            cmd = [sys.executable, "-B", "-m", "veridicta", "dashboard",
                   str(REFUND), "--html", str(output)]
            completed = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(json.loads(completed.stdout)["passports"], 1)
            self.assertIn("Passport dashboard", output.read_text(encoding="utf-8"))
            self.assertEqual(subprocess.run(cmd, cwd=ROOT, capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
