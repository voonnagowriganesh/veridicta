"""Validation for versioned contracts and local reviewer attestations."""

import operator


OPERATORS = {
    "eq": operator.eq,
    "gt": operator.gt,
    "gte": operator.ge,
    "lt": operator.lt,
    "lte": operator.le,
}
OUTCOME_TYPES = (int, bool, str)
FIELD_TYPES = {"int": int, "bool": bool}


def require_keys(value, keys, label):
    if not isinstance(value, dict) or value.keys() != set(keys):
        raise ValueError(f"{label} must contain exactly: {', '.join(keys)}")


def require_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")


def validate_contract(contract):
    require_keys(contract, (
        "schema_version", "id", "version", "approval", "assumptions",
        "unresolved", "rule_order", "fields", "rules",
    ), "contract")
    if type(contract["schema_version"]) is not int or contract["schema_version"] != 1:
        raise ValueError("unsupported contract schema version")
    require_text(contract["id"], "contract id")
    require_text(contract["version"], "contract version")
    if contract["unresolved"] != []:
        raise ValueError("contract must have an empty unresolved list before verification")
    assumptions = contract["assumptions"]
    if not isinstance(assumptions, list):
        raise ValueError("assumptions must be a list")
    for assumption in assumptions:
        require_text(assumption, "assumption")
    if contract["rule_order"] != "first_match":
        raise ValueError("contract must explicitly select first_match rule order")

    approval = contract["approval"]
    require_keys(approval, ("status", "reviewer", "version"), "approval")
    if approval["status"] != "approved" or approval["version"] != contract["version"]:
        raise ValueError("approval must explicitly cover this contract version")
    require_text(approval["reviewer"], "approval reviewer")

    fields = contract["fields"]
    if not isinstance(fields, dict) or not fields:
        raise ValueError("fields must be a nonempty object")
    for name, kind in fields.items():
        require_text(name, "field name")
        if not isinstance(kind, str) or kind not in FIELD_TYPES:
            raise ValueError(f"unsupported type for field {name!r}")

    rules = contract["rules"]
    if not isinstance(rules, list) or not rules:
        raise ValueError("rules must be a nonempty list")
    seen = set()
    for index, rule in enumerate(rules):
        require_keys(rule, ("id", "source", "when", "outcome"), "rule")
        clause = rule["id"]
        require_text(clause, "clause id")
        if clause in seen:
            raise ValueError(f"duplicate clause id {clause!r}")
        seen.add(clause)
        require_keys(rule["source"], ("text", "locator"), f"{clause} source")
        require_text(rule["source"]["text"], f"{clause} source text")
        require_text(rule["source"]["locator"], f"{clause} source locator")
        if type(rule["outcome"]) not in OUTCOME_TYPES:
            raise ValueError(f"{clause} has an unresolved or unsupported outcome")
        conditions = rule["when"]
        if not isinstance(conditions, list) or bool(conditions) == (index == len(rules) - 1):
            raise ValueError("only the final rule must have an empty when list")
        for condition in conditions:
            validate_condition(condition, fields, clause)


def validate_condition(condition, fields, clause):
    if not isinstance(condition, dict):
        raise ValueError(f"{clause} condition must be an object")
    operand = "value_field" if "value_field" in condition else "value"
    require_keys(condition, ("field", "op", operand), f"{clause} condition")
    field, op = condition["field"], condition["op"]
    if not isinstance(field, str) or field not in fields:
        raise ValueError(f"{clause} references an unknown field")
    if not isinstance(op, str) or op not in OPERATORS:
        raise ValueError(f"{clause} uses an unsupported operator")
    kind = fields[field]
    if kind == "bool" and op != "eq":
        raise ValueError(f"{clause} uses an ordering operator on a boolean")
    if operand == "value_field":
        other = condition[operand]
        if not isinstance(other, str) or fields.get(other) != kind:
            raise ValueError(f"{clause} comparison field must have the same type")
    elif type(condition["value"]) is not FIELD_TYPES[kind]:
        raise ValueError(f"{clause} comparison value has the wrong type")
