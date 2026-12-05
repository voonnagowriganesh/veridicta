"""Separate upstream observations from the independently authored BC-001 oracle."""

import json
from pathlib import Path
import sys


def main(cases_path, raw_path, observations_path):
    cases = json.loads(Path(cases_path).read_text(encoding="utf-8-sig"))
    raw = json.loads(Path(raw_path).read_text(encoding="utf-8-sig"))
    expected = {case["id"]: case for case in cases}
    observed = {row["id"]: row for row in raw}
    if len(expected) != len(cases) or len(observed) != len(raw) or expected.keys() != observed.keys():
        raise ValueError("missing, duplicated or unexpected upstream cases")
    normalized = []
    for case in cases:
        if (sum(case["postings_cents"]) != case["calculated_cents"]
                or case["expected"] != (case["calculated_cents"] == case["asserted_cents"])):
            raise ValueError(f"inconsistent independent oracle for {case['id']}")
        row = observed[case["id"]]
        if row["input"] != {"calculated_cents": case["calculated_cents"],
                            "asserted_cents": case["asserted_cents"]}:
            raise ValueError(f"upstream input mismatch for {case['id']}")
        if type(row["observed"]) is not bool:
            raise ValueError(f"non-Boolean upstream outcome for {case['id']}")
        normalized.append({"id": case["id"], "input": row["input"],
                           "observed": row["observed"]})
    Path(observations_path).write_text(json.dumps(normalized, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"cases": len(cases), "normalized": len(normalized),
                      "matches_independent_oracle": sum(expected[row["id"]]["expected"] == row["observed"]
                                                        for row in raw)}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: normalize_beancount.py CASES RAW OBSERVATIONS")
    main(*sys.argv[1:])
