"""Bounded, offline index of existing Passports; never recomputes verdicts."""

from html import escape
from pathlib import Path


MAX_REPORTS = 24
MAX_REPORT_BYTES = 1_000_000


def summarize(name, report):
    if not isinstance(report, dict):
        raise ValueError("Passport must be a JSON object")
    kind = report.get("kind")
    if kind == "refund_sequence_change_passport":
        rows = report.get("comparisons")
        key, identity = "classification", report.get("contract_id")
        finding = lambda value: value not in {"clean_control", "invalid_initial_control"}
        mode = report.get("execution_evidence_mode", "recorded_observations_only")
    elif kind == "software_change_passport":
        rows = report.get("cases")
        key, identity = "status", report.get("change_id")
        finding = lambda value: value != "clean"
        mode = report.get("mode")
    else:
        raise ValueError("unsupported Passport kind for dashboard")
    if not isinstance(rows, list) or not isinstance(identity, str) or not isinstance(mode, str):
        raise ValueError("malformed Passport summary")
    cases = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or \
                not isinstance(row.get(key), str):
            raise ValueError("malformed Passport case")
        cases.append({"id": row["id"], "status": row[key], "finding": finding(row[key])})
    if len({row["id"] for row in cases}) != len(cases):
        raise ValueError("duplicate Passport case ID")
    flags, limits = report.get("risk_flags", []), report.get("limitations", [])
    if not isinstance(flags, list) or not all(isinstance(value, str) for value in flags) or \
            not isinstance(limits, list) or not all(isinstance(value, str) for value in limits):
        raise ValueError("malformed Passport flags or limitations")
    return {"name": Path(name).name, "kind": kind, "identity": identity, "mode": mode,
            "cases": cases, "findings": sum(row["finding"] for row in cases),
            "risk_flags": flags, "limitations": limits}


def render_dashboard(summaries):
    if not isinstance(summaries, list) or not 1 <= len(summaries) <= MAX_REPORTS:
        raise ValueError("dashboard requires 1–24 Passports")
    safe = lambda value: escape(str(value), quote=True)
    cards = []
    for item in summaries:
        cases = "".join(
            f"<tr><td>{safe(row['id'])}</td><td>{safe(row['status'])}</td></tr>"
            for row in item["cases"])
        limits = "".join(f"<li>{safe(value)}</li>" for value in item["limitations"])
        flags = item["risk_flags"]
        category = "finding" if item["findings"] or flags else "clean"
        cards.append(
            f"<article data-category='{category}'><h2>{safe(item['identity'])}</h2>"
            f"<p>File: {safe(item['name'])} · {safe(item['kind'])}</p>"
            f"<p>Mode: {safe(item['mode'])}. Cases: {len(item['cases'])}; "
            f"finding or review cases: {item['findings']}.</p>"
            f"<p>Risk flags: {safe(', '.join(map(str, flags)) if flags else 'none')}</p>"
            f"<details><summary>Case classifications and limits</summary>"
            f"<table><tr><th>Case</th><th>Classification</th></tr>{cases}</table>"
            f"<ul>{limits}</ul></details></article>")
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>Veridicta Passport dashboard</title>"
            "<style>body{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#192d3d}"
            "article{border:1px solid #bccbd5;border-radius:8px;padding:1rem;margin:1rem 0}"
            "table{border-collapse:collapse;width:100%}th,td{border:1px solid #bccbd5;padding:.5rem;text-align:left}"
            "button,input{font:inherit;padding:.4rem;margin:.2rem}details{margin-top:.6rem}</style></head><body>"
            "<h1>Passport dashboard</h1><p>Offline index of recorded Passport verdicts. "
            "It does not execute software, authenticate provenance or recalculate business rules.</p>"
            f"<p>{len(summaries)} Passports · {sum(len(x['cases']) for x in summaries)} cases · "
            f"{sum(x['findings'] for x in summaries)} finding or review cases</p>"
            "<label>Find Passport or case <input id='query' type='search'></label>"
            "<button type='button' data-filter='all'>All</button>"
            "<button type='button' data-filter='finding'>Findings</button>"
            "<button type='button' data-filter='clean'>Clean</button>"
            "<main>" + "".join(cards) + "</main>"
            "<script>const q=document.getElementById('query');let filter='all';"
            "function apply(){for(const a of document.querySelectorAll('article')){"
            "a.hidden=(filter!=='all'&&a.dataset.category!==filter)||"
            "!a.textContent.toLowerCase().includes(q.value.toLowerCase());}}"
            "q.addEventListener('input',apply);"
            "for(const b of document.querySelectorAll('button[data-filter]'))"
            "b.addEventListener('click',()=>{filter=b.dataset.filter;apply();});</script>"
            "</body></html>")
