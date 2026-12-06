"""Independently normalize a pinned upstream sequence for approved PROMO-001."""

import hashlib
import json
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "experiments/real_world/promotion_refund_sequence_cases.json"
RAW = ROOT / "dist/real-world/promotion-sequence-raw.json"
META = ROOT / "dist/real-world/promotion-sequence-run.json"
OUT = ROOT / "dist/real-world/promotion-sequence-analysis.json"
OBS = ROOT / "dist/real-world/promotion-sequence-observations.json"


def cents(value):
    amount = Decimal(str(value)) * 100
    if not amount.is_finite() or amount != amount.to_integral_value():
        raise ValueError(f"amount is not an exact cent: {value}")
    return int(amount)


def main():
    if OUT.exists() or OBS.exists():
        raise ValueError("existing analysis evidence will not be replaced")
    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    raw_bytes = RAW.read_bytes()
    actual = json.loads(raw_bytes)
    meta = json.loads(META.read_text(encoding="utf-8"))
    if hashlib.sha256(raw_bytes).hexdigest() != meta["stdout_sha256"]:
        raise ValueError("raw output hash does not match execution metadata")
    actual_cases = {case["id"]: case for case in actual["cases"]}
    if len(actual_cases) != len(actual["cases"]) or set(actual_cases) != {c["id"] for c in fixtures}:
        raise ValueError("case identity mismatch")
    observations, checks = [], []
    for fixture in fixtures:
        case = actual_cases[fixture["id"]]
        total_paid = cents(fixture["total_paid"])
        independently_expected_prior = cents(fixture["initial_refunded_total"])
        item_nets = fixture["expected_item_net_cents"]
        if len(item_nets) != len(fixture["order_items"]):
            raise ValueError("item net mapping mismatch")
        if sum(item_nets.values()) != total_paid:
            raise ValueError("fixture allocation does not sum to total paid")
        if len(case["steps"]) != len(fixture["operations"]):
            raise ValueError("missing executed operation")
        used_skus = set()
        for operation, step in zip(fixture["operations"], case["steps"]):
            if step["id"] != operation["id"] or step["status"] != "executed":
                raise ValueError("operation identity or execution mismatch")
            selected = operation["refund_items"]
            if any(item["quantity"] != 1 or item["sku"] in used_skus for item in selected):
                raise ValueError("unsupported quantity or repeated item")
            if any(item["sku"] not in item_nets for item in selected):
                raise ValueError("unknown item")
            used_skus.update(item["sku"] for item in selected)
            gross = sum(item_nets[item["sku"]] for item in selected)
            remaining = total_paid - independently_expected_prior
            expected_refund = min(gross, max(0, remaining))
            result = step["result"]
            actual_refund = cents(result["refund_amount"])
            actual_total = cents(result["refunded_total"])
            actual_prior = cents(step["prior_refunded_total"])
            expected_total = independently_expected_prior + expected_refund
            expected_cap = gross > remaining
            observed_cap = result.get("capped") is True
            if remaining == 0:
                # Upstream returns zero without a `capped` flag; this scenario
                # does not establish the approved per-call cap decision.
                verdict = "unsupported_cap_indicator"
            else:
                verdict = "match" if expected_cap == observed_cap else "violation"
                observations.append({"id": fixture["id"] + ":" + operation["id"],
                                     "input": {"gross_refund_cents": gross,
                                               "remaining_refundable_cents": remaining},
                                     "observed": observed_cap})
            checks.append({"id": fixture["id"] + ":" + operation["id"],
                           "expected_prior_cents": independently_expected_prior,
                           "actual_prior_cents": actual_prior,
                           "gross_cents": gross, "remaining_cents": remaining,
                           "expected_refund_cents": expected_refund,
                           "actual_refund_cents": actual_refund,
                           "expected_total_cents": expected_total,
                           "actual_total_cents": actual_total,
                           "cap_verdict": verdict,
                           "amounts_match": actual_prior == independently_expected_prior
                                            and actual_refund == expected_refund
                                            and actual_total == expected_total})
            independently_expected_prior = expected_total
    analysis = {"project": "mypromotion-engine-core", "contract": "PROMO-001-cumulative-refund-cap",
                "contract_version": "promo-001-v1", "provenance": "actual restricted upstream execution",
                "raw_sha256": meta["stdout_sha256"], "fixture_sha256": hashlib.sha256(FIXTURES.read_bytes()).hexdigest(),
                "source_sha256": actual["source_sha256"], "checks": checks,
                "limits": ["Per-call PROMO-001 approval only; sequential state totals are exploratory independent checks.",
                           "Fully refunded zero-return has no explicit upstream cap flag, so no Boolean cap observation is submitted.",
                           "No concurrency, duplicate item, or repeated quantity coverage."]}
    OUT.write_text(json.dumps(analysis, indent=2) + "\n", encoding="utf-8")
    OBS.write_text(json.dumps(observations, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"calls": len(checks), "cap_observations": len(observations),
                      "amount_matches": sum(row["amounts_match"] for row in checks),
                      "cap_matches": sum(row["cap_verdict"] == "match" for row in checks),
                      "unsupported_cap": sum(row["cap_verdict"] == "unsupported_cap_indicator" for row in checks)},
                     sort_keys=True))


if __name__ == "__main__":
    main()
