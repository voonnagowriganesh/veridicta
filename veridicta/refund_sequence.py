"""Deterministic verification of approved sequential refund observations."""

from .contracts import require_keys, require_text


CLAUSES = ("PROMO2-REFUND-FORMULA", "PROMO2-NONNEGATIVE", "PROMO2-ITEM-LIMIT",
           "PROMO2-REMAINING-LIMIT", "PROMO2-STATE-UPDATE", "PROMO2-PAID-LIMIT")


def validate_refund_contract(contract):
    require_keys(contract, ("schema_version", "kind", "id", "version", "approval",
                            "sources", "scope", "clauses", "unresolved"), "refund sequence contract")
    if type(contract["schema_version"]) is not int or contract["schema_version"] != 1 or \
            contract["kind"] != "sequential_refund":
        raise ValueError("unsupported refund sequence contract")
    require_text(contract["id"], "contract id")
    require_text(contract["version"], "contract version")
    require_keys(contract["approval"], ("status", "reviewer", "version"), "approval")
    if contract["approval"]["status"] != "approved" or contract["approval"]["version"] != contract["version"]:
        raise ValueError("refund sequence contract version is not approved")
    require_text(contract["approval"]["reviewer"], "reviewer")
    if contract["unresolved"] != []:
        raise ValueError("refund sequence contract has unresolved questions")
    if contract["scope"] != "distinct_single_quantity_exact_cents":
        raise ValueError("unsupported refund sequence scope")
    if not isinstance(contract["sources"], list) or not contract["sources"]:
        raise ValueError("source authorities are required")
    for source in contract["sources"]:
        require_keys(source, ("authority", "locator", "text"), "source")
        for value in source.values():
            require_text(value, "source field")
    authorities = {source["authority"] for source in contract["sources"]}
    if not isinstance(contract["clauses"], list) or tuple(c["id"] for c in contract["clauses"]) != CLAUSES:
        raise ValueError("required refund clauses changed")
    for clause in contract["clauses"]:
        require_keys(clause, ("id", "text", "authority"), "refund clause")
        require_text(clause["text"], "clause text")
        require_text(clause["authority"], "clause authority")
        if clause["authority"] not in authorities:
            raise ValueError("refund clause has no cited authority")


def _money(value, label):
    if type(value) is not int:
        raise ValueError(f"{label} must be integer cents")
    return value


def verify_refund_sequence(contract, cases):
    """Return per-operation expected and observed values without executing a producer."""
    validate_refund_contract(contract)
    if not isinstance(cases, list) or not cases:
        raise ValueError("refund observations must be a nonempty list")
    results, seen_cases = [], set()
    coverage = {name: 0 for name in CLAUSES}
    for case in cases:
        require_keys(case, ("id", "total_paid_cents", "initial_refunded_cents", "operations"), "refund case")
        require_text(case["id"], "refund case id")
        if case["id"] in seen_cases:
            raise ValueError("duplicate refund case id")
        seen_cases.add(case["id"])
        paid = _money(case["total_paid_cents"], "total paid")
        prior = _money(case["initial_refunded_cents"], "initial refunded")
        row = {"id": case["id"], "total_paid_cents": paid, "initial_refunded_cents": prior,
               "operations": [], "status": "unknown_result", "first_violation": None,
               "last_compliant_total_cents": None,
               "expected_total_at_first_violation_cents": None,
               "final_expected_total_cents": None}
        if paid < 0 or prior < 0 or prior > paid:
            row["status"] = "invalid_initial_state"
            results.append(row)
            continue
        if not isinstance(case["operations"], list) or not case["operations"]:
            row["status"] = "unsupported_scenario"
            results.append(row)
            continue
        seen_items, seen_operations = set(), set()
        state = prior
        last_compliant_state = prior
        status = "compliant"
        for position, operation in enumerate(case["operations"], 1):
            if not isinstance(operation, dict) or set(operation) != {"id", "item_id", "quantity", "selected_net_cents", "observation"}:
                status = "violation_with_unknown_suffix" if row["first_violation"] else "unknown_result"
                break
            require_text(operation["id"], "operation id")
            require_text(operation["item_id"], "item id")
            if operation["id"] in seen_operations:
                raise ValueError("duplicate operation id")
            seen_operations.add(operation["id"])
            if type(operation["quantity"]) is not int or operation["quantity"] != 1 or \
                    operation["item_id"] in seen_items:
                status = "violation_with_unsupported_suffix" if row["first_violation"] else "unsupported_scenario"
                break
            seen_items.add(operation["item_id"])
            net = _money(operation["selected_net_cents"], "selected item net")
            if net < 0:
                status = "invalid_input"
                break
            remaining = paid - state
            expected_refund = min(net, max(0, remaining))
            expected_total = state + expected_refund
            observation = operation["observation"]
            if observation is None or not isinstance(observation, dict) or \
                    set(observation) != {"refund_cents", "new_refunded_total_cents"}:
                status = "violation_with_unknown_suffix" if row["first_violation"] else "unknown_result"
                break
            refund = _money(observation["refund_cents"], "observed refund")
            new_total = _money(observation["new_refunded_total_cents"], "observed total")
            checks = {
                "PROMO2-REFUND-FORMULA": refund == expected_refund,
                "PROMO2-NONNEGATIVE": refund >= 0,
                "PROMO2-ITEM-LIMIT": refund <= net,
                "PROMO2-REMAINING-LIMIT": refund <= remaining,
                "PROMO2-STATE-UPDATE": new_total == state + refund,
                "PROMO2-PAID-LIMIT": new_total <= paid,
            }
            for name in checks:
                coverage[name] += 1
            step = {"position": position, "id": operation["id"], "item_id": operation["item_id"],
                    "prior_cents": state, "selected_net_cents": net, "remaining_cents": remaining,
                    "expected_refund_cents": expected_refund, "observed_refund_cents": refund,
                    "expected_total_cents": expected_total, "observed_total_cents": new_total,
                    "checks": checks, "status": "compliant" if all(checks.values()) else "violation"}
            row["operations"].append(step)
            if not all(checks.values()) and row["first_violation"] is None:
                row["first_violation"] = {"position": position, "operation_id": operation["id"],
                                          "prefix": case["operations"][:position],
                                          "refund_difference_cents": refund - expected_refund,
                                          "total_difference_cents": new_total - expected_total}
                status = "violation"
                row["expected_total_at_first_violation_cents"] = expected_total
            if row["first_violation"] is None:
                last_compliant_state = expected_total
            # Propagation after a divergent actual state is not an independent oracle.
            if new_total != expected_total:
                if position < len(case["operations"]):
                    status = "violation_with_unchecked_suffix"
                break
            state = expected_total
        row["status"] = status
        row["last_compliant_total_cents"] = last_compliant_state
        if status == "compliant":
            row["final_expected_total_cents"] = state
        results.append(row)
    counts = {status: sum(row["status"] == status for row in results)
              for status in ("compliant", "violation", "violation_with_unchecked_suffix",
                             "violation_with_unknown_suffix", "violation_with_unsupported_suffix",
                             "invalid_initial_state", "invalid_input", "unsupported_scenario", "unknown_result")}
    return {"schema_version": 1, "kind": "refund_sequence_passport",
            "mode": "recorded_observation_verification", "contract_id": contract["id"],
            "contract_version": contract["version"], "contract_approval": contract["approval"],
            "contract_sources": contract["sources"],
            "clauses": contract["clauses"], "coverage": coverage, "cases": results, "counts": counts,
            "limitations": ["Observation producer is not authenticated by this verifier.",
                            "Distinct single-quantity sequential scope only; concurrency and persistence excluded.",
                            "Missing capped indicator at zero remaining is not a categorical verdict."]}


