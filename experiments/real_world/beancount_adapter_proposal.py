"""Map public synthetic ledgers to Beancount balance verdicts under BC-001.

The reviewed adapter invokes upstream Beancount in the restricted container.
It ignores the expected field when collecting observations.
"""

import json
import hashlib
from decimal import Decimal
from pathlib import Path
import sys

from beancount import loader
from beancount.core.interpolate import BalanceError


def money(cents):
    if type(cents) is not int:
        raise ValueError("posting amounts must be integer cents")
    return f"{Decimal(cents) / 100:.2f}"


def observe(case):
    if (set(case) != {"id", "postings_cents", "calculated_cents", "asserted_cents", "expected"}
            or not isinstance(case["postings_cents"], list)
            or any(type(value) is not int for value in case["postings_cents"])
            or type(case["calculated_cents"]) is not int
            or type(case["asserted_cents"]) is not int
            or sum(case["postings_cents"]) != case["calculated_cents"]):
        raise ValueError("invalid or inconsistent proposed case")
    lines = ['option "tolerance_multiplier" "0"',
             "2020-01-01 open Assets:Checking USD",
             "2020-01-01 open Equity:Opening-Balances USD"]
    for index, cents in enumerate(case["postings_cents"], 1):
        lines.extend([f'2020-01-02 * "public synthetic posting {index}"',
                      f"  Assets:Checking {money(cents)} USD",
                      f"  Equity:Opening-Balances {money(-cents)} USD"])
    lines.append(f"2020-01-03 balance Assets:Checking {money(case['asserted_cents'])} USD")
    ledger = "\n".join(lines) + "\n"
    _, errors, _ = loader.load_string(ledger)
    if (len(errors) > 1 or any(not isinstance(error, BalanceError)
                              or not error.message.startswith("Balance failed for 'Assets:Checking':")
                              or error.entry.account != "Assets:Checking"
                              or error.entry.date.isoformat() != "2020-01-03"
                              for error in errors)):
        raise ValueError("unexpected upstream parse or validation error")
    return {"id": case["id"],
            "input": {"calculated_cents": case["calculated_cents"],
                      "asserted_cents": case["asserted_cents"]},
            "observed": not errors,
            "ledger_sha256": hashlib.sha256(ledger.encode("utf-8")).hexdigest(),
            "upstream_errors": [{"type": type(error).__name__, "message": error.message,
                                 "source_line": error.source.get("lineno")}
                                for error in errors]}


def main(path, case_id=None):
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(cases, list) or not cases:
        raise ValueError("cases must be a nonempty list")
    if case_id is not None:
        cases = [case for case in cases if case["id"] == case_id]
        if len(cases) != 1:
            raise ValueError("case selector must match exactly one case")
    observations = [observe(case) for case in cases]
    print(json.dumps(observations, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: beancount_adapter_proposal.py CASES_JSON [CASE_ID]")
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else None)
