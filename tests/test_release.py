"""Byte reproducibility and standalone zipapp release control."""

from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent.parent


class ReleaseTest(unittest.TestCase):
    def test_two_builds_match_and_run_outside_source_tree(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            first, second = folder / "first.pyz", folder / "second.pyz"
            for target in (first, second):
                subprocess.run([sys.executable, "-B", str(ROOT / "scripts/build_release.py"),
                                str(target)], check=True, cwd=folder, capture_output=True)
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with ZipFile(first) as archive:
                self.assertIn("LICENSE", archive.namelist())
                self.assertIn("veridicta/trace_change.py", archive.namelist())
                self.assertFalse(any("__pycache__" in name for name in archive.namelist()))
            version = subprocess.run([sys.executable, "-I", "-B", str(first), "--version"],
                                     cwd=folder, capture_output=True, text=True)
            self.assertEqual(version.returncode, 0, version.stderr)
            self.assertEqual(version.stdout.strip(), "veridicta 0.1.0rc2")

    def test_windows_bundle_is_repeatable_and_runs_recorded_review(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            bundles = [folder / name / "veridicta-0.1.0rc2-windows.zip"
                       for name in ("a", "b")]
            for target in bundles:
                subprocess.run([sys.executable, "-B", str(ROOT / "scripts/build_release_bundle.py"),
                                str(target)], check=True, cwd=folder, capture_output=True)
            self.assertEqual(bundles[0].read_bytes(), bundles[1].read_bytes())
            extracted = folder / "fresh"
            extracted.mkdir()
            with ZipFile(bundles[0]) as archive:
                self.assertIn("QUICKSTART.md", archive.namelist())
                self.assertIn("examples/promo002-contract.json", archive.namelist())
                checks = archive.read("SHA256SUMS.txt").decode("ascii").splitlines()
                for line in checks:
                    digest, name = line.split("  ", 1)
                    self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(), digest)
                archive.extractall(extracted)
            app = extracted / "veridicta-0.1.0rc2.pyz"
            command = [sys.executable, "-I", "-B", str(app), "assess-refund-sequence-fix",
                       "examples/promo002-contract.json", "examples/promo002-baseline.json",
                       "examples/promo002-candidate.json", "examples/promo002-fixed.json",
                       "--html", "review.html", "--json", "passport.json"]
            reviewed = subprocess.run(command, cwd=extracted, capture_output=True, text=True)
            self.assertEqual(reviewed.returncode, 0, reviewed.stderr)
            self.assertIn("seeded_regression_fixed", (extracted / "review.html").read_text(encoding="utf-8"))
            self.assertIn("veridicta-0.1.0rc2.pyz", (extracted / "review.html").read_text(encoding="utf-8"))
            self.assertEqual(json.loads((extracted / "passport.json").read_text(encoding="utf-8"))["fix_check"],
                             "passed_recorded_controls")
            replay = subprocess.run([sys.executable, "-I", "-B", str(app),
                                     "verify-refund-sequence", "examples/promo002-contract.json",
                                     "examples/promo002-candidate.json", "--case", "one_cent_cap"],
                                    cwd=extracted, capture_output=True, text=True)
            self.assertEqual(replay.returncode, 1, replay.stderr)


if __name__ == "__main__":
    unittest.main()