def assess_refund_fix(contract, baseline, candidate, fixed):
    """Verify all three recordings independently and classify seeded change/fix."""
    reports = [verify_refund_sequence(contract, rows) for rows in (baseline, candidate, fixed)]
    if not (len(baseline) == len(candidate) == len(fixed)):
        raise ValueError("refund workload case count changed")
    comparisons = []
    for original, changed, corrected, b, c, f in zip(baseline, candidate, fixed, *[r["cases"] for r in reports]):
        def inputs(row):
            return {"id": row["id"], "total_paid_cents": row["total_paid_cents"],
                    "initial_refunded_cents": row["initial_refunded_cents"],
                    "operations": [{k: v for k, v in op.items() if k != "observation"}
                                   for op in row["operations"]]}
        if inputs(original) != inputs(changed) or inputs(original) != inputs(corrected):
            raise ValueError("refund workload inputs changed")
        statuses = (b["status"], c["status"], f["status"])
        if statuses == ("compliant", "violation", "compliant"):
            classification = "seeded_regression_fixed"
        elif statuses == ("compliant", "compliant", "compliant"):
            classification = "clean_control"
        elif statuses == ("invalid_initial_state",) * 3:
            classification = "invalid_initial_control"
        elif statuses[0] == "violation":
            classification = "baseline_violation"
        else:
            classification = "needs_review"
        comparisons.append({"id": b["id"], "baseline_status": statuses[0],
                            "candidate_status": statuses[1], "fixed_status": statuses[2],
                            "classification": classification,
                            "first_candidate_violation": c["first_violation"]})
    return {"schema_version": 1, "kind": "refund_sequence_change_passport",
            "mode": "recorded_three_way_comparison", "contract_id": contract["id"],
            "contract_version": contract["version"], "contract_approval": contract["approval"],
            "contract_sources": contract["sources"],
            "baseline": reports[0], "candidate": reports[1], "fixed": reports[2],
            "comparisons": comparisons,
            "fix_check": "passed_recorded_controls" if all(row["classification"] in
                           {"seeded_regression_fixed", "clean_control", "invalid_initial_control"}
                           for row in comparisons) and any(row["classification"] == "seeded_regression_fixed"
                                                    for row in comparisons) else "needs_review",
            "limitations": ["Producer provenance is declared by external run metadata, not authenticated by this comparison.",
                            "An invalid initial state has no compliance verdict."]}
