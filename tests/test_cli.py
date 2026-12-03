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
