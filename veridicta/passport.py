"""Offline, escaped reviewer view for a Software Change Passport."""

from html import escape
import json


def safe(value):
    if isinstance(value, (dict, list)):
        value = json.dumps(value, sort_keys=True, ensure_ascii=False)
    return escape(str(value), quote=True)


def render_refund_html(report):
    """Summary-first, offline PROMO-002 Passport; all external values are escaped."""
    change = report["kind"] == "refund_sequence_change_passport"
    runs = {side: report[side] for side in ("baseline", "candidate", "fixed")} if change else {"observed": report}
    clause_map = {clause["id"]: clause["text"] for clause in next(iter(runs.values()))["clauses"]}
    comparisons = report["comparisons"] if change else []
    count = lambda name: sum(row["classification"] == name for row in comparisons)
    summary = [
        ("Total scenarios", len(comparisons) if change else len(report["cases"])),
        ("Clean controls", count("clean_control") if change else report["counts"].get("compliant", 0)),
        ("Seeded regressions detected", count("seeded_regression_fixed") if change else 0),
        ("Corrected observations verified", sum(row["classification"] == "seeded_regression_fixed" and row["fixed_status"] == "compliant" for row in comparisons)),
        ("Invalid initial-state controls", count("invalid_initial_control") if change else report["counts"].get("invalid_initial_state", 0)),
    ]
    cards = "".join(f"<div class='card'><b>{safe(value)}</b><span>{safe(label)}</span></div>" for label, value in summary)
    approval = report["contract_approval"]
    approval_html = (f"<p><strong>Contract approval:</strong> {safe(approval.get('status', 'unknown'))}; "
                     f"reviewer: {safe(approval.get('reviewer', 'unknown'))}; "
                     f"approved version: {safe(approval.get('version', 'unknown'))}.</p>")
    authority_rows = "".join(
        f"<tr><td>{safe(row.get('authority'))}</td><td>{safe(row.get('locator'))}</td>"
        f"<td>{safe(row.get('text'))}</td></tr>"
        for row in report.get("contract_sources", []))
    clause_authorities = "".join(
        f"<tr><td>{safe(row['id'])}</td><td>{safe(row['authority'])}</td><td>{safe(row['text'])}</td></tr>"
        for row in next(iter(runs.values()))["clauses"])
    authority_html = ("<section><h2>Business authority and derived clauses</h2>"
                      "<p>The approved contract defines the expected result. README entries describe public context; "
                      "source docstrings and upstream tests are supplementary; the exact sequential formula and "
                      "invariants are developer-approved interpretations. No README context link independently "
                      "establishes the exact formula.</p>"
                      "<table><tr><th>Authority type</th><th>Reference</th><th>Supported statement</th></tr>"
                      f"{authority_rows}</table>"
                      "<details><summary>Approved clause authority</summary><table>"
                      "<tr><th>Clause</th><th>Authority</th><th>Business rule</th></tr>"
                      f"{clause_authorities}</table></details></section>")
    source_link = report.get("source_link")
    workflow = report.get("workflow")
    workflow_block = ""
    if workflow:
        workflow_block = ("<section><h2>Integrated workflow</h2>"
                          f"<p>Mode: {safe(workflow.get('mode'))}. The workflow checked the exact source, "
                          "the already approved contract and recorded behavior. It did not execute a target.</p>"
                          f"<p>Completed checks: {safe(workflow.get('stages'))}</p>"
                          f"<details><summary>Workflow artifact hashes</summary><pre>{safe(workflow)}</pre></details></section>")
    if source_link:
        link_rows = "".join(
            f"<tr><td>{safe(row.get('clause_id'))}</td><td>{safe(row.get('span_id'))} "
            f"(lines {safe(row.get('start_line'))}-{safe(row.get('end_line'))})</td>"
            f"<td>{safe(row.get('reviewer'))}</td><td>{safe(row.get('reason'))}</td></tr>"
            for row in source_link.get("links", []))
        source_html = ("<details><summary>Requirement source links and unmapped clauses</summary>"
                       f"<p>Source: {safe(source_link.get('source_locator'))}; "
                       f"status: {safe(source_link.get('status'))}. "
                       "Mappings are locally attested and do not prove policy fidelity.</p>"
                       "<table><thead><tr><th>Clause</th><th>Source span</th><th>Reviewer</th>"
                       f"<th>Reason</th></tr></thead><tbody>{link_rows}</tbody></table>"
                       f"<p>Unmapped clauses: {safe(source_link.get('unmapped_clause_ids'))}.</p>"
                       "</details>")
    else:
        source_html = "<p>No source-to-contract link report attached.</p>"
    evidence_mode = report.get("execution_evidence_mode", "recorded_observations_only")
    verification_explanation = ("The verifier compares supplied observations with the approved contract; "
                                "it does not run the implementation.")
    evidence_explanation = ("Raw outputs from restricted local Docker runs were mapped to the supplied observations "
                            "and checked by hash and value. The verifier did not launch those runs."
                            if evidence_mode == "restricted_docker_run_raw_mapping_checked" else
                            "No raw execution evidence was attached to this Passport.")
    review_reason = ("The contract is approved for the stated scope. Human review remains required because "
                     "execution metadata and producer identity are locally attested, not independently authenticated."
                     if report.get("execution_provenance") else
                     "The contract is approved for the stated scope. Human review remains required because "
                     "the observations have no execution metadata.")
    intro = (f"<section class='warn'><h2>Review summary</h2><div class='cards'>{cards}</div>"
             f"<p><strong>Verification mode:</strong> {safe(report['mode'])}; "
             f"<strong>execution evidence:</strong> {safe(evidence_mode)}.</p>"
             f"<p>{safe(verification_explanation)} {safe(evidence_explanation)}</p>"
             f"<p><strong>Human review required:</strong> {safe(review_reason)}</p>{approval_html}"
             f"{source_html}</section>{workflow_block}")
    replay = report.get("replay_args", [])
    is_bundle = any("examples" in str(arg) for arg in replay)
    from veridicta import __version__

    launcher = ["python", "-I", "-B", f".\\veridicta-{__version__}.pyz"] if is_bundle else ["python", "-B", "-m", "veridicta"]
    cwd = "the extracted bundle directory containing examples/" if is_bundle else "the Veridicta repository root"
    contract_path = replay[1] if len(replay) > 1 else "<contract.json>"
    observation_path = replay[3] if change and len(replay) > 3 else replay[2] if len(replay) > 2 else "<observations.json>"
    def replay_html(case_id, expected_exit):
        quote_ps = lambda value: "'" + str(value).replace("'", "''") + "'"
        command = (" ".join(launcher[:3]) + " " +
                   quote_ps(launcher[3] if is_bundle else "veridicta") +
                   " verify-refund-sequence " + quote_ps(contract_path) + " " +
                   quote_ps(observation_path) + " --case " + quote_ps(case_id))
        if "--source-link" in replay:
            command += " --source-link " + quote_ps(replay[replay.index("--source-link") + 1])
        output = (f"<h4>Recorded-observation replay</h4><p><strong>Replay from:</strong> {safe(cwd)}; Python 3.11+; "
                f"expected exit status: {safe(expected_exit)}.</p><pre class='command'>{safe(command)}</pre>")
        if report.get("execution_evidence_mode") == "restricted_docker_run_raw_mapping_checked" and not is_bundle:
            commands = "\n".join(
                f"python -B experiments/real_world/run_promo002.py {side} {quote_ps(case_id)} --tag reviewer-replay-new"
                for side in ("baseline", "seeded", "fixed"))
            output += ("<h4>Actual implementation re-execution</h4>"
                       "<p>From the repository root, with the pinned public source in .private/mypromotion-engine-core, "
                       "the reviewed Docker image available and Docker running, execute these three restricted local runs. "
                       "Each exits 0 and writes new raw output and run metadata under dist/real-world/. "
                       "Use a fresh --tag if that output name already exists. Compare the recorded decisions with the "
                       "Passport; the seeded derivative should reproduce the violation.</p>"
                       f"<pre class='command'>{safe(commands)}</pre>")
        return output
    if change:
        index = {side: {case["id"]: case for case in run["cases"]} for side, run in runs.items()}
        case_html = []
        for comparison in comparisons:
            case_id = comparison["id"]
            baseline, candidate, fixed = [index[side][case_id] for side in ("baseline", "candidate", "fixed")]
            first = candidate.get("first_violation")
            if first:
                step = candidate["operations"][first["position"] - 1]
                clauses = [name for name, okay in step["checks"].items() if not okay]
                before = baseline["operations"][first["position"] - 1]
                after = fixed["operations"][first["position"] - 1]
                magnitude = max(abs(first["refund_difference_cents"]), abs(first["total_difference_cents"]))
                short = (f"Operation {safe(first['position'])}: {safe(', '.join(clauses))}; "
                         f"refund {safe(step['expected_refund_cents'])} → {safe(step['observed_refund_cents'])} cents; "
                         f"cumulative {safe(step['expected_total_cents'])} → {safe(step['observed_total_cents'])} cents; "
                         f"largest difference {safe(magnitude)} cents")
                clause_details = "; ".join(f"{name}: {clause_map.get(name, 'description unavailable')}" for name in clauses)
                detail = (f"<p><strong>First failing operation:</strong> {safe(first['position'])} "
                          f"({safe(first['operation_id'])}). <strong>Violated business clauses:</strong> {safe(clause_details)}.</p>"
                          f"<p>Expected / observed refund: {safe(step['expected_refund_cents'])} / {safe(step['observed_refund_cents'])} cents. "
                          f"Expected / observed cumulative: {safe(step['expected_total_cents'])} / {safe(step['observed_total_cents'])} cents. "
                          f"Violation magnitude: {safe(magnitude)} cents.</p>"
                          f"<p>Last compliant cumulative state: {safe(candidate.get('last_compliant_total_cents'))} cents; "
                          f"expected cumulative at first failing operation: {safe(candidate.get('expected_total_at_first_violation_cents'))} cents. "
                          "No final expected cumulative value is asserted after divergent state.</p>"
                          f"<p>Baseline: refund {safe(before['observed_refund_cents'])}, cumulative {safe(before['observed_total_cents'])} cents; "
                          f"defective candidate: refund {safe(step['observed_refund_cents'])}, cumulative {safe(step['observed_total_cents'])} cents; "
                          f"corrected: refund {safe(after['observed_refund_cents'])}, cumulative {safe(after['observed_total_cents'])} cents.</p>"
                          f"<p>This is the first failing prefix; global minimization was not performed.</p>"
                          f"{replay_html(case_id, 1)}")
            elif candidate["status"] == "invalid_initial_state":
                short = "Invalid starting state; no compliance verdict"
                detail = (f"<p>Total paid: {safe(candidate['total_paid_cents'])} cents; "
                          f"prior refunded: {safe(candidate['initial_refunded_cents'])} cents. "
                          "Precondition: total paid ≥ 0 and 0 ≤ prior refunded ≤ total paid. "
                          "This invalid input is neither a successful verification nor an implementation regression.</p>"
                          f"{replay_html(case_id, 1)}")
            else:
                short = safe(candidate["status"])
                detail = replay_html(case_id, 0 if candidate["status"] == "compliant" else 1)
            detail += f"<details><summary>Complete operation evidence</summary><pre>{safe({'baseline': baseline, 'candidate': candidate, 'corrected': fixed})}</pre></details>"
            case_html.append(f"<tr><th scope='row'>{safe(case_id)}</th><td>{safe(comparison['classification'])}</td>"
                             f"<td>{safe(baseline['status'])}</td><td>{safe(candidate['status'])}</td>"
                             f"<td>{safe(fixed['status'])}</td><td>{short}<details><summary>Details and replay</summary>{detail}</details></td></tr>")
        findings = ("<section><h2>Baseline, candidate and correction</h2><table><thead><tr><th>Scenario</th>"
                    "<th>Classification</th><th>Baseline</th><th>Candidate</th><th>Corrected</th>"
                    "<th>First candidate violation</th></tr></thead><tbody>" + "".join(case_html) + "</tbody></table></section>")
    else:
        findings = ("<section><h2>Per-sequence verification</h2><table><tr><th>Scenario</th><th>Status</th>"
                    "<th>Evidence</th></tr>" + "".join(f"<tr><th>{safe(case['id'])}</th><td>{safe(case['status'])}</td>"
                    f"<td><details><summary>Details</summary><pre>{safe(case)}</pre>{replay_html(case['id'], 0 if case['status'] == 'compliant' else 1)}</details></td></tr>"
                    for case in report["cases"]) + "</table></section>")
    clauses = report.get("clauses") or runs[next(iter(runs))]["clauses"]
    coverage_rows = []
    for clause in clauses:
        checks = [step["checks"][clause["id"]] for run in runs.values() for case in run["cases"]
                  for step in case["operations"] if clause["id"] in step["checks"]]
        coverage_rows.append(f"<tr><th>{safe(clause['id'])}</th><td>{safe(clause['text'])}</td>"
                             f"<td>{len(checks)}</td><td>{sum(checks)}</td><td>{len(checks)-sum(checks)}</td>"
                             "<td>0</td><td>0</td></tr>")
    per_run = {side: sum(len(case["operations"]) for case in run["cases"]) for side, run in runs.items()}
    run_count_explanation = (f"The current per-run count of {next(iter(per_run.values()))} means "
                             f"{next(iter(per_run.values()))} evaluated operations across valid cases; "
                             if len(set(per_run.values())) == 1 else
                             "Run counts differ; each is its own number of evaluated operations. ")
    coverage = ("<section><h2>Clause coverage</h2><p>Each count is one clause check on one evaluated operation; "
                "it does not measure complete business requirement coverage. " + run_count_explanation +
                "The invalid initial-state case has no clause checks. "
                f"Actual evaluated operations by run: {safe(per_run)}. Unsupported and unknown operations are excluded "
                "from these clause counts.</p><table><tr><th>Clause</th><th>Business rule</th><th>Evaluations</th>"
                "<th>Compliant</th><th>Violations</th><th>Unsupported</th><th>Unknown</th></tr>" +
                "".join(coverage_rows) + "</table></section>")
    provenance = report.get("execution_provenance")
    if provenance:
        candidate_meta = provenance.get("candidate", {})
        baseline_meta = provenance.get("baseline", {})
        fixed_meta = provenance.get("fixed", {})
        same_original = (baseline_meta.get("source_sha256") == fixed_meta.get("source_sha256") and
                         baseline_meta.get("executed_revision") == fixed_meta.get("executed_revision"))
        correction_note = ("The corrected run restores the original upstream implementation: baseline and corrected "
                           "source hashes and Git revisions match. This is not an independently engineered fix or a "
                           "historical upstream defect." if same_original else
                           "Baseline and corrected source/revision identities differ; inspect their mapping before claiming a fix.")
        seed_note = ("Two scenarios expose one source-level seeded cap-bypass edit "
                     f"({candidate_meta['seeded_change_id']}). They are two detections of one seeded defect, "
                     "not two distinct defects." if candidate_meta.get("seeded_change_id") else
                     "The scenario count does not establish a count of distinct source defects.")
        labels = (("repository_url", "Repository"), ("upstream_commit", "Upstream commit"),
                  ("executed_revision", "Executed revision"), ("source_sha256", "Executed source SHA-256"),
                  ("cases_sha256", "Input fixture SHA-256"), ("image", "Container image"),
                  ("started_utc", "Started UTC"), ("finished_utc", "Finished UTC"),
                  ("container_wall_ms", "Duration ms"), ("exit_code", "Exit status"),
                  ("raw_sha256", "Raw output SHA-256"), ("host_environment", "Host environment"),
                  ("isolation", "Isolation restrictions"), ("command", "Execution command"))
        technical_keys = {"source_sha256", "cases_sha256", "image", "raw_sha256"}
        rows = "".join(f"<tr><th>{safe(side)}</th><td>{safe(label)}</td><td><code>{safe(meta.get(key, 'unavailable'))}</code></td></tr>"
                       for side, meta in provenance.items() for key, label in labels if key not in technical_keys)
        technical = {side: {key: meta.get(key, "unavailable") for key in technical_keys}
                     for side, meta in provenance.items()}
        provenance_html = ("<p>Local raw output hashes and normalized values were checked where the mode says so. "
                           "Declared execution metadata does not authenticate the code producer or runtime.</p>"
                           f"<p>{safe(correction_note)} {safe(seed_note)}</p>"
                           f"<table><tr><th>Run</th><th>Field</th><th>Value</th></tr>{rows}</table>"
                           f"<details><summary>Executed source, input, image and raw-output hashes</summary><pre>{safe(technical)}</pre></details>"
                           f"<p>{safe(report.get('execution_provenance_limit', report.get('provenance_limit', '')))}</p>")
    else:
        provenance_html = "<p>No execution metadata supplied; observations are recorded inputs.</p>"
    identity = {key: report[key] for key in ("contract_sha256", "observations_sha256", "observation_hashes", "raw_output_hashes") if key in report}
    note = "Matching baseline and corrected observation hashes mean identical recorded observation content; they do not establish identical implementation source or authenticated execution."
    evidence = ("<section><h2>Execution and evidence provenance</h2>" + provenance_html +
                f"<p>{safe(note)}</p><details><summary>Full SHA-256 evidence</summary><pre>{safe(identity)}</pre></details></section>")
    git_scope = report.get("git_source_scope")
    if git_scope:
        commits = git_scope["commits"]
        location_rows = "".join(
            f"<tr><th>{safe(side)}</th><td>{safe(points.get('refund_function'))}</td>"
            f"<td>{safe(points.get('remaining_balance'))}</td><td>{safe(points.get('cap_condition'))}</td>"
            f"<td>{safe(points.get('cumulative_update'))}</td></tr>"
            for side, points in git_scope.get("code_locations", {}).items())
        git_html = ("<section><h2>Executed source and Git scope</h2>"
                    f"<p>Executed source: {safe(git_scope['source_path'])}. The checked source SHA-256 "
                    "for each Docker run matches the corresponding isolated Git blob.</p>"
                    "<p><strong>Policy-to-code mapping: unconfirmed.</strong> The refund path and code locations "
                    "below are verified source-byte locations, not a human-approved assertion that each business "
                    "clause is implemented there. Git changed-path entries marked <code>unmapped</code> refer "
                    "to that separate requirement-to-code review.</p>"
                    "<table><tr><th>Run</th><th>Refund function line</th><th>Remaining balance line</th>"
                    f"<th>Cap condition line</th><th>Cumulative update line</th></tr>{location_rows}</table>"
                    f"<p>Baseline commit: <code>{safe(commits['baseline'])}</code>; "
                    f"seeded candidate: <code>{safe(commits['candidate'])}</code>; "
                    f"restored original: <code>{safe(commits['fixed'])}</code>.</p>"
                    f"<p>{safe(git_scope['limitation'])}</p>"
                    f"<details><summary>Changed paths and source binding</summary><pre>{safe(git_scope)}</pre></details>"
                    "</section>")
    else:
        git_html = "<section><h2>Git scope</h2><p>No Git source binding attached.</p></section>"
    limits = "".join(f"<li>{safe(item)}</li>" for item in report.get("limitations", []))
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<title>Veridicta Refund Sequence Passport</title>"
            "<style>body{font:16px system-ui;max-width:1200px;margin:2rem auto;padding:0 1rem;color:#192d3d}"
            "section{border:1px solid #bccbd5;border-radius:8px;padding:1rem;margin:1rem 0}"
            "table{border-collapse:collapse;width:100%}th,td{border:1px solid #bccbd5;padding:.5rem;text-align:left;vertical-align:top}"
            "th{background:#e8f1f7}pre,code{white-space:pre-wrap;overflow-wrap:anywhere}.warn{background:#fff1d6}"
            ".cards{display:flex;flex-wrap:wrap;gap:.6rem}.card{background:white;border:1px solid #bccbd5;padding:.7rem;min-width:8rem}"
            ".card b{display:block;font-size:1.6rem}.card span{font-size:.9rem}details{margin:.5rem 0}"
            "</style></head><body>"
            f"<h1>Refund Sequence Passport</h1><p>Contract <strong>{safe(report['contract_id'])}</strong>, "
            f"version {safe(report['contract_version'])}</p>{intro}{authority_html}{findings}{coverage}{evidence}{git_html}"
            f"<section><h2>Limits</h2><ul>{limits}</ul></section></body></html>")


