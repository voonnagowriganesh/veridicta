"""Run actual pinned upstream refunds in sequence; emit observations, not an oracle."""

from decimal import Decimal
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time


SOURCE = Path("/source/refund.py")


def main(cases_path):
    source = SOURCE.read_bytes()
    spec = importlib.util.spec_from_file_location("upstream_promotion_refund", SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    cases = json.loads(Path(cases_path).read_text(encoding="utf-8"))
    outputs = []
    for case in cases:
        prior = Decimal(case["initial_refunded_total"])
        discounts = module.calculate_item_discounts(
            case["order_items"], Decimal(case["total_discount"]))
        steps = []
        for operation in case["operations"]:
            started = time.perf_counter_ns()
            try:
                result = module.calculate_refund(
                    case["order_items"], discounts, operation["refund_items"],
                    Decimal(case["total_paid"]), prior)
                steps.append({"id": operation["id"], "status": "executed",
                              "prior_refunded_total": str(prior), "result": result,
                              "duration_ns": time.perf_counter_ns() - started})
                prior = Decimal(result["refunded_total"])
            except Exception as exc:
                steps.append({"id": operation["id"], "status": "execution_failure",
                              "prior_refunded_total": str(prior),
                              "error": {"type": type(exc).__name__, "message": str(exc)},
                              "duration_ns": time.perf_counter_ns() - started})
                break
        outputs.append({"id": case["id"], "discounts": discounts, "steps": steps})
    print(json.dumps({"source_sha256": hashlib.sha256(source).hexdigest(),
                      "cases": outputs}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: promotion_refund_sequence.py CASES_JSON")
    main(sys.argv[1])
