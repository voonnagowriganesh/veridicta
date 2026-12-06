"""Offline, escaped reviewer view for a Software Change Passport."""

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
            ("Baseline provenance", report["baseline"]["provenance"]),
            ("Candidate provenance", report["candidate"]["provenance"]),
            ("Live execution", report.get("execution", "not performed")),
            ("Live case-set SHA-256", report.get("cases_sha256", "not applicable")),
        )
    )
    return """<!doctype html><html lang="en"><meta charset="utf-8">
<title>Veridicta Software Change Passport</title>
<style>body{{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#192d3d}}
section{{border:1px solid #bccbd5;border-radius:8px;padding:1rem;margin:1rem 0}}
table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #bccbd5;padding:.5rem;text-align:left}}
th{{background:#e8f1f7}}code{{overflow-wrap:anywhere}}.warn{{background:#fff1d6}}</style>
<h1>Software Change Passport</h1><p>Change: <strong>{change}</strong> · Mode: {mode} · Human review required</p>
<section class="warn"><h2>Review signals</h2><p>Risk flags: {flags}</p>
<p>Dirty worktree: {dirty} · Untested changed requirements: UNKNOWN</p>
<p>See the mode and limits below before interpreting this evidence.</p></section>
<section><h2>Changed paths and requirement links</h2><table><tr><th>Git status</th><th>Path</th><th>Mapping</th><th>Requirement or suggestion</th></tr>{changes}</table></section>
<section><h2>Paired cases</h2><p>{counts}</p><table><tr><th>Case</th><th>Verdict</th><th>Candidate clause</th><th>Source</th><th>Baseline expected/observed</th><th>Candidate expected</th><th>Candidate observed</th></tr>{cases}</table></section>
<section><h2>Evidence identity</h2><ul>{provenance}</ul></section>
<section><h2>Limits</h2><ul>{limits}</ul></section></html>""".format(
        change=safe(report["change_id"]), mode=safe(report["mode"]), flags=safe(report["risk_flags"]),
        dirty=safe(report["git"]["dirty"]), changes=changes, cases=cases,
        counts=safe(report["counts"]), provenance=provenance,
        limits="".join(f"<li>{safe(value)}</li>" for value in report["limitations"]),
    )

def render_external_html(report):
    """Escaped static view of an imported, single-run external Passport."""
    cases = "".join(
        "<tr><td>{}</td><td>{}</td><td>{}</td><td><code>{}</code></td><td><code>{}</code></td></tr>".format(
            safe(row["id"]), safe(row["status"]), safe(row["verdict"]),
            safe(row["normalized"] if row["normalized"] is not None else "none"),
            safe(row["raw"])) for row in report["cases"])
    provenance = "".join("<li>{}: <code>{}</code></li>".format(safe(key), safe(value))
                         for key, value in report["provenance"].items())
    hashes = "".join("<li>{}: <code>{}</code></li>".format(safe(label), safe(report[key]))
                     for label, key in (("Manifest", "manifest_sha256"),
                                        ("Contract", "contract_sha256"),
                                        ("Observations", "observations_sha256"),
                                        ("Raw output", "raw_output_sha256"),
                                        ("Adapter", "adapter_sha256")))
    limits = "".join(f"<li>{safe(value)}</li>" for value in report["limitations"])
    return ("<!doctype html><html lang='en'><meta charset='utf-8'>"
            "<title>Veridicta External Observation Passport</title>"
            "<style>body{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#192d3d}"
            "section{border:1px solid #bccbd5;border-radius:8px;padding:1rem;margin:1rem 0}"
            "table{border-collapse:collapse;width:100%}th,td{border:1px solid #bccbd5;padding:.5rem;text-align:left;vertical-align:top}"
            "th{background:#e8f1f7}code{overflow-wrap:anywhere}</style>"
            f"<h1>External Observation Passport</h1><p>Run: {safe(report['id'])} · "
            f"Contract: {safe(report['contract_id'])} {safe(report['contract_version'])}</p>"
            f"<section><h2>Verdicts</h2><p>{safe(report['counts'])}</p>"
            "<table><tr><th>Case</th><th>Execution status</th><th>Veridicta verdict</th>"
            f"<th>Normalized observation</th><th>Raw upstream record</th></tr>{cases}</table></section>"
            f"<section><h2>Declared upstream provenance</h2><ul>{provenance}</ul></section>"
            f"<section><h2>Local artifact hashes</h2><ul>{hashes}</ul></section>"
            f"<section><h2>Limits and review</h2><p>{safe(report['provenance_status'])}; "
            f"{safe(report['review_state'])}</p><ul>{limits}</ul></section></html>")


