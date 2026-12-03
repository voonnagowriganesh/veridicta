import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"


class RecordedVerificationTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", "-m", "veridicta", *map(str, args)],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
        )

    def test_recorded_discrepancy_and_fix(self):
        contract = EXAMPLES / "leave-contract.json"
        observations = EXAMPLES / "leave-observations.json"
        self.assertEqual(self.run_cli("validate", contract).returncode, 0)
        result = self.run_cli("verify", contract, observations)
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["discrepancies"], 1)
        self.assertEqual(report["results"][1]["clause_id"], "L-OVER-BALANCE")
        self.assertEqual(report["results"][1]["expected"], "deny")
        self.assertEqual(result.stdout, self.run_cli("verify", contract, observations).stdout)
        fixed = json.loads(observations.read_text(encoding="utf-8"))
        fixed[1]["observed"] = "deny"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixed.json"
            path.write_text(json.dumps(fixed), encoding="utf-8")
            self.assertEqual(self.run_cli("verify", contract, path).returncode, 0)

    def test_invalid_contracts_are_rejected(self):
        original = json.loads((EXAMPLES / "leave-contract.json").read_text(encoding="utf-8"))
        missing_approval = copy.deepcopy(original)
        del missing_approval["approval"]
        stale_approval = {**original, "version": "2"}
        unresolved = {**original, "unresolved": ["Approval limit is unclear"]}
        duplicate = {**original, "rules": [original["rules"][0], *original["rules"]]}
        invalid_operator = copy.deepcopy(original)
        invalid_operator["rules"][0]["when"][0]["op"] = "contains"
        unresolved_outcome = copy.deepcopy(original)
        unresolved_outcome["rules"][0]["outcome"] = None
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "contract.json"
            for contract in (missing_approval, stale_approval, unresolved, duplicate,
                             invalid_operator, unresolved_outcome):
                with self.subTest(contract=contract):
                    path.write_text(json.dumps(contract), encoding="utf-8")
                    result = self.run_cli("verify", path, EXAMPLES / "leave-observations.json")
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")

    def test_boolean_cannot_be_used_as_integer(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "observations.json"
            path.write_text(json.dumps([{
                "id": "wrong-type",
                "input": {"requested_days": True, "balance_days": 5},
                "observed": "approve",
            }]), encoding="utf-8")
            result = self.run_cli("verify", EXAMPLES / "leave-contract.json", path)
            self.assertEqual(result.returncode, 2)
            self.assertIn("wrong type", result.stderr)

    def test_generation_is_repeatable_and_reports_missed_clauses(self):
        path = EXAMPLES / "discount-contract.json"
        first = self.run_cli("generate", path)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, self.run_cli("generate", path).stdout)
        report = json.loads(first.stdout)
        self.assertEqual(report["clauses_without_scenarios"], [])
        self.assertEqual(len(report["invalid_inputs"]), 2)
        boundaries = {row["input"]["subtotal_cents"] for row in report["scenarios"]}
        self.assertTrue({9999, 10000, 10001}.issubset(boundaries))

        contract = json.loads(path.read_text())
        shadowed = copy.deepcopy(contract["rules"][0])
        shadowed["id"] = "D-SHADOWED"
        contract["rules"].insert(1, shadowed)
        with tempfile.TemporaryDirectory() as directory:
            shadowed_path = Path(directory) / "shadowed.json"
            shadowed_path.write_text(json.dumps(contract), encoding="utf-8")
            result = self.run_cli("generate", shadowed_path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["clauses_without_scenarios"], ["D-SHADOWED"])

    def test_trust_is_required_before_loading_target(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "target.py"
            marker = Path(directory) / "loaded.txt"
            target.write_text(
                f"from pathlib import Path\nPath({str(marker)!r}).touch()\n",
                encoding="utf-8",
            )
            contract_path = EXAMPLES / "leave-contract.json"
            result = self.run_cli("run", contract_path, target, "target")
            self.assertEqual(result.returncode, 2)
            self.assertFalse(marker.exists())

            contract = json.loads(contract_path.read_text(encoding="utf-8"))
            contract["approval"]["status"] = "draft"
            draft = Path(directory) / "draft.json"
            draft.write_text(json.dumps(contract), encoding="utf-8")
            result = self.run_cli("run", draft, target, "target", "--trust-local-code")
            self.assertEqual(result.returncode, 2)
            self.assertFalse(marker.exists())

    def test_trusted_controls_and_replay_for_two_domains(self):
        for domain, defective_count in (("leave", 1), ("discount", 2)):
            with self.subTest(domain=domain):
                contract = EXAMPLES / f"{domain}-contract.json"
                target = EXAMPLES / "trusted_targets.py"
                run = ("run", contract, target)
                defective = self.run_cli(*run, f"{domain}_defect", "--trust-local-code")
                self.assertEqual(defective.returncode, 1, defective.stderr)
                self.assertIn("user permissions", defective.stderr)
                self.assertEqual(defective.stdout,
                                 self.run_cli(*run, f"{domain}_defect", "--trust-local-code").stdout)
                report = json.loads(defective.stdout)
                self.assertEqual(report["discrepancies"], defective_count)
                case = next(row for row in report["results"] if not row["match"])
                replayed = self.run_cli(*case["replay_args"][2:])
                self.assertEqual(replayed.returncode, 1, replayed.stderr)
                self.assertEqual(json.loads(replayed.stdout)["results"], [case])
                fixed = self.run_cli(*run, f"{domain}_correct", "--trust-local-code",
                                     "--case", case["id"])
                self.assertEqual(fixed.returncode, 0, fixed.stderr)
                self.assertEqual(json.loads(fixed.stdout)["results"][0]["id"], case["id"])
                correct = self.run_cli(*run, f"{domain}_correct", "--trust-local-code")
                self.assertEqual(correct.returncode, 0, correct.stderr)

    def test_release_archive_preserves_discrepancy_exit_and_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "veridicta.pyz"
            build = subprocess.run(
                [sys.executable, "-B", "scripts/build_release.py", str(archive)],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(build.returncode, 0, build.stderr)
            result = subprocess.run(
                [sys.executable, "-B", str(archive), "verify",
                 str(EXAMPLES / "leave-contract.json"), str(EXAMPLES / "leave-observations.json")],
                cwd=directory, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1, result.stderr)
            case = next(row for row in json.loads(result.stdout)["results"] if not row["match"])
            replay = subprocess.run(
                [sys.executable, "-B", *case["replay_args"]],
                cwd=directory, capture_output=True, text=True,
            )
            self.assertEqual(replay.returncode, 1, replay.stderr)
            self.assertEqual(json.loads(replay.stdout)["results"], [case])
