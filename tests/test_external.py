"""Controls for pinned external recordings and their trust boundary."""

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from veridicta.external import import_external
from veridicta.passport import render_external_html


ROOT = Path(__file__).resolve().parent.parent


class ExternalImportTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.contract = json.loads((ROOT / "examples/leave-contract.json").read_text(encoding="utf-8"))
        self.observations = [{"id": "clean", "input": {"requested_days": 1, "balance_days": 5},
                              "observed": "approve"},
                             {"id": "defect", "input": {"requested_days": 6, "balance_days": 5},
                              "observed": "approve"}]
        self.raw = [{"id": "clean", "input": self.observations[0]["input"],
                     "observed": "approve", "message": "<script>bad</script>"},
                    {"id": "defect", "input": self.observations[1]["input"],
                     "observed": "approve"}]
        self.manifest = {"schema_version": 1, "id": "fixture", "contract": None,
                         "observations": None, "raw_output": None, "adapter": None,
                         "provenance": {key: "fixture" for key in (
                             "project", "repository", "license", "release", "commit",
                             "artifact_sha256", "rule_source", "execution_command",
                             "environment", "approval_scope")}}
        self.write("contract", self.contract)
        self.write("observations", self.observations)
        self.write("raw_output", self.raw)
        adapter = self.root / "adapter.py"
        adapter.write_text("raise RuntimeError('must never execute')\n", encoding="utf-8")
        self.manifest["adapter"] = {"path": adapter.name,
                                    "sha256": hashlib.sha256(adapter.read_bytes()).hexdigest()}
        self.save_manifest()

    def write(self, key, value):
        path = self.root / f"{key}.json"
        path.write_text(json.dumps(value), encoding="utf-8")
        self.manifest[key] = {"path": path.name,
                              "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

    def save_manifest(self):
        (self.root / "manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")

    def run_import(self):
        return import_external(self.root / "manifest.json", self.root)

    def test_clean_violation_and_escaped_raw_evidence(self):
        report = self.run_import()
        self.assertEqual(report["counts"], {"compliant": 1, "violation": 1})
        self.assertEqual(report["provenance_status"], "declared_unverified")
        html = render_external_html(report)
        self.assertIn("&lt;script&gt;bad&lt;/script&gt;", html)
        self.assertNotIn("<script>bad</script>", html)

    def test_hash_path_and_raw_mapping_rejections(self):
        altered = copy.deepcopy(self.manifest)
        altered["raw_output"]["sha256"] = "0" * 64
        self.manifest = altered
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            self.run_import()
        self.manifest["raw_output"]["path"] = "../raw.json"
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "path"):
            self.run_import()
        self.write("raw_output", [{**self.raw[0], "observed": "deny"}, self.raw[1]])
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "raw outcome mismatch"):
            self.run_import()

    def test_invalid_input_is_not_a_boolean_verdict(self):
        self.raw.append({"id": "bad-syntax", "status": "invalid_input", "error": "lexer"})
        self.write("raw_output", self.raw)
        self.save_manifest()
        report = self.run_import()
        self.assertEqual(report["counts"], {"compliant": 1, "invalid_input": 1, "violation": 1})
        self.assertIsNone(next(row for row in report["cases"] if row["id"] == "bad-syntax")["verification"])
        self.observations.append({"id": "bad-syntax", "input": self.observations[0]["input"],
                                  "observed": "approve"})
        self.write("observations", self.observations)
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "status mismatch"):
            self.run_import()

    def test_duplicate_and_unmatched_cases_rejected(self):
        self.write("raw_output", [self.raw[0], self.raw[0], self.raw[1]])
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "duplicate external raw case"):
            self.run_import()
        self.write("raw_output", self.raw[:1])
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "unmatched external observation"):
            self.run_import()


if __name__ == "__main__":
    unittest.main()
