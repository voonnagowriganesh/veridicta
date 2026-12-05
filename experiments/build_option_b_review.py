"""Build a public-safe, local RES-003 reviewer fixture without a web server."""

import copy
from html import escape
import json
from pathlib import Path

from experiments.option_b_probe import paired_observations


ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "experiments" / "option_b_review.html"


def row(case, requested, observed):
    return {"id": case, "input": {"requested_days": requested, "balance_days": 5},
            "observed": observed}


def main():
    base = json.loads((ROOT / "examples/leave-contract.json").read_text(encoding="utf-8"))
    changed = copy.deepcopy(base)
    changed["version"] = "2"
    changed["approval"]["version"] = "2"
    changed["rules"][2]["when"][0] = {"field": "requested_days", "op": "gte",
                                          "value_field": "balance_days"}
    changed["rules"][2]["source"]["text"] = "Deny requests at or above balance."
    baseline = [row("clean", 1, "approve"), row("preexisting", 6, "approve"),
                row("approved-change", 5, "approve"), row("new-regression", 2, "approve"),
                row("missing", 3, "approve")]
    candidate = [row("clean", 1, "approve"), row("preexisting", 6, "approve"),
                 row("approved-change", 5, "deny"), row("new-regression", 2, "deny")]
    report = paired_observations(base, changed, baseline, candidate)
    table = []
    for item in report["results"]:
        before, after = item["baseline"], item["candidate"]
        source = (after or before)["source"]
        table.append("<tr data-status='{status}'><td>{case}</td><td>{status}</td>"
                     "<td>{clause}</td><td>{expected}</td><td>{observed}</td>"
                     "<td>{source}</td></tr>".format(
                         case=escape(item["id"]), status=escape(item["status"]),
                         clause=escape((after or before)["clause_id"]),
                         expected=escape(str(after["expected"] if after else "unknown")),
                         observed=escape(str(after["observed"] if after else "missing")),
                         source=escape(source["locator"] + ": " + source["text"])))
    counts = {status: sum(r["status"] == status for r in report["results"])
              for status in sorted({r["status"] for r in report["results"]})}
    content = """<!doctype html><html lang="en"><meta charset="utf-8">
<title>Veridicta RES-003 synthetic review</title>
<style>body{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#17212b}
header,section{border:1px solid #ccd5dc;border-radius:8px;padding:1rem;margin:1rem 0}
header{background:#e8f2f6}table{border-collapse:collapse;width:100%}th,td{border:1px solid #ccd5dc;padding:.55rem;text-align:left;vertical-align:top}
th{background:#e8f2f6}code{overflow-wrap:anywhere}button{padding:.5rem;margin:.2rem;cursor:pointer}
button:focus{outline:3px solid #245ac2}.note{color:#4d5965}</style>
<header><h1>Veridicta synthetic change review</h1>
<p>Gate 7 fixture. Recorded observations only. No target code was executed. This report uses invented leave rules and outcomes.</p>
<p><strong>Baseline:</strong> contract v1 &nbsp; <strong>Candidate:</strong> contract v2 &nbsp; <strong>Case count:</strong> 5</p></header>
<section><h2>Review tasks</h2><ol><li>Find the changed approved rule and its source.</li>
<li>Identify the new regression and the missing observation.</li>
<li>Check whether the proposed fix clears the regression and whether another violation remains.</li>
<li>Tell us which evidence or label you could not understand without help.</li></ol></section>
<section><h2>Coverage and status</h2><p>{counts}</p><p class="note">Five baseline IDs, four candidate IDs. One missing candidate observation is unknown, not a pass.</p>
<button onclick="filterRows('all')">All</button><button onclick="filterRows('new_regression')">New regression</button>
<button onclick="filterRows('unknown_missing_observation')">Unknown</button>
<table><thead><tr><th>Case</th><th>Status</th><th>Candidate clause</th><th>Expected</th><th>Observed</th><th>Source</th></tr></thead>
<tbody>{rows}</tbody></table></section>
<section><h2>Replay and fix check</h2><p>The original candidate row <code>new-regression</code> observed <code>deny</code> for 2 requested days with 5 available; expected <code>approve</code>.</p>
<p>In a separate synthetic fixed recording of the same case IDs, this row observed <code>approve</code> and became clean. The <code>preexisting</code> violation remained. This fixture does not claim a code fix or fresh-checkout replay.</p></section>
<section><h2>Software Change Passport preview</h2><ul><li>Mode: paired recorded observations</li>
<li>Approved change: candidate v2 denies requests equal to balance</li>
<li>Original baseline contract SHA-256: <code>{base_hash}</code></li>
<li>Candidate contract SHA-256: <code>{candidate_hash}</code></li>
<li>Baseline workload SHA-256: <code>{baseline_hash}</code></li>
<li>Candidate workload SHA-256: <code>{workload_hash}</code></li>
<li>Risk: new regression, persistent preexisting violation, and missing candidate observation</li>
<li>Limit: synthetic reviewer fixture; no Git revision, model result, live service, or concurrency claim</li></ul></section>
<script>function filterRows(status){document.querySelectorAll('tbody tr').forEach(r=>r.hidden=status!=='all'&&r.dataset.status!==status)}</script></html>"""
    for key, value in {
        "counts": escape(", ".join(f"{key}: {value}" for key, value in counts.items())),
        "rows": "".join(table), "base_hash": report["baseline_contract_sha256"],
        "candidate_hash": report["candidate_contract_sha256"],
        "baseline_hash": report["baseline_observations_sha256"],
        "workload_hash": report["candidate_observations_sha256"],
    }.items():
        content = content.replace("{" + key + "}", value)
    OUTPUT.write_text(content, encoding="utf-8")
    print(f"Built {OUTPUT.relative_to(ROOT)} with {len(report['results'])} synthetic cases")


if __name__ == "__main__":
    main()
