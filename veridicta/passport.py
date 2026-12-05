"""Offline, escaped reviewer view for a recorded Software Change Passport."""

from html import escape
import json


def safe(value):
    if isinstance(value, (dict, list)):
        value = json.dumps(value, sort_keys=True, ensure_ascii=False)
    return escape(str(value), quote=True)


def render_html(report):
    changes = "".join(
        "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            safe(row["status"]), safe(row["path"]), safe(row["mapping_status"]),
            safe(row["requirements"] or row["suggestions"]))
        for row in report["git"]["changes"]
    )
    cases = "".join(
        "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            safe(row["id"]), safe(row["status"]),
            safe(row["candidate"]["clause_id"] if row["candidate"] else "missing"),
            safe(row["candidate"]["source"] if row["candidate"] else
                 row["baseline"]["source"]),
            safe({"expected": row["baseline"]["expected"],
                  "observed": row["baseline"]["observed"]} if row["baseline"] else "missing"),
            safe(row["candidate"]["expected"] if row["candidate"] else "unknown"),
            safe(row["candidate"]["observed"] if row["candidate"] else "missing"))
        for row in report["cases"]
    )
    provenance = "".join(
        "<li>{}: <code>{}</code></li>".format(safe(label), safe(value))
        for label, value in (
            ("Manifest SHA-256", report["manifest_sha256"]),
            ("Baseline contract SHA-256", report["baseline"]["contract_sha256"]),
            ("Candidate contract SHA-256", report["candidate"]["contract_sha256"]),
            ("Baseline observations SHA-256", report["baseline"]["observations_sha256"]),
            ("Candidate observations SHA-256", report["candidate"]["observations_sha256"]),
            ("Base commit", report["git"]["base_commit"]),
            ("Candidate commit", report["git"]["candidate_commit"]),
            ("Baseline recording claim", report["baseline"]["provenance"]),
            ("Candidate recording claim", report["candidate"]["provenance"]),
        )
    )
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<title>Veridicta Software Change Passport</title>
<style>body{{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#192d3d}}
section{{border:1px solid #bccbd5;border-radius:8px;padding:1rem;margin:1rem 0}}
table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #bccbd5;padding:.5rem;text-align:left}}
th{{background:#e8f1f7}}code{{overflow-wrap:anywhere}}.warn{{background:#fff1d6}}</style>
<h1>Software Change Passport</h1><p>Change: <strong>{change}</strong> · Mode: paired recorded observations · Human review required</p>
<section class="warn"><h2>Review signals</h2><p>Risk flags: {flags}</p>
<p>Dirty worktree: {dirty} · Untested changed requirements: UNKNOWN</p>
<p>Recorded data can be stale or fabricated. This report does not execute changed code.</p></section>
<section><h2>Changed paths and requirement links</h2><table><tr><th>Git status</th><th>Path</th><th>Mapping</th><th>Requirement or suggestion</th></tr>{changes}</table></section>
<section><h2>Paired cases</h2><p>{counts}</p><table><tr><th>Case</th><th>Verdict</th><th>Candidate clause</th><th>Source</th><th>Baseline expected/observed</th><th>Candidate expected</th><th>Candidate observed</th></tr>{cases}</table></section>
<section><h2>Evidence identity</h2><ul>{provenance}</ul></section>
<section><h2>Limits</h2><ul>{limits}</ul></section></html>""".format(
        change=safe(report["change_id"]), flags=safe(report["risk_flags"]),
        dirty=safe(report["git"]["dirty"]), changes=changes, cases=cases,
        counts=safe(report["counts"]), provenance=provenance,
        limits="".join(f"<li>{safe(value)}</li>" for value in report["limitations"]),
    )
