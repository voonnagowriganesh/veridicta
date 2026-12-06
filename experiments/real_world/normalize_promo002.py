"""Map actual upstream outputs into Veridicta's approved refund sequence schema."""

import hashlib
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "dist/real-world"
CASES = ROOT / "experiments/real_world/promotion_refund_sequence_cases_v2.json"


def cents(value):
    from decimal import Decimal
    amount = Decimal(str(value)) * 100
    if not amount.is_finite() or amount != amount.to_integral_value():
        raise ValueError(f"not an exact cent: {value}")
    return int(amount)


def main(label, suffix=None, tag=None):
    if label not in ("baseline", "seeded", "fixed"):
        raise ValueError("unknown run label")
    if suffix not in (None, "review"):
        raise ValueError("unsupported evidence suffix")
    if tag is not None and not re.fullmatch(r"[a-z0-9-]{1,40}", tag):
        raise ValueError("invalid run tag")
    stem = f"promo002-{label}" + (f"-{suffix}" if suffix else "") + (f"-{tag}" if tag else "")
    target = OUT / f"{stem}-observations.json"
    if target.exists():
        raise ValueError("existing normalized evidence will not be replaced")
    fixtures = json.loads(CASES.read_text(encoding="utf-8"))
    meta = json.loads((OUT / f"{stem}-run.json").read_text(encoding="utf-8"))
    raw_bytes = (OUT / f"{stem}-raw.json").read_bytes()
    if hashlib.sha256(raw_bytes).hexdigest() != meta["raw_sha256"] or \
            hashlib.sha256(CASES.read_bytes()).hexdigest() != meta["cases_sha256"]:
        raise ValueError("execution evidence hash mismatch")
    raw = json.loads(raw_bytes)
    if raw["source_sha256"] != meta["source_sha256"]:
        raise ValueError("executed source identity mismatch")
    actual_cases = {row["id"]: row for row in raw["cases"]}
    if len(actual_cases) != len(fixtures) or set(actual_cases) != {row["id"] for row in fixtures}:
        raise ValueError("case identity mismatch")
    normalized = []
    for fixture in fixtures:
        actual = actual_cases[fixture["id"]]
        item_nets = fixture["item_net_cents"]
        if set(item_nets) != {row["sku"] for row in fixture["order_items"]}:
            raise ValueError("item net mapping mismatch")
        if sum(item_nets.values()) != cents(fixture["total_paid"]):
            raise ValueError("independent item nets do not sum to paid")
        if len(actual["steps"]) != len(fixture["operations"]):
            raise ValueError("incomplete execution sequence")
        operations = []
        for expected, observed in zip(fixture["operations"], actual["steps"]):
            if expected["id"] != observed["id"]:
                raise ValueError("operation identity mismatch")
            if len(expected["refund_items"]) != 1 or expected["refund_items"][0]["quantity"] != 1:
                raise ValueError("unsupported selection in approved corpus")
            item = expected["refund_items"][0]
            result = observed.get("result") if observed["status"] == "executed" else None
            operation = {"id": expected["id"], "item_id": item["sku"], "quantity": 1,
                         "selected_net_cents": item_nets[item["sku"]],
                         "observation": None if result is None else {
                             "refund_cents": cents(result["refund_amount"]),
                             "new_refunded_total_cents": cents(result["refunded_total"]),
                         }}
            operations.append(operation)
        normalized.append({"id": fixture["id"], "total_paid_cents": cents(fixture["total_paid"]),
                           "initial_refunded_cents": cents(fixture["initial_refunded_total"]),
                           "operations": operations})
    target.write_text(json.dumps(normalized, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"label": label, "cases": len(normalized),
                      "observations_sha256": hashlib.sha256(target.read_bytes()).hexdigest()}, sort_keys=True))


if __name__ == "__main__":
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("label", choices=("baseline", "seeded", "fixed"))
    parser.add_argument("suffix", nargs="?")
    parser.add_argument("--tag")
    args = parser.parse_args()
    main(args.label, args.suffix, args.tag)
