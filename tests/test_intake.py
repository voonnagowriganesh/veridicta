"""Requirement intake preserves evidence and cannot grant contract authority."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from veridicta.intake import intake_requirements


ROOT = Path(__file__).resolve().parent.parent


class IntakeTest(unittest.TestCase):
    def test_source_spans_and_heuristic_ambiguity(self):
        raw = b"Refund shall not exceed paid.\n\nItems may be refunded later.\n"
        result = intake_requirements(raw, "public policy paragraph")
        self.assertEqual(result["source_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(result["status"], "unapproved_nonexecutable_draft")
        self.assertEqual([(r["start_line"], r["end_line"]) for r in result["candidates"]],
                         [(1, 1), (3, 3)])
        self.assertEqual(result["candidates"][1]["ambiguity_markers"], ["may"])
        self.assertEqual(result["candidates"][0]["ambiguity_markers"], [])

    def test_cli_writes_draft_and_preserves_source(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / "policy.txt", Path(folder) / "draft.json"
            source.write_text("Refunds should be timely.\n", encoding="utf-8")
            cmd = [sys.executable, "-B", "-m", "veridicta", "intake-requirements",
                   str(source), "--locator", "public doc", "--json", str(output)]
            result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(output.read_text())["candidates"][0]["ambiguity_markers"],
                             ["should"])
            self.assertEqual(source.read_text(encoding="utf-8"), "Refunds should be timely.\n")
            self.assertEqual(subprocess.run(cmd, cwd=ROOT, capture_output=True).returncode, 2)

    def test_rejects_binary_empty_and_oversize_sources(self):
        for raw in (b"", b"\xff", b"a\x00b", b" " * 5, b"a" * (256 * 1024 + 1)):
            with self.assertRaises(ValueError):
                intake_requirements(raw, "public doc")


if __name__ == "__main__":
    unittest.main()
