"""Bounded offline index of existing Passports; never recomputes verdicts."""

from html import escape
from pathlib import Path


MAX_REPORTS = 24
MAX_REPORT_BYTES = 1_000_000
LABELS = {
    "clean": ("Clean control", "clean"),
    "clean_control": ("Clean control", "clean"),
    "new_regression": ("New regression", "finding"),
    "seeded_regression_fixed": ("Seeded regression corrected", "review"),
    "preexisting_violation_persists": ("Existing violation persists", "review"),
    "preexisting_violation_fixed": ("Existing violation resolved", "review"),
    "baseline_violation": ("Baseline violation", "review"),
    "approved_change": ("Approved behavior change", "review"),
    "unapproved_expected_change": ("Unapproved expected change", "review"),
    "invalid_initial_control": ("Invalid initial state", "invalid"),
    "needs_review": ("Needs review", "review"),
}


def classify(status):
    if status in LABELS:
        return LABELS[status]
    if status.startswith("unknown"):
        return "Unknown observation or comparison", "review"
    return "Unrecognized classification — review required", "review"


def summarize(name, report, href=None, html_href=None):
    if not isinstance(report, dict):
        raise ValueError("Passport must be a JSON object")
    kind = report.get("kind")
    if kind == "refund_sequence_change_passport":
        rows, key = report.get("comparisons"), "classification"
        identity = report.get("contract_id")
        mode = report.get("execution_evidence_mode", "recorded_observations_only")
    elif kind == "software_change_passport":
        rows, key = report.get("cases"), "status"
        identity = report.get("change_id")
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
        label, group = classify(row[key])
        cases.append({"id": row["id"], "status": row[key], "label": label, "group": group,
                      "finding": group in ("finding", "review")})
    if len({row["id"] for row in cases}) != len(cases):
        raise ValueError("duplicate Passport case ID")
    flags, limits = report.get("risk_flags", []), report.get("limitations", [])
    if not isinstance(flags, list) or not all(isinstance(value, str) for value in flags) or \
            not isinstance(limits, list) or not all(isinstance(value, str) for value in limits):
        raise ValueError("malformed Passport flags or limitations")
    return {"name": Path(name).name, "kind": kind, "identity": identity, "mode": mode,
            "cases": cases, "findings": sum(row["finding"] for row in cases),
            "invalid": sum(row["group"] == "invalid" for row in cases),
            "risk_flags": flags, "limitations": limits, "href": href, "html_href": html_href}


