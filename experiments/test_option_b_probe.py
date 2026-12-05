"""Synthetic controls for RES-003 Gates 2, 3, 4, and 6."""

import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from option_b_probe import digest, fix_evidence, git_scope, paired_observations, refund_invariant


ROOT = Path(__file__).resolve().parent.parent


def observation(case, days, observed):
    return {"id": case, "input": {"requested_days": days, "balance_days": 5},
            "observed": observed}


class OptionBProbeTest(unittest.TestCase):
    def setUp(self):
        self.base = json.loads((ROOT / "examples/leave-contract.json").read_text(encoding="utf-8"))
        self.changed = copy.deepcopy(self.base)
        self.changed["version"] = "2"
        self.changed["approval"]["version"] = "2"
        self.changed["rules"][2]["when"][0] = {"field": "requested_days", "op": "gte",
                                                   "value_field": "balance_days"}
        self.changed["rules"][2]["source"]["text"] = "Deny requests at or above balance."

    def corpus(self):
        baseline = [observation("clean", 1, "approve"),
                    observation("preexisting", 6, "approve"),
                    observation("approved-change", 5, "approve"),
                    observation("new-regression", 2, "approve"),
                    observation("missing", 3, "approve")]
        candidate = [observation("clean", 1, "approve"),
                     observation("preexisting", 6, "approve"),
                     observation("approved-change", 5, "deny"),
                     observation("new-regression", 2, "deny")]
        return baseline, candidate

    def test_paired_classification_and_missing_case(self):
        baseline, candidate = self.corpus()
        report = paired_observations(self.base, self.changed, baseline, candidate)
        self.assertEqual({row["id"]: row["status"] for row in report["results"]}, {
            "clean": "clean", "preexisting": "preexisting_violation_persists",
            "approved-change": "approved_change", "new-regression": "new_regression",
            "missing": "unknown_missing_observation",
        })
        self.assertEqual(report, paired_observations(self.base, self.changed, baseline, candidate))
        candidate[0]["input"]["requested_days"] = 4
        self.assertEqual(paired_observations(self.base, self.changed, baseline, candidate)
                         ["results"][1]["status"], "unknown_input_changed")

    def test_sequential_invariant_clean_defect_and_invalid_trace(self):
        clean = [{"attempt": "first", "order": "synthetic-order", "amount_cents": 6000,
                  "approved": True},
                 {"attempt": "retry", "order": "synthetic-order", "amount_cents": 6000,
                  "approved": False}]
        self.assertEqual(refund_invariant(clean, 10000)["findings"], [])
        defective = copy.deepcopy(clean)
        defective[1]["approved"] = True
        finding = refund_invariant(defective, 10000)
        self.assertEqual(finding["findings"], [{"position": 2, "attempt": "retry",
                                                 "approved_total_cents": 12000,
                                                 "limit_cents": 10000}])
        self.assertEqual(finding, refund_invariant(defective, 10000))
        with self.assertRaises(ValueError):
            refund_invariant([clean[0], clean[0]], 10000)

    def test_fix_evidence_preserves_original_and_rejects_identity_change(self):
        baseline, candidate = self.corpus()
        original = paired_observations(self.base, self.changed, baseline, candidate)
        fixed_rows = copy.deepcopy(candidate)
        fixed_rows[3]["observed"] = "approve"
        fixed = paired_observations(self.base, self.changed, baseline, fixed_rows)
        evidence = fix_evidence(original, fixed, original, fixed)
        self.assertEqual(evidence["original_report_sha256"], digest(original))
        self.assertEqual(evidence["fixed_report_sha256"], digest(fixed))
        self.assertEqual(next(r for r in evidence["fixed_results"] if r["id"] == "new-regression")
                         ["status"], "clean")
        self.assertEqual(next(r for r in evidence["fixed_results"] if r["id"] == "preexisting")
                         ["status"], "preexisting_violation_persists")
        tampered = copy.deepcopy(fixed)
        tampered["baseline_contract_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            fix_evidence(original, tampered, original, fixed)
        with self.assertRaisesRegex(ValueError, "workload identity mismatch"):
            fix_evidence(original, fixed, original, original)

    def test_git_scope_rename_unmapped_and_dirty(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*args):
                return subprocess.run(["git", "-C", str(root), *args], check=True,
                                      capture_output=True, text=True).stdout.strip()

            git("init", "-q")
            git("config", "user.name", "Synthetic Fixture")
            git("config", "user.email", "fixture@example.invalid")
            (root / "rule.py").write_text("stable rule\n", encoding="utf-8")
            (root / "mapped.txt").write_text("first\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "base")
            base = git("rev-parse", "HEAD")
            git("mv", "rule.py", "renamed.py")
            (root / "mapped.txt").write_text("second\n", encoding="utf-8")
            (root / "hint.txt").write_text("suggested\n", encoding="utf-8")
            (root / "unmapped.txt").write_text("new\n", encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "candidate")
            candidate = git("rev-parse", "HEAD")
            (root / "local-only.txt").write_text("dirty\n", encoding="utf-8")
            report = git_scope(root, base, candidate, {"rule.py": "REQ-001",
                                                       "mapped.txt": "REQ-002"},
                               reviewed={"rule.py"}, suggestions={"hint.txt": "REQ-003"})
            self.assertTrue(report["dirty"])
            self.assertEqual(report["revisions"], {"base": base, "candidate": candidate})
            changes = {row["path"]: row for row in report["changes"]}
            self.assertEqual(changes["renamed.py"]["old"], "rule.py")
            self.assertEqual(changes["renamed.py"]["requirements"], ["REQ-001"])
            self.assertEqual(changes["renamed.py"]["mapping"], "reviewer_verified")
            self.assertEqual(changes["mapped.txt"]["mapping"], "declared_unverified")
            self.assertEqual(changes["hint.txt"]["mapping"], "heuristic_suggestion")
            self.assertEqual(changes["hint.txt"]["requirements"], [])
            self.assertEqual(changes["unmapped.txt"]["mapping"], "unmapped")


if __name__ == "__main__":
    unittest.main()
