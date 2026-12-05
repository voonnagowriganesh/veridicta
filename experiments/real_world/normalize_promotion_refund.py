"""Normalize real refund-module outputs without using them to set expected values."""

from decimal import Decimal
import json
from pathlib import Path
import sys


def cents(value):
    amount = Decimal(str(value)) * 100
    if amount != amount.to_integral_value():
        raise ValueError("non-cent amount outside PROMO-001")
    return int(amount)


def main(cases_path, expectations_path, raw_path, observations_path):
    cases = json.loads(Path(cases_path).read_text(encoding="utf-8"))
    expectations = json.loads(Path(expectations_path).read_text(encoding="utf-8"))
    raw = json.loads(Path(raw_path).read_text(encoding="utf-8"))["observations"]
    by_case = {row["id"]: row for row in cases}
    by_expected = {row["id"]: row for row in expectations}
    by_raw = {row["id"]: row for row in raw}
    if not (len(by_case) == len(by_expected) == len(by_raw) == len(cases)
            and by_case.keys() == by_expected.keys() == by_raw.keys()):
        raise ValueError("case identity mismatch")
    observations = []
    amount_matches = 0
    for case in cases:
        case_id = case["id"]
        expected = by_expected[case_id]
        upstream = by_raw[case_id]
        if upstream["status"] != "executed":
            raise ValueError(f"upstream execution failed for {case_id}")
        remaining = cents(case["total_paid"]) - cents(case["refunded_total"])
        gross = expected["gross_refund_cents"]
        if (remaining != expected["remaining_refundable_cents"] or remaining < 0
                or expected["expected_cap"] != (gross > remaining)
                or expected["expected_refund_cents"] != min(gross, remaining)):
            raise ValueError(f"independent expectation inconsistent for {case_id}")
        actual = cents(upstream["result"]["refund_amount"])
        amount_matches += actual == expected["expected_refund_cents"]
        observations.append({"id": case_id,
                             "input": {"gross_refund_cents": gross,
                                       "remaining_refundable_cents": remaining},
                             "observed": actual < gross})
    Path(observations_path).write_text(json.dumps(observations, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"cases": len(cases), "amount_matches": amount_matches}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit("usage: normalize_promotion_refund.py CASES EXPECTATIONS RAW OBSERVATIONS")
    main(*sys.argv[1:])
