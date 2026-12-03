import unittest

from phase1_contract_probe import (
    IMPLEMENTATIONS,
    load_contract,
    run_probe,
    validate_contract,
)


class ContractProbeTest(unittest.TestCase):
    def test_known_controls_and_replay(self):
        for name, (correct, defect) in IMPLEMENTATIONS.items():
            with self.subTest(contract=name):
                contract = load_contract(name)
                self.assertEqual(run_probe(contract, correct)["failures"], [])
                first = run_probe(contract, defect)
                self.assertEqual(first, run_probe(contract, defect))
                self.assertTrue(first["failures"])
                for failure in first["failures"]:
                    self.assertIn(failure["rule_id"], {r["id"] for r in contract["rules"]})
                    self.assertEqual(defect(**failure["input"]), failure["observed"])

    def test_invalid_case_type_is_rejected(self):
        contract = load_contract("discount")
        contract["cases"][0]["input"]["subtotal_cents"] = True
        with self.assertRaises(ValueError):
            validate_contract(contract)

    def test_unresolved_outcome_is_rejected(self):
        contract = load_contract("refund")
        contract["rules"][0]["outcome"] = None
        with self.assertRaises(ValueError):
            validate_contract(contract)

    def test_condition_type_is_rejected(self):
        contract = load_contract("discount")
        contract["rules"][0]["when"][0]["value"] = False
        with self.assertRaises(ValueError):
            validate_contract(contract)


if __name__ == "__main__":
    unittest.main()
