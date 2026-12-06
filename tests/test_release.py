"""Byte reproducibility and standalone zipapp release control."""

from pathlib import Path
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
            self.assertEqual(version.stdout.strip(), "veridicta 0.1.0rc1")


if __name__ == "__main__":
    unittest.main()
