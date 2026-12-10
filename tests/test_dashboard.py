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
    def test_case_groups_keep_invalid_separate_and_escape_links(self):
        report = {"kind": "software_change_passport", "change_id": "sample",
                  "mode": "paired_recorded_observations", "cases": [
                      {"id": "a", "status": "clean"},
                      {"id": "b", "status": "approved_change"},
                      {"id": "c", "status": "unknown_missing_observation"},
                      {"id": "d", "status": "invalid_initial_control"}],
                  "risk_flags": [], "limitations": []}
        summary = summarize("sample.json", report, "../sample.json", "javascript:alert(1)")
        self.assertEqual(summary["findings"], 2)
        self.assertEqual(summary["invalid"], 1)
        self.assertEqual([row["group"] for row in summary["cases"]],
                         ["clean", "review", "review", "invalid"])
        page = render_dashboard([summary])
        self.assertIn("Open complete JSON Passport", page)
        self.assertNotIn("javascript:alert", page)
        self.assertIn("Invalid initial state", page)
        self.assertIn("Original identifier", page)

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
            detailed = Path(folder) / "complete.html"
            detailed.write_text("<!doctype html><title>Detailed</title>", encoding="utf-8")
            linked = Path(folder) / "linked.html"
            with_detail = [sys.executable, "-B", "-m", "veridicta", "dashboard", str(REFUND),
                           "--html", str(linked), "--detail", str(REFUND), str(detailed)]
            self.assertEqual(subprocess.run(with_detail, cwd=ROOT, capture_output=True).returncode, 0)
            self.assertIn("Open detailed HTML Passport", linked.read_text(encoding="utf-8"))
            invalid = [*with_detail[:-1], str(Path(folder) / "missing.html")]
            invalid[invalid.index("--html") + 1] = str(Path(folder) / "invalid.html")
            self.assertEqual(subprocess.run(invalid, cwd=ROOT, capture_output=True).returncode, 2)


if __name__ == "__main__":
    unittest.main()
