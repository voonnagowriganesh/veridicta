"""Exploratory upstream runs outside approved BC-001; never emit policy verdicts."""

import hashlib
import json
import time

from beancount import loader


HEADER = '''option "tolerance_multiplier" "0"
2020-01-01 open Assets:Checking
2020-01-01 open Equity:Opening-Balances
'''


def tx(day, amount, currency="USD", account="Assets:Checking"):
    return (f'2020-01-{day:02d} * "public synthetic event"\n'
            f'  {account} {amount} {currency}\n'
            f'  Equity:Opening-Balances {-amount} {currency}\n')


def balance(day, amount, currency="USD", account="Assets:Checking", tolerance=None):
    amount_text = f"{amount:.2f}" if isinstance(amount, int) else str(amount)
    tolerance_text = f" ~ {tolerance}" if tolerance is not None else ""
    return f"2020-01-{day:02d} balance {account} {amount_text}{tolerance_text} {currency}\n"


def cases():
    return [
        ("same_day_start", "beginning_of_day", HEADER + balance(3, 0) + tx(3, 100)),
        ("future_posting", "date_order", HEADER + balance(3, 0) + tx(4, 100)),
        ("out_of_file_order", "date_order", HEADER + tx(4, 500) + balance(3, 100) + tx(2, 100)),
        ("other_currency_unchecked", "partial_currency", HEADER + tx(2, 100) + tx(2, 200, "CAD") + balance(3, 100)),
        ("independent_account", "account_selection", HEADER + "2020-01-01 open Assets:Savings\n" + tx(2, 500, account="Assets:Savings") + tx(2, 100) + balance(3, 100)),
        ("historical_correction", "correction", HEADER + tx(2, 100) + tx(2, -10) + balance(3, 90)),
        ("decimal_precision", "precision", HEADER + tx(2, 1.005) + "2020-01-03 balance Assets:Checking 1.005 USD\n"),
        ("tolerance_within", "tolerance", HEADER.replace('"0"', '"0.5"') + tx(2, 100) + balance(3, 99.99)),
        ("tolerance_outside", "tolerance", HEADER.replace('"0"', '"0.5"') + tx(2, 100) + balance(3, 99.98)),
        ("multiple_assertions", "multiple_assertions", HEADER + tx(2, 100) + balance(3, 100) + tx(4, 10) + balance(5, 110)),
        ("invalid_syntax", "invalid_input", HEADER + "2020-01-02 banana Assets:Checking 100 USD\n"),
        ("unbalanced_transaction", "invalid_input", HEADER + '2020-01-02 * "unbalanced"\n  Assets:Checking 100 USD\n  Equity:Opening-Balances -90 USD\n' + balance(3, 100)),
        ("unsupported_intraday", "unsupported", HEADER + tx(3, 100) + balance(3, 100) + tx(3, 50)),
    ]


def main():
    output = []
    for case_id, topic, ledger in cases():
        started = time.perf_counter_ns()
        try:
            _, errors, _ = loader.load_string(ledger)
            status = "executed"
            details = [{"type": type(error).__name__, "message": error.message,
                        "source_line": error.source.get("lineno")}
                       for error in errors]
        except Exception as exc:
            status = "execution_failure"
            details = [{"type": type(exc).__name__, "message": str(exc)}]
        output.append({"id": case_id, "topic": topic, "status": status,
                       "ledger": ledger,
                       "ledger_sha256": hashlib.sha256(ledger.encode()).hexdigest(),
                       "errors": details,
                       "duration_ns": time.perf_counter_ns() - started,
                       "contract_verdict": None})
    print(json.dumps(output, sort_keys=True))


if __name__ == "__main__":
    main()