def render_html(report):
    workflow = report.get("workflow")
    workflow_block = ""
    if workflow:
        workflow_block = ("<section><h2>Integrated workflow</h2>"
                          f"<p>Mode: {safe(workflow.get('mode'))}. The workflow checked the exact source, "
                          "the already approved contract and recorded behavior. It did not execute a target.</p>"
                          f"<p>Completed checks: {safe(workflow.get('stages'))}</p>"
                          f"<details><summary>Workflow artifact hashes</summary><pre>{safe(workflow)}</pre></details></section>")
    source_link = report.get("source_link")
    if source_link:
        link_rows = "".join(
            f"<tr><td>{safe(row.get('clause_id'))}</td><td>{safe(row.get('span_id'))}</td>"
            f"<td>{safe(row.get('reviewer'))}</td><td>{safe(row.get('reason'))}</td></tr>"
            for row in source_link.get("links", []))
        source_block = ("<section><h2>Candidate contract source links</h2>"
                        f"<p>{safe(source_link.get('source_locator'))}; "
                        "locally attested mapping, not proof of policy fidelity.</p>"
                        f"<table><tr><th>Clause</th><th>Span</th><th>Reviewer</th><th>Reason</th></tr>{link_rows}</table>"
                        f"<p>Unmapped clauses: {safe(source_link.get('unmapped_clause_ids'))}</p></section>")
    else:
        source_block = "<section><h2>Candidate contract source links</h2><p>No source-link report attached.</p></section>"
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
{source_block}
{workflow_block}
<section><h2>Paired cases</h2><p>{counts}</p><table><tr><th>Case</th><th>Verdict</th><th>Candidate clause</th><th>Source</th><th>Baseline expected/observed</th><th>Candidate expected</th><th>Candidate observed</th></tr>{cases}</table></section>
<section><h2>Evidence identity</h2><ul>{provenance}</ul></section>
<section><h2>Limits</h2><ul>{limits}</ul></section></html>""".format(
        change=safe(report["change_id"]), mode=safe(report["mode"]), flags=safe(report["risk_flags"]),
        dirty=safe(report["git"]["dirty"]), changes=changes, source_block=source_block,
        workflow_block=workflow_block, cases=cases,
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
