"""Invoke pinned upstream refund.py; output exploratory observations only."""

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
    output = []
    for case in cases:
        started = time.perf_counter_ns()
        try:
            discounts = module.calculate_item_discounts(
                case["order_items"], Decimal(case["total_discount"]))
            result = module.calculate_refund(
                case["order_items"], discounts, case["refund_items"],
                Decimal(case["total_paid"]), Decimal(case["refunded_total"]))
            output.append({"id": case["id"], "status": "executed", "result": result,
                           "discounts": discounts, "duration_ns": time.perf_counter_ns() - started})
        except Exception as exc:
            output.append({"id": case["id"], "status": "execution_failure",
                           "error": {"type": type(exc).__name__, "message": str(exc)},
                           "duration_ns": time.perf_counter_ns() - started})
    print(json.dumps({"source_sha256": hashlib.sha256(source).hexdigest(),
                      "observations": output}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: promotion_refund_explore.py CASES_JSON")
    main(sys.argv[1])