def render_trace_html(report):
    """Escaped reviewer view for a Git-scoped sequential trace comparison."""
    changes = "".join(
        "<tr><td>{}</td><td>{}</td><td>{}</td></tr>".format(
            safe(row["status"]), safe(row["path"]), safe(row["mapping_status"]))
        for row in report["git"]["changes"])
    evidence = "".join("<li>{}: <code>{}</code></li>".format(safe(label), safe(value))
                       for label, value in (
                           ("Contract SHA-256", report["contract_sha256"]),
                           ("Baseline events SHA-256", report["baseline"].get("events_sha256", "unavailable")),
                           ("Candidate events SHA-256", report["candidate"].get("events_sha256", "unavailable")),
                           ("Base commit", report["git"]["base_commit"]),
                           ("Candidate commit", report["git"]["candidate_commit"]),
                           ("Baseline execution", report["baseline"].get("provenance", report["baseline"])),
                           ("Candidate execution", report["candidate"].get("provenance", report["candidate"]))))
    limits = "".join(f"<li>{safe(value)}</li>" for value in report["limitations"])
    return ("<!doctype html><html lang='en'><meta charset='utf-8'>"
            "<title>Veridicta Sequential Trace Passport</title>"
            "<style>body{font:16px system-ui;max-width:1000px;margin:2rem auto;padding:0 1rem;color:#192d3d}"
            "section{border:1px solid #bccbd5;border-radius:8px;padding:1rem;margin:1rem 0}"
            "table{border-collapse:collapse;width:100%}th,td{border:1px solid #bccbd5;padding:.5rem;text-align:left}"
            "th{background:#e8f1f7}code{overflow-wrap:anywhere}</style>"
            f"<h1>Sequential Trace Passport</h1><p>Change: {safe(report['change_id'])} · "
            f"Status: <strong>{safe(report['status'])}</strong> · Mode: {safe(report['mode'])} · "
            "Human review required</p>"
            f"<section><h2>Contract</h2><p>Source: {safe(report['source'])}</p>"
            f"<p>Approval: {safe(report['contract_approval'])}; limit: "
            f"{safe(report['maximum_cents'])} cents</p></section>"
            f"<section><h2>Findings</h2><p>Baseline: {safe(report['baseline']['verdict'])}; "
            f"candidate: {safe(report['candidate']['verdict'])}</p>"
            f"<p>First failing prefix: <code>{safe(report['counterexample'])}</code></p>"
            f"<p>Changed decisions: <code>{safe(report['decision_changes'])}</code></p>"
            f"<p>Baseline events: <code>{safe(report['baseline'].get('events', 'unavailable'))}</code></p>"
            f"<p>Candidate events: <code>{safe(report['candidate'].get('events', 'unavailable'))}</code></p>"
            f"<p>Candidate findings: <code>{safe(report['candidate']['findings'])}</code></p>"
            f"<p>Replay: <code>{safe(report.get('replay_args', 'see manifest and selected repository'))}</code></p>"
            f"<p>Risk flags: {safe(report['risk_flags'])}</p></section>"
            "<section><h2>Changed paths</h2><table><tr><th>Status</th><th>Path</th><th>Mapping</th>"
            f"</tr>{changes}</table></section>"
            f"<section><h2>Evidence identity</h2><ul>{evidence}</ul></section>"
            f"<section><h2>Limits</h2><ul>{limits}</ul></section></html>")
