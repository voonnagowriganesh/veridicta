"""Integration controls for the recorded Software Change Passport path."""

import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from veridicta.intake import intake_requirements
from veridicta.source_link import link_requirements


ROOT = Path(__file__).resolve().parent.parent


def row(case, days, observed):
    return {"id": case, "input": {"requested_days": days, "balance_days": 5},
            "observed": observed}


class ChangeAssessmentTest(unittest.TestCase):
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
        (self.repo / "rule.py").write_text("base\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "base")
        self.base_ref = self.git("rev-parse", "HEAD")
        self.git("mv", "rule.py", "renamed.py")
        (self.repo / "unmapped.txt").write_text("new\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "candidate")
        self.candidate_ref = self.git("rev-parse", "HEAD")

        base = json.loads((ROOT / "examples/leave-contract.json").read_text(encoding="utf-8"))
        changed = copy.deepcopy(base)
        changed["version"] = "2"
        changed["approval"]["version"] = "2"
        changed["rules"][2]["when"][0] = {"field": "requested_days", "op": "gte",
                                              "value_field": "balance_days"}
        changed["rules"][2]["source"]["text"] = "Deny at balance <script>alert(1)</script>"
        self.write("base-contract.json", base)
        self.write("candidate-contract.json", changed)
        self.write("base-observations.json", [row("clean", 1, "approve"),
                                              row("preexisting", 6, "approve"),
                                              row("approved-change", 5, "approve"),
                                              row("new-regression", 2, "approve"),
                                              row("missing", 3, "approve")])
        self.write("candidate-observations.json", [row("clean", 1, "approve"),
                                                   row("preexisting", 6, "approve"),
                                                   row("approved-change", 5, "deny"),
                                                   row("new-regression", 2, "deny")])
        self.manifest = {"schema_version": 1, "id": "synthetic-change",
                         "base_ref": self.base_ref, "candidate_ref": self.candidate_ref,
                         "baseline": {"contract": "base-contract.json",
                                      "observations": "base-observations.json",
                                      "provenance": {"producer": "Synthetic fixture",
                                                     "declared_commit": self.base_ref,
                                                     "method": "manually recorded"}},
                         "candidate": {"contract": "candidate-contract.json",
                                       "observations": "candidate-observations.json",
                                       "provenance": {"producer": "Synthetic fixture",
                                                      "declared_commit": self.candidate_ref,
                                                      "method": "manually recorded"}},
                         "path_mappings": [{"path": "rule.py", "requirement": "REQ-001",
                                            "reviewer": "Fixture reviewer"}],
                         "suggestions": [],
                         "approved_changes": [{"id": "approved-change",
                                               "baseline_expected": "approve",
                                               "candidate_expected": "deny",
                                               "reviewer": "Fixture reviewer",
                                               "reason": "Synthetic policy revision"}]}
        self.write("manifest.json", self.manifest)

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True,
                              capture_output=True, text=True).stdout.strip()

    def write(self, name, value):
        (self.data / name).write_text(json.dumps(value), encoding="utf-8")

    def cli(self, *extra):
        return subprocess.run([sys.executable, "-B", "-m", "veridicta", "assess",
                               str(self.data / "manifest.json"), "--repo", str(self.repo), *extra],
                              cwd=ROOT, capture_output=True, text=True, encoding="utf-8")

    def test_passport_classifies_and_escapes_review(self):
        html = self.data / "passport.html"
        result = self.cli("--html", str(html))
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual({row["id"]: row["status"] for row in report["cases"]}, {
            "clean": "clean", "preexisting": "preexisting_violation_persists",
            "approved-change": "approved_change", "new-regression": "new_regression",
            "missing": "unknown_missing_observation",
        })
        self.assertEqual(report["git"]["changes"][0]["mapping_status"], "reviewer_attested")
        self.assertEqual(report["git"]["changes"][0]["old_path"], "rule.py")
        self.assertIn("unverified_change_scope", report["risk_flags"])
        self.assertNotIn(str(self.root), result.stdout)
        self.assertEqual(result.stdout, self.cli("--html", str(html)).stdout)
        markup = html.read_text(encoding="utf-8")
        self.assertIn("&lt;script&gt;", markup)
        self.assertNotIn("<script>alert(1)</script>", markup)

    def test_approved_source_link_joins_git_passport_without_changing_verdict(self):
        contract_path = self.data / "candidate-contract.json"
        contract = json.loads(contract_path.read_text(encoding="utf-8"))
        source = contract["rules"][2]["source"]["text"].encode("utf-8")
        source_path = self.data / "policy.md"
        source_path.write_bytes(source)
        draft = intake_requirements(source, "synthetic policy")
        clause_id = contract["rules"][2]["id"]
        mapping = [{"clause_id": clause_id, "span_id": "span-1",
                    "reviewer": "Fixture reviewer", "reason": "Synthetic mapping <check>"}]
        link = link_requirements(source, draft, contract, mapping)
        link["contract_sha256"] = hashlib.sha256(contract_path.read_bytes()).hexdigest()
        self.write("link.json", link)
        html = self.data / "linked.html"
        result = self.cli("--source-link", str(self.data / "link.json"), "--html", str(html))
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["source_link"]["links"][0]["clause_id"], clause_id)
        self.assertEqual(report["counts"], json.loads(self.cli().stdout)["counts"])
        self.assertIn("Synthetic mapping &lt;check&gt;", html.read_text(encoding="utf-8"))
        link["contract_sha256"] = "0" * 64
        self.write("link.json", link)
        self.assertEqual(self.cli("--source-link", str(self.data / "link.json")).returncode, 2)

    def test_expected_change_requires_matching_attestation(self):
        self.manifest["approved_changes"] = []
        self.write("manifest.json", self.manifest)
        result = self.cli()
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(next(r for r in report["cases"] if r["id"] == "approved-change")
                         ["status"], "unapproved_expected_change")
        self.manifest["approved_changes"] = [{"id": "approved-change",
                                               "baseline_expected": "deny",
                                               "candidate_expected": "deny",
                                               "reviewer": "Fixture reviewer", "reason": "wrong baseline"}]
        self.write("manifest.json", self.manifest)
        self.assertEqual(next(r for r in json.loads(self.cli().stdout)["cases"]
                              if r["id"] == "approved-change")["status"],
                         "unapproved_expected_change")

    def test_path_escape_and_bad_ref_rejected(self):
        self.manifest["baseline"]["contract"] = "../outside.json"
        self.write("manifest.json", self.manifest)
        self.assertEqual(self.cli().returncode, 2)
        self.manifest["baseline"]["contract"] = "base-contract.json"
        self.manifest["base_ref"] = "--exec=unsafe"
        self.write("manifest.json", self.manifest)
        self.assertEqual(self.cli().returncode, 2)

    def test_declared_recording_revision_mismatch_is_visible(self):
        self.manifest["candidate"]["provenance"]["declared_commit"] = self.base_ref
        self.write("manifest.json", self.manifest)
        report = json.loads(self.cli().stdout)
        self.assertIn("candidate_provenance_revision_mismatch", report["risk_flags"])

    def test_discount_domain_reuses_change_assessment(self):
        base = json.loads((ROOT / "examples/discount-contract.json").read_text(encoding="utf-8"))
        candidate = copy.deepcopy(base)
        candidate["version"] = "2"
        candidate["approval"]["version"] = "2"
        candidate["rules"][2]["when"][0]["value"] = 12000
        self.write("base-contract.json", base)
        self.write("candidate-contract.json", candidate)

        def discount(case, subtotal, vip, observed):
            return {"id": case, "input": {"subtotal_cents": subtotal, "vip": vip},
                    "observed": observed}

        self.write("base-observations.json", [
            discount("approved-change", 11000, False, 10),
            discount("new-regression", 10000, True, 20),
            discount("clean", 5000, False, 0)])
        self.write("candidate-observations.json", [
            discount("approved-change", 11000, False, 0),
            discount("new-regression", 10000, True, 10),
            discount("clean", 5000, False, 0)])
        self.manifest["approved_changes"] = [{"id": "approved-change",
                                               "baseline_expected": 10,
                                               "candidate_expected": 0,
                                               "reviewer": "Fixture reviewer",
                                               "reason": "Synthetic threshold revision"}]
        self.write("manifest.json", self.manifest)
        result = self.cli()
        self.assertEqual(result.returncode, 1, result.stderr)
        statuses = {row["id"]: row["status"] for row in json.loads(result.stdout)["cases"]}
        self.assertEqual(statuses, {"approved-change": "approved_change",
                                    "new-regression": "new_regression", "clean": "clean"})

    def test_fix_check_pins_identity_and_catches_related_regression(self):
        (self.repo / "renamed.py").write_text("fixed\n", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-qm", "fixed")
        fixed_ref = self.git("rev-parse", "HEAD")
        fixed_rows = json.loads((self.data / "candidate-observations.json").read_text())
        next(row for row in fixed_rows if row["id"] == "new-regression")["observed"] = "approve"
        self.write("fixed-observations.json", fixed_rows)
        fixed_manifest = copy.deepcopy(self.manifest)
        fixed_manifest["candidate_ref"] = fixed_ref
        fixed_manifest["candidate"]["observations"] = "fixed-observations.json"
        fixed_manifest["candidate"]["provenance"]["declared_commit"] = fixed_ref
        fixed_manifest["path_mappings"].append({"path": "unmapped.txt",
                                                 "requirement": "REQ-002",
                                                 "reviewer": "Fixture reviewer"})
        fixed_manifest["path_mappings"].append({"path": "renamed.py",
                                                 "requirement": "REQ-001",
                                                 "reviewer": "Fixture reviewer"})
        self.write("fixed-manifest.json", fixed_manifest)

        def check():
            return subprocess.run([sys.executable, "-B", "-m", "veridicta", "assess-fix",
                                   str(self.data / "manifest.json"),
                                   str(self.data / "fixed-manifest.json"), "--repo", str(self.repo)],
                                  cwd=ROOT, capture_output=True, text=True, encoding="utf-8")

        result = check()
        self.assertEqual(result.returncode, 0, result.stdout or result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["fix_check"], "passed_recorded_controls")
        self.assertTrue(next(row for row in report["case_outcomes"]
                             if row["id"] == "new-regression")["resolved"])
        self.assertEqual(next(row for row in report["case_outcomes"]
                              if row["id"] == "preexisting")["fixed_status"],
                         "preexisting_violation_persists")
        fixed_manifest["candidate"]["provenance"]["declared_commit"] = "0" * 40
        self.write("fixed-manifest.json", fixed_manifest)
        suspect = check()
        self.assertEqual(suspect.returncode, 1)
        self.assertEqual(json.loads(suspect.stdout)["fix_check"], "needs_review")
        self.assertEqual(json.loads(suspect.stdout)["fixed_identity_or_scope_flags"],
                         ["candidate_provenance_revision_mismatch"])
        fixed_manifest["candidate"]["provenance"]["declared_commit"] = fixed_ref
        self.write("fixed-manifest.json", fixed_manifest)
        fixed_rows[0]["observed"] = "deny"
        self.write("fixed-observations.json", fixed_rows)
        broken = check()
        self.assertEqual(broken.returncode, 1)
        self.assertEqual(json.loads(broken.stdout)["new_failures"], ["clean"])
        fixed_manifest["baseline"]["contract"] = "candidate-contract.json"
        self.write("fixed-manifest.json", fixed_manifest)
        self.assertEqual(check().returncode, 2)


if __name__ == "__main__":
    unittest.main()
