"""Generate deterministic candidate scenarios from a validated contract."""

from itertools import product
from math import prod

from .verification import matching_rule


MAX_SCENARIOS = 10_000


def generate(contract):
    fields = contract["fields"]
    names = sorted(fields)
    integers = {name: {-1, 0, 1} for name in names if fields[name] == "int"}
    comparisons = []
    for rule in contract["rules"]:
        for condition in rule["when"]:
            field = condition["field"]
            if field not in integers:
                continue
            if "value_field" in condition:
                comparisons.append((field, condition["value_field"]))
            else:
                value = condition["value"]
                integers[field].update((value - 1, value, value + 1))

    # Shared integer probes give compared fields an equal value at each
    # relevant threshold and independent values just below and above it.
    for _ in integers:
        for left, right in comparisons:
            shared = integers[left] | integers[right]
            integers[left] = integers[right] = shared

    values = [sorted(integers[name]) if name in integers else [False, True] for name in names]
    if prod(map(len, values)) > MAX_SCENARIOS:
        raise ValueError(f"generated scenario grid exceeds {MAX_SCENARIOS} cases")

    scenarios = []
    reached = set()
    for number, combination in enumerate(product(*values), start=1):
        inputs = dict(zip(names, combination))
        rule = matching_rule(contract, inputs)
        reached.add(rule["id"])
        scenarios.append({
            "id": f"scenario-{number:04d}",
            "input": inputs,
            "clause_id": rule["id"],
            "expected": rule["outcome"],
        })

    invalid_inputs = []
    baseline = scenarios[0]["input"]
    for name in names:
        wrong_type = False if name in integers else 0
        invalid_inputs.append({
            "id": f"invalid-{name}",
            "input": {**baseline, name: wrong_type},
            "field": name,
            "expected": "input_validation_error",
        })

    return {
        "derivation": "Integer probes include -1, 0, 1 and each literal with its two neighbors. "
                      "Compared integer fields share probe values. Boolean probes use both values.",
        "scenarios": scenarios,
        "invalid_inputs": invalid_inputs,
        "clauses_without_scenarios": [rule["id"] for rule in contract["rules"] if rule["id"] not in reached],
    }
