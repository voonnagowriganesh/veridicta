import unittest

from phase1_contract_probe import load_contract, run_probe
from phase1_cross_domain_probe import leave_correct, leave_seeded_defect


class CrossDomainProbeTest(unittest.TestCase):
    def test_existing_evaluator_handles_leave_decision(self):
        contract = load_contract("leave")
        self.assertEqual(run_probe(contract, leave_correct)["failures"], [])
        failures = run_probe(contract, leave_seeded_defect)["failures"]
        self.assertEqual(len(failures), 1)
        self.assertEqual(failures[0]["rule_id"], "L-OVER-BALANCE")


if __name__ == "__main__":
    unittest.main()