def render_dashboard(summaries):
    if not isinstance(summaries, list) or not 1 <= len(summaries) <= MAX_REPORTS:
        raise ValueError("dashboard requires 1–24 Passports")
    safe = lambda value: escape(str(value), quote=True)

    def link(href, label):
        if not isinstance(href, str) or not href or href.startswith(("/", "\\")) or \
                ":" in href or "\\" in href or any(ord(char) < 32 for char in href):
            return ""
        return f"<a href='{safe(href)}'>{safe(label)}</a>"

    cards = []
    for item in summaries:
        cases = "".join(
            f"<tr data-case data-group='{safe(row['group'])}' "
            f"data-search='{safe(' '.join((row['id'], row['label'], row['status'])).lower())}'>"
            f"<th scope='row'>{safe(row['id'])}</th><td><span class='tag {safe(row['group'])}'>"
            f"{safe(row['label'])}</span></td><td><details><summary>Technical details</summary>"
            f"<p>Original identifier: <code>{safe(row['status'])}</code>. "
            f"Group: {safe(row['group'])}. Indexed from the selected Passport.</p></details></td></tr>"
            for row in item["cases"])
        limits = "".join(f"<li>{safe(value)}</li>" for value in item["limitations"])
        report_links = " · ".join(value for value in (
            link(item.get("href"), "Open complete JSON Passport"),
            link(item.get("html_href"), "Open detailed HTML Passport")) if value)
        cards.append(
            f"<article data-passport data-identity='{safe(item['identity'].lower())}'>"
            f"<header><div><p class='eyebrow'>Passport</p><h2>{safe(item['identity'])}</h2>"
            f"<p>{safe(item['name'])} · {safe(item['kind'])}</p></div>"
            f"<p class='count'>{len(item['cases'])} cases</p></header>"
            f"<p>Evidence mode: {safe(item['mode'])}. Finding or review cases: {item['findings']}; "
            f"invalid initial-state cases: {item['invalid']}.</p>"
            f"<p class='links'>{report_links or 'No report file link supplied.'}</p>"
            f"<table><thead><tr><th>Case</th><th>Classification</th><th>Evidence</th></tr></thead>"
            f"<tbody>{cases}</tbody></table>"
            f"<details><summary>Passport limits and risk flags</summary>"
            f"<p>Risk flags: {safe(', '.join(item['risk_flags']) if item['risk_flags'] else 'none')}</p>"
            f"<ul>{limits}</ul></details></article>")
    passports = len(summaries)
    total = sum(len(item["cases"]) for item in summaries)
    findings = sum(item["findings"] for item in summaries)
    invalid = sum(item["invalid"] for item in summaries)
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>Veridicta · Passport dashboard</title>"
            "<style>:root{font:16px system-ui;color:#142b3b;background:#f3f7f8}*{box-sizing:border-box}"
            "body{max-width:1180px;margin:auto;padding:1.5rem}h1{font-size:clamp(2rem,4vw,3.3rem);margin:.25rem 0}"
            "h2{margin:.2rem 0}.hero{background:#102d3c;color:white;border-radius:16px;padding:1.5rem}"
            ".hero p{max-width:70ch;line-height:1.5}.eyebrow{text-transform:uppercase;letter-spacing:.1em;font-size:.75rem}"
            ".stats{display:flex;flex-wrap:wrap;gap:.75rem;margin:1rem 0}.stats span{background:#e1edf0;color:#102d3c;"
            "padding:.6rem .9rem;border-radius:8px;font-weight:700}.controls{display:flex;flex-wrap:wrap;align-items:end;"
            "gap:.6rem;margin:1.5rem 0}.controls label{display:grid;gap:.25rem;flex:1 1 14rem}"
            "input,button{font:inherit;padding:.55rem .7rem;border:1px solid #8da8b5;border-radius:7px}"
            "button{background:white;cursor:pointer}button[aria-pressed=true]{background:#075b72;color:white;border-color:#075b72}"
            ":focus-visible{outline:3px solid #e99630;outline-offset:2px}article{background:white;border:1px solid #bfced4;"
            "border-radius:12px;padding:1rem 1.2rem;margin:1rem 0;box-shadow:0 2px 8px #0b26300d}"
            "article header{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap}.count{font-weight:700}"
            "table{border-collapse:collapse;width:100%;table-layout:fixed;margin:.8rem 0}th,td{border-bottom:1px solid #d8e1e5;"
            "padding:.65rem;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{font-weight:650}.tag{display:inline-block;"
            "padding:.2rem .5rem;border-radius:5px;background:#e8eff1}.tag.clean{background:#d9f0df}"
            ".tag.finding{background:#fbdcda}.tag.review{background:#fff0cd}.tag.invalid{background:#e8e4f6}"
            "code{overflow-wrap:anywhere}details{margin:.4rem 0}.links a{margin-right:1rem;color:#075b72}"
            "[hidden]{display:none!important}#empty{padding:1.5rem;border:1px dashed #8da8b5;border-radius:8px}"
            "@media(max-width:650px){body{padding:.7rem}article{padding:.8rem}th,td{padding:.4rem;font-size:.9rem}"
            "article header{display:block}}</style></head><body>"
            "<header class='hero'><p class='eyebrow'>Veridicta / Local evidence index</p><h1>Passport dashboard</h1>"
            "<p>This page indexes recorded classifications. It does not execute software, authenticate provenance "
            "or recalculate business rules. Open a complete Passport for the underlying evidence.</p></header>"
            f"<div class='stats'><span>{passports} Passports</span><span>{total} cases</span>"
            f"<span>{findings} finding or review cases</span><span>{invalid} invalid initial-state cases</span></div>"
            "<p>Finding or review count includes regressions, corrected seeded regressions, existing violations, "
            "approved changes and unknown results. Clean controls and invalid initial states are counted "
            "separately. A review classification does not itself prove an implementation defect.</p>"
            "<div class='controls'><label>Search Passport or case<input id='query' type='search' autocomplete='off'></label>"
            "<button id='clear' type='button' hidden>Clear search</button>"
            "<button type='button' data-filter='all' aria-pressed='true'>All</button>"
            "<button type='button' data-filter='finding' aria-pressed='false'>Findings</button>"
            "<button type='button' data-filter='clean' aria-pressed='false'>Clean</button>"
            "<button type='button' data-filter='invalid' aria-pressed='false'>Invalid</button></div>"
            f"<p id='matches' role='status' aria-live='polite'>Showing {total} matching cases across {passports} Passports. "
            "Active filter: All.</p><p id='empty' hidden>No cases match this search and filter. "
            "Clear the search or choose All.</p><main>" + "".join(cards) + "</main>"
            "<script>const q=document.getElementById('query'),clear=document.getElementById('clear');"
            "let filter='all';const names={all:'All',finding:'Findings',clean:'Clean',invalid:'Invalid'};"
            "function apply(){const term=q.value.trim().toLowerCase();let count=0,groups=0;"
            "for(const article of document.querySelectorAll('article[data-passport]')){let visible=0;"
            "for(const row of article.querySelectorAll('tr[data-case]')){"
            "const group=row.dataset.group;const selected=filter==='all'||"
            "(filter==='finding'&&(group==='finding'||group==='review'))||filter===group;"
            "const searched=!term||row.dataset.search.includes(term)||article.dataset.identity.includes(term);"
            "row.hidden=!(selected&&searched);if(!row.hidden){visible++;count++;}}"
            "article.hidden=visible===0;if(visible)groups++;}"
            "document.getElementById('matches').textContent=`Showing ${count} matching cases across ${groups} "
            "Passports. Active filter: ${names[filter]}.`;document.getElementById('empty').hidden=count!==0;"
            "clear.hidden=!q.value;for(const button of document.querySelectorAll('button[data-filter]'))"
            "button.setAttribute('aria-pressed',String(button.dataset.filter===filter));}"
            "q.addEventListener('input',apply);clear.addEventListener('click',()=>{q.value='';apply();q.focus();});"
            "for(const button of document.querySelectorAll('button[data-filter]'))"
            "button.addEventListener('click',()=>{filter=button.dataset.filter;apply();});apply();</script>"
            "</body></html>")
