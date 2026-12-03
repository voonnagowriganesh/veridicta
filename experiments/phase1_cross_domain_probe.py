"""Check the existing contract evaluator on a synthetic HR leave decision."""

import json

from phase1_contract_probe import load_contract, run_probe


def leave_correct(requested_days, balance_days, manager_approved):
    if requested_days < 0 or balance_days < 0:
        return "invalid"
    if requested_days > balance_days:
        return "deny"
    if not manager_approved:
        return "deny"
    return "approve"


def leave_seeded_defect(requested_days, balance_days, manager_approved):
    if requested_days < 0 or balance_days < 0:
        return "invalid"
    if not manager_approved:
        return "deny"
    return "approve"


if __name__ == "__main__":
    contract = load_contract("leave")
    for label, implementation in (
        ("correct", leave_correct),
        ("seeded_defect", leave_seeded_defect),
    ):
        report = {"variant": label, **run_probe(contract, implementation)}
        print(json.dumps(report, sort_keys=True, separators=(",", ":")))
