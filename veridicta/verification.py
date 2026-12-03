"""Evaluate recorded observations against validated contracts."""

from .contracts import FIELD_TYPES, OPERATORS, OUTCOME_TYPES, require_keys, require_text


def condition_matches(condition, inputs):
    right = inputs[condition["value_field"]] if "value_field" in condition else condition["value"]
    return OPERATORS[condition["op"]](inputs[condition["field"]], right)


def matching_rule(contract, inputs):
    return next(
        rule for rule in contract["rules"]
        if all(condition_matches(condition, inputs) for condition in rule["when"])
    )


def validate_inputs(contract, inputs, case):
    require_keys(inputs, tuple(contract["fields"]), f"{case} input")
    for field, kind in contract["fields"].items():
        if type(inputs[field]) is not FIELD_TYPES[kind]:
            raise ValueError(f"{case} input field {field!r} has the wrong type")


def verify(contract, observations):
    if not isinstance(observations, list) or not observations:
        raise ValueError("observations must be a nonempty list")
    results = []
    seen = set()
    for row in observations:
        require_keys(row, ("id", "input", "observed"), "observation")
        case = row["id"]
        require_text(case, "observation id")
        if case in seen:
            raise ValueError(f"duplicate observation id {case!r}")
        seen.add(case)
        inputs = row["input"]
        validate_inputs(contract, inputs, case)
        observed = row["observed"]
        if type(observed) not in OUTCOME_TYPES:
            raise ValueError(f"{case} has an unsupported observed outcome")
        rule = matching_rule(contract, inputs)
        expected = rule["outcome"]
        results.append({
            **row,
            "clause_id": rule["id"],
            "source": rule["source"],
            "expected": expected,
            "match": type(observed) is type(expected) and observed == expected,
        })
    return results
