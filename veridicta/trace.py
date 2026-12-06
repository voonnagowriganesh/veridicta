"""Deterministic sequential sum-cap checks for recorded traces."""

from .contracts import require_keys, require_text


def validate_trace_contract(contract):
    require_keys(contract, ("schema_version", "kind", "id", "version", "approval",
                            "source", "unresolved", "maximum_cents"), "trace contract")
    if type(contract["schema_version"]) is not int or contract["schema_version"] != 1:
        raise ValueError("unsupported trace contract version")
    if contract["kind"] != "sequential_sum_cap":
        raise ValueError("unsupported trace contract kind")
    require_text(contract["id"], "trace contract ID")
    require_text(contract["version"], "trace contract version")
    if contract["unresolved"] != []:
        raise ValueError("trace contract must resolve all questions")
    require_keys(contract["approval"], ("status", "reviewer", "version"), "trace approval")
    if contract["approval"]["status"] != "approved" or contract["approval"]["version"] != contract["version"]:
        raise ValueError("trace approval must cover this version")
    require_text(contract["approval"]["reviewer"], "trace reviewer")
    require_keys(contract["source"], ("text", "locator"), "trace source")
    for value in contract["source"].values():
        require_text(value, "trace source value")
    if type(contract["maximum_cents"]) is not int or contract["maximum_cents"] < 0:
        raise ValueError("maximum_cents must be a nonnegative integer")


def verify_trace(contract, events):
    """Return the first failing prefix of one ordered, single-resource trace."""
    validate_trace_contract(contract)
    if not isinstance(events, list) or not events:
        raise ValueError("trace must contain at least one event")
    total = 0
    seen = set()
    findings = []
    for position, event in enumerate(events, 1):
        require_keys(event, ("id", "amount_cents", "approved"), "trace event")
        case_id = event["id"]
        require_text(case_id, "trace event ID")
        if case_id in seen:
            raise ValueError(f"duplicate trace event ID {case_id!r}")
        seen.add(case_id)
        if type(event["amount_cents"]) is not int or event["amount_cents"] <= 0:
            raise ValueError("trace amount must be a positive integer")
        if type(event["approved"]) is not bool:
            raise ValueError("trace approved must be a Boolean")
        before = total
        if event["approved"]:
            total += event["amount_cents"]
        if total > contract["maximum_cents"] and not findings:
            findings.append({"position": position, "event_id": case_id,
                             "total_before_cents": before, "total_after_cents": total,
                             "maximum_cents": contract["maximum_cents"],
                             "first_failing_prefix": events[:position],
                             "violation_cents": total - contract["maximum_cents"]})
    return {"contract_id": contract["id"], "contract_version": contract["version"],
            "source": contract["source"], "mode": "recorded_sequential_trace",
            "event_count": len(events), "checked_prefix_count": len(events) if not findings else findings[0]["position"],
            "verdict": "violation" if findings else "compliant", "findings": findings,
            "limitations": ["Only sequential order for one resource is checked.",
                            "This check cannot prove concurrent transaction safety or authenticate recorded events."]}
