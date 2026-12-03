"""Synthetic Phase 1 feasibility probe. Never loads or executes user code."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
OPERATORS = {
    "eq": lambda actual, value: actual == value,
    "gte": lambda actual, value: actual >= value,
    "gt": lambda actual, value: actual > value,
    "lt": lambda actual, value: actual < value,
    "lte": lambda actual, value: actual <= value,
}


def load_contract(name):
    path = ROOT / "contracts" / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def validate_contract(contract):
    fields = contract["fields"]
    if not fields or set(fields.values()) - {"int", "bool"}:
        raise ValueError("unsupported field type")
    rule_ids = [rule["id"] for rule in contract["rules"]]
    case_ids = [case["id"] for case in contract["cases"]]
    if len(rule_ids) != len(set(rule_ids)) or len(case_ids) != len(set(case_ids)):
        raise ValueError("rule and case IDs must be unique")
    if not contract["rules"] or contract["rules"][-1]["when"] != []:
        raise ValueError("the final rule must be an explicit fallback")
    for rule in contract["rules"]:
        if rule["outcome"] is None:
            raise ValueError(f"rule {rule['id']} has an unresolved outcome")
        for condition in rule["when"]:
            if condition["field"] not in fields or condition["op"] not in OPERATORS:
                raise ValueError("unknown field or operator")
            kind = fields[condition["field"]]
            if ("value" in condition) == ("value_field" in condition):
                raise ValueError("condition needs exactly one comparison value")
            if "value_field" in condition:
                if fields.get(condition["value_field"]) != kind:
                    raise ValueError("comparison field has invalid type")
            elif type(condition["value"]) is not (int if kind == "int" else bool):
                raise ValueError("condition value has invalid type")
            if kind == "bool" and condition["op"] != "eq":
                raise ValueError("only equality is supported for booleans")
    for case in contract["cases"]:
        if set(case["input"]) != set(fields):
            raise ValueError(f"case {case['id']} has missing or extra fields")
        for field, kind in fields.items():
            actual_type = type(case["input"][field])
            if (kind == "int" and actual_type is not int) or (
                kind == "bool" and actual_type is not bool
            ):
                raise ValueError(f"case {case['id']} has invalid type for {field}")


def expected_for(contract, values):
    for rule in contract["rules"]:
        if all(
            OPERATORS[condition["op"]](
                values[condition["field"]],
                values[condition["value_field"]]
                if "value_field" in condition
                else condition["value"],
            )
            for condition in rule["when"]
        ):
            return rule["id"], rule["outcome"]
    raise ValueError("no rule matched")


def discount_correct(subtotal_cents, vip):
    if subtotal_cents < 0:
        return -1
    if vip and subtotal_cents >= 10000:
        return 20
    if subtotal_cents >= 10000:
        return 10
    return 0


def discount_seeded_defect(subtotal_cents, vip):
    if subtotal_cents < 0:
        return -1
    if vip and subtotal_cents > 10000:
        return 20
    if subtotal_cents > 10000:
        return 10
    return 0


def refund_correct(days, receipt, damaged):
    if days < 0:
        return "invalid"
    if damaged:
        return "review"
    if days <= 30 and receipt:
        return "approve"
    return "deny"


def refund_seeded_defect(days, receipt, damaged):
    if days < 0:
        return "invalid"
    if damaged:
        return "review"
    if days <= 30:
        return "approve"
    return "deny"


IMPLEMENTATIONS = {
    "discount": (discount_correct, discount_seeded_defect),
    "refund": (refund_correct, refund_seeded_defect),
}


def run_probe(contract, implementation):
    validate_contract(contract)
    failures = []
    for case in contract["cases"]:
        rule_id, expected = expected_for(contract, case["input"])
        observed = implementation(**case["input"])
        if observed != expected:
            failures.append(
                {
                    "case_id": case["id"],
                    "rule_id": rule_id,
                    "input": case["input"],
                    "expected": expected,
                    "observed": observed,
                }
            )
    return {"contract": contract["id"], "cases": len(contract["cases"]), "failures": failures}


def main():
    for name, pair in IMPLEMENTATIONS.items():
        contract = load_contract(name)
        for label, implementation in zip(("correct", "seeded_defect"), pair):
            report = {"variant": label, **run_probe(contract, implementation)}
            print(json.dumps(report, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
