"""Command line interface for offline contract verification."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys

from .contracts import validate_contract
from .scenarios import generate
from .trusted import collect
from .verification import verify
from . import __version__


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"unsupported JSON constant {value}")


def read_json(path):
    raw = path.read_bytes()
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object,
                           parse_constant=reject_constant)
    except (ValueError, RecursionError) as exc:
        raise ValueError(f"{path.name}: {exc}") from exc
    return value, hashlib.sha256(raw).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="veridicta",
        description="Verify recorded local data or explicitly trusted Python code.",
        epilog="Approval is a local reviewer attestation. Reports include input and source text.",
    )
    parser.add_argument("--version", action="version", version=f"veridicta {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    intake = commands.add_parser("intake-requirements", help="extract source spans into an unapproved local draft")
    intake.add_argument("source", type=Path, help="UTF-8 text or Markdown source")
    intake.add_argument("--locator", required=True, help="human-readable source reference")
    intake.add_argument("--json", type=Path, help="write the unapproved draft JSON")
    ai_draft = commands.add_parser("draft-requirements", help="optional local-model suggestions, never contract approval")
    ai_draft.add_argument("source", type=Path)
    ai_draft.add_argument("draft", type=Path)
    ai_draft.add_argument("--span", action="append", required=True, help="exact intake span ID; repeat up to eight")
    ai_draft.add_argument("--runtime", type=Path, required=True, help="reviewed local llama.cpp executable")
    ai_draft.add_argument("--model", type=Path, required=True, help="local GGUF model")
    ai_draft.add_argument("--trust-local-model-runtime", action="store_true", required=True,
                          help="explicitly allow local model executable with current-user permissions")
    ai_draft.add_argument("--json", type=Path, required=True, help="new nonexecutable suggestion report")
    workflow = commands.add_parser("workflow", help="join exact source, approved contract and recorded verification")
    workflow.add_argument("manifest", type=Path, help="versioned workflow manifest")
    workflow.add_argument("--workspace", type=Path, required=True, help="selected artifact and Git root")
    workflow.add_argument("--json", type=Path, required=True, help="new integrated Passport")
    workflow.add_argument("--html", type=Path, help="new offline reviewer report")
    linked = commands.add_parser("link-requirements", help="attest exact source spans to approved contract clauses")
    linked.add_argument("source", type=Path)
    linked.add_argument("draft", type=Path)
    linked.add_argument("contract", type=Path)
    linked.add_argument("mappings", type=Path, help="reviewer-authored clause/span mapping JSON")
    linked.add_argument("--json", type=Path, help="write a new link report")
    dashboard = commands.add_parser("dashboard", help="index existing Passports in an offline HTML view")
    dashboard.add_argument("reports", type=Path, nargs="+", help="local Passport JSON files")
    dashboard.add_argument("--html", type=Path, required=True, help="new self-contained HTML output")
    dashboard.add_argument("--detail", nargs=2, action="append", type=Path, default=[],
                           metavar=("PASSPORT_JSON", "REVIEW_HTML"),
                           help="optional existing detailed HTML report for a selected Passport")
    validate = commands.add_parser("validate", help="check a versioned contract and its attestation")
    validate.add_argument("contract", type=Path)
    recorded = commands.add_parser("verify", help="compare recorded JSON observations locally")
    recorded.add_argument("contract", type=Path)
    recorded.add_argument("observations", type=Path)
    recorded.add_argument("--case", help="report only this observation ID")
    generated = commands.add_parser("generate", help="derive deterministic scenarios from a contract")
    generated.add_argument("contract", type=Path)
    trusted = commands.add_parser("run", help="execute a trusted local Python function")
    trusted.add_argument("contract", type=Path)
    trusted.add_argument("target", type=Path)
    trusted.add_argument("function")
    trusted.add_argument("--trust-local-code", action="store_true", required=True)
    trusted.add_argument("--case", help="run only this generated scenario ID")
    change = commands.add_parser("assess", help="assess paired recorded change evidence")
    change.add_argument("manifest", type=Path)
    change.add_argument("--repo", type=Path, required=True, help="explicitly selected Git repository root")
    change.add_argument("--html", type=Path, help="write a local, escaped reviewer report")
    change.add_argument("--source-link", type=Path, help="candidate contract source-link report")
    fixed = commands.add_parser("assess-fix", help="reassess an original finding at a distinct fix revision")
    fixed.add_argument("original_manifest", type=Path)
    fixed.add_argument("fixed_manifest", type=Path)
    fixed.add_argument("--repo", type=Path, required=True, help="explicitly selected Git repository root")
    live = commands.add_parser("assess-live", help="execute trusted pinned Git sources on shared cases")
    live.add_argument("manifest", type=Path)
    live.add_argument("--repo", type=Path, required=True)
    live.add_argument("--trust-local-code", action="store_true", required=True)
    live.add_argument("--html", type=Path)
    live_fixed = commands.add_parser("assess-live-fix", help="retest a trusted pinned fix on shared cases")
    live_fixed.add_argument("original_manifest", type=Path)
    live_fixed.add_argument("fixed_manifest", type=Path)
    live_fixed.add_argument("--repo", type=Path, required=True)
    live_fixed.add_argument("--trust-local-code", action="store_true", required=True)
    external = commands.add_parser("import-external", help="verify pinned external recordings without executing code")
    external.add_argument("manifest", type=Path)
    external.add_argument("--root", type=Path, required=True, help="selected artifact root")
    external.add_argument("--html", type=Path, help="write an escaped external Passport")
    trace = commands.add_parser("verify-trace", help="check an approved sequential sum cap on recorded events")
    trace.add_argument("contract", type=Path)
    trace.add_argument("events", type=Path)
    trace_change = commands.add_parser("assess-trace", help="compare Git-scoped recorded sequential traces")
    trace_change.add_argument("manifest", type=Path)
    trace_change.add_argument("--repo", type=Path, required=True)
    trace_change.add_argument("--html", type=Path)
    trace_fix = commands.add_parser("assess-trace-fix", help="retest a sequential trace regression at a distinct commit")
    trace_fix.add_argument("original_manifest", type=Path)
    trace_fix.add_argument("fixed_manifest", type=Path)
    trace_fix.add_argument("--repo", type=Path, required=True)
    trace_live = commands.add_parser("assess-trace-live", help="execute explicitly trusted pinned trace targets")
    trace_live.add_argument("manifest", type=Path)
    trace_live.add_argument("--repo", type=Path, required=True)
    trace_live.add_argument("--trust-local-code", action="store_true", required=True)
    trace_live.add_argument("--html", type=Path)
    trace_live.add_argument("--json", type=Path, help="write the full local Passport")
    trace_live.add_argument("--through", type=int, help="replay only the first N input operations")
    trace_live_fix = commands.add_parser("assess-trace-live-fix", help="retest a trusted pinned trace fix")
    trace_live_fix.add_argument("original_manifest", type=Path)
    trace_live_fix.add_argument("fixed_manifest", type=Path)
    trace_live_fix.add_argument("--repo", type=Path, required=True)
    trace_live_fix.add_argument("--trust-local-code", action="store_true", required=True)
    trace_live_fix.add_argument("--json", type=Path, help="write the full local fix check")
    refund_seq = commands.add_parser("verify-refund-sequence", help="verify approved sequential refund observations")
    refund_seq.add_argument("contract", type=Path)
    refund_seq.add_argument("observations", type=Path)
    refund_seq.add_argument("--case", help="select one sequence for replay")
    refund_seq.add_argument("--json", type=Path, help="write the Software Change Passport")
    refund_seq.add_argument("--html", type=Path, help="write an escaped offline reviewer view")
    refund_seq.add_argument("--source-link", type=Path, help="optional locally attested requirement link report")
    refund_fix = commands.add_parser("assess-refund-sequence-fix", help="compare three recorded executions against PROMO-002")
    refund_fix.add_argument("contract", type=Path)
    refund_fix.add_argument("baseline", type=Path)
    refund_fix.add_argument("candidate", type=Path)
    refund_fix.add_argument("fixed", type=Path)
    refund_fix.add_argument("--baseline-run", type=Path, help="local upstream run metadata")
    refund_fix.add_argument("--candidate-run", type=Path, help="local seeded run metadata")
    refund_fix.add_argument("--fixed-run", type=Path, help="local corrected run metadata")
    refund_fix.add_argument("--baseline-raw", type=Path, help="raw upstream output")
    refund_fix.add_argument("--candidate-raw", type=Path, help="raw seeded output")
    refund_fix.add_argument("--fixed-raw", type=Path, help="raw corrected output")
    refund_fix.add_argument("--input-fixtures", type=Path, help="shared executed case fixture")
    refund_fix.add_argument("--json", type=Path)
    refund_fix.add_argument("--html", type=Path, help="write an escaped offline reviewer view")
    refund_fix.add_argument("--source-link", type=Path, help="optional locally attested requirement link report")
    refund_fix.add_argument("--git-repo", type=Path, help="isolated Git repository containing exact executed source bytes")
    refund_fix.add_argument("--git-base", help="baseline source commit")
    refund_fix.add_argument("--git-candidate", help="seeded derivative source commit")
    refund_fix.add_argument("--git-fixed", help="restored original source commit")
    refund_fix.add_argument("--git-source-path", default="promotion_engine/refund.py",
                            help="relative executed source path in all three commits")
    args = parser.parse_args(argv)
    try:
        if args.command == "workflow":
            from .workflow import run_workflow
            if args.json.exists() or (args.html is not None and
                    (args.html.exists() or args.html.resolve() == args.json.resolve())):
                raise ValueError("workflow outputs must be new and distinct")
            report = run_workflow(args.manifest, args.workspace)
            if args.html:
                from .passport import render_html, render_refund_html
                renderer = render_refund_html if report["kind"] == "refund_sequence_change_passport" else render_html
                args.html.write_text(renderer(report), encoding="utf-8")
            args.json.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({"kind": report["kind"], "mode": report["workflow"]["mode"],
                              "source_links": len(report["source_link"]["links"]),
                              "unmapped_clauses": len(report["source_link"]["unmapped_clause_ids"]),
                              "cases": len(report.get("comparisons", report.get("cases", [])))}, sort_keys=True))
            return int(report["fix_check"] != "passed_recorded_controls") if \
                report["kind"] == "refund_sequence_change_passport" else int(bool(report["risk_flags"]))
        if args.command == "dashboard":
            from .dashboard import MAX_REPORT_BYTES, MAX_REPORTS, render_dashboard, summarize
            from os.path import relpath
            from urllib.parse import quote
            if len(args.reports) > MAX_REPORTS or args.html.exists() or \
                    args.html.resolve() in {path.resolve() for path in args.reports}:
                raise ValueError("choose 1–24 reports and a new HTML output path")
            selected_reports = {path.resolve() for path in args.reports}
            details = {}
            for source, review in args.detail:
                if source.resolve() not in selected_reports or source.resolve() in details or \
                        review.suffix.lower() != ".html" or not review.is_file() or \
                        review.stat().st_size > MAX_REPORT_BYTES:
                    raise ValueError("detail mapping must select one input Passport and an existing HTML file")
                details[source.resolve()] = review
            def local_link(path):
                try:
                    return quote(relpath(path.resolve(), args.html.parent.resolve()).replace("\\", "/"),
                                 safe="/._-")
                except ValueError:
                    return None
            summaries = []
            for path in args.reports:
                if path.stat().st_size > MAX_REPORT_BYTES:
                    raise ValueError("Passport exceeds the 1 MB dashboard limit")
                report, _ = read_json(path)
                detailed = details.get(path.resolve(), path.with_suffix(".html"))
                summaries.append(summarize(path.name, report, local_link(path),
                                           local_link(detailed) if detailed.is_file() else None))
            args.html.write_text(render_dashboard(summaries), encoding="utf-8")
            print(json.dumps({"passports": len(summaries), "cases": sum(len(x["cases"]) for x in summaries),
                              "finding_or_review_cases": sum(x["findings"] for x in summaries)}, sort_keys=True))
            return 0
        if args.command == "link-requirements":
            from .source_link import link_requirements
            draft, _ = read_json(args.draft)
            contract, contract_hash = read_json(args.contract)
            mappings, mappings_hash = read_json(args.mappings)
            report = link_requirements(args.source.read_bytes(), draft, contract, mappings)
            report["contract_sha256"] = contract_hash
            report["mappings_sha256"] = mappings_hash
            if args.json:
                if args.json.exists() or args.json.resolve() in {path.resolve() for path in
                        (args.source, args.draft, args.contract, args.mappings)}:
                    raise ValueError("link output must be a new file distinct from inputs")
                args.json.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return 0
        if args.command == "intake-requirements":
            from .intake import intake_requirements
            report = intake_requirements(args.source.read_bytes(), args.locator)
            if args.json:
                if args.json.resolve() == args.source.resolve() or args.json.exists():
                    raise ValueError("draft output must be a new file distinct from the source")
                args.json.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return 0
        if args.command == "draft-requirements":
            from .local_ai import suggest
            if args.draft.stat().st_size > 1_000_000 or args.json.exists() or \
                    args.json.resolve() in {path.resolve() for path in
                                            (args.source, args.draft, args.runtime, args.model)}:
                raise ValueError("select a bounded draft and a new distinct output path")
            draft, _ = read_json(args.draft)
            report = suggest(args.source.read_bytes(), draft, args.span, args.runtime, args.model,
                             args.trust_local_model_runtime)
            args.json.write_text(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n",
                                 encoding="utf-8")
            print(json.dumps({key: report[key] for key in
                              ("status", "source_sha256", "duration_seconds", "runtime_sha256", "model_sha256")},
                             sort_keys=True))
            return int(report["status"] != "unapproved_nonexecutable_model_suggestions")
        if args.command == "assess-refund-sequence-fix":
            from .refund_sequence import assess_refund_fix
            contract, contract_hash = read_json(args.contract)
            files = [read_json(path) for path in (args.baseline, args.candidate, args.fixed)]
            report = assess_refund_fix(contract, *[rows for rows, _ in files])
            report["contract_sha256"] = contract_hash
            if args.source_link:
                source_link, source_link_hash = read_json(args.source_link)
                attach_source_link(report, source_link, source_link_hash, contract_hash)
            report["observation_hashes"] = {name: digest for name, (_, digest) in
                                            zip(("baseline", "candidate", "fixed"), files)}
            run_paths = (args.baseline_run, args.candidate_run, args.fixed_run)
            if any(run_paths):
                if not all(run_paths):
                    raise ValueError("all three run metadata paths are required")
                run_meta = [read_json(path)[0] for path in run_paths]
                if [meta.get("label") for meta in run_meta] != ["baseline", "seeded", "fixed"] or \
                        len({meta.get("cases_sha256") for meta in run_meta}) != 1 or \
                        len({meta.get("image") for meta in run_meta}) != 1 or \
                        run_meta[0].get("source_sha256") != run_meta[2].get("source_sha256") or \
                        run_meta[0].get("source_sha256") == run_meta[1].get("source_sha256"):
                    raise ValueError("execution provenance identities do not form a baseline/seed/fix comparison")
                report["execution_provenance"] = {name: meta for name, meta in
                                                  zip(("baseline", "candidate", "fixed"), run_meta)}
                report["provenance_limit"] = "Run metadata and hashes are local attestations, not cryptographic producer authentication."
            raw_paths = (args.baseline_raw, args.candidate_raw, args.fixed_raw)
            if any(raw_paths):
                if not all(raw_paths) or not all(run_paths) or args.input_fixtures is None:
                    raise ValueError("all three raw outputs, run metadata, and input fixtures are required")
                from .refund_evidence import attach_refund_execution

                raw_files = [read_json(path) for path in raw_paths]
                fixture_hash = read_json(args.input_fixtures)[1]
                attach_refund_execution(
                    report,
                    {side: rows for side, (rows, _) in zip(("baseline", "candidate", "fixed"), files)},
                    {side: meta for side, meta in zip(("baseline", "candidate", "fixed"), run_meta)},
                    {side: raw for side, (raw, _) in zip(("baseline", "candidate", "fixed"), raw_files)},
                    {side: digest for side, (_, digest) in zip(("baseline", "candidate", "fixed"), raw_files)},
                    fixture_hash,
                )
            git_values = (args.git_repo, args.git_base, args.git_candidate, args.git_fixed)
            if any(git_values):
                if not all(git_values):
                    raise ValueError("all three Git refs and the repository root are required")
                from .refund_evidence import attach_refund_git_scope
                attach_refund_git_scope(report, args.git_repo,
                                        {"baseline": args.git_base, "candidate": args.git_candidate,
                                         "fixed": args.git_fixed}, args.git_source_path)
            report["replay_args"] = ["assess-refund-sequence-fix", str(args.contract),
                                     str(args.baseline), str(args.candidate), str(args.fixed)]
            if any(run_paths):
                report["replay_args"].extend(["--baseline-run", str(args.baseline_run),
                                               "--candidate-run", str(args.candidate_run),
                                               "--fixed-run", str(args.fixed_run)])
            if any(raw_paths):
                report["replay_args"].extend(["--baseline-raw", str(args.baseline_raw),
                                               "--candidate-raw", str(args.candidate_raw),
                                               "--fixed-raw", str(args.fixed_raw),
                                               "--input-fixtures", str(args.input_fixtures)])
            if args.source_link:
                report["replay_args"].extend(["--source-link", str(args.source_link)])
            if any(git_values):
                report["replay_args"].extend(["--git-repo", str(args.git_repo),
                                              "--git-base", args.git_base,
                                              "--git-candidate", args.git_candidate,
                                              "--git-fixed", args.git_fixed,
                                              "--git-source-path", args.git_source_path])
            if args.json:
                args.json.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            if args.html:
                from .passport import render_refund_html
                args.html.write_text(render_refund_html(report), encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return int(report["fix_check"] != "passed_recorded_controls")
        if args.command == "verify-refund-sequence":
            from .refund_sequence import verify_refund_sequence
            contract, contract_hash = read_json(args.contract)
            observations, observations_hash = read_json(args.observations)
            if args.case:
                observations = [row for row in observations if row.get("id") == args.case]
                if not observations:
                    raise ValueError(f"unknown sequence {args.case!r}")
            report = verify_refund_sequence(contract, observations)
            report["contract_sha256"] = contract_hash
            if args.source_link:
                source_link, source_link_hash = read_json(args.source_link)
                attach_source_link(report, source_link, source_link_hash, contract_hash)
            report["observations_sha256"] = observations_hash
            report["replay_args"] = ["verify-refund-sequence", str(args.contract),
                                     str(args.observations)]
            if args.case:
                report["replay_args"].extend(["--case", args.case])
            if args.source_link:
                report["replay_args"].extend(["--source-link", str(args.source_link)])
            if args.json:
                args.json.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            if args.html:
                from .passport import render_refund_html
                args.html.write_text(render_refund_html(report), encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return int(any(row["status"] != "compliant" for row in report["cases"]))
        if args.command == "assess-trace-live":
            from .trace_live import assess_trace_live
            report = assess_trace_live(args.manifest, args.repo, args.through)
            if args.html:
                from .passport import render_trace_html
                args.html.write_text(render_trace_html(report), encoding="utf-8")
            if args.json:
                args.json.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return int(bool(report["risk_flags"]))
        if args.command == "assess-trace-live-fix":
            from .trace_live import assess_trace_live_fix
            report = assess_trace_live_fix(args.original_manifest, args.fixed_manifest, args.repo)
            if args.json:
                args.json.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return int(report["fix_check"] != "passed_executed_controls")
        if args.command == "assess-trace":
            from .trace_change import assess_trace
            report = assess_trace(args.manifest, args.repo)
            if args.html:
                from .passport import render_trace_html
                args.html.write_text(render_trace_html(report), encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return int(bool(report["risk_flags"]))
        if args.command == "assess-trace-fix":
            from .trace_change import assess_trace_fix
            report = assess_trace_fix(args.original_manifest, args.fixed_manifest, args.repo)
            print(json.dumps(report, sort_keys=True))
            return int(report["fix_check"] != "passed_recorded_controls")
        if args.command == "verify-trace":
            from .trace import verify_trace
            contract, contract_hash = read_json(args.contract)
            events, events_hash = read_json(args.events)
            report = verify_trace(contract, events)
            report["contract_sha256"] = contract_hash
            report["events_sha256"] = events_hash
            if report["findings"]:
                report["replay_args"] = ["verify-trace", str(args.contract), str(args.events)]
            print(json.dumps(report, sort_keys=True))
            return int(report["verdict"] == "violation")
        if args.command == "import-external":
            from .external import import_external
            report = import_external(args.manifest, args.root)
            if args.html:
                from .passport import render_external_html
                args.html.write_text(render_external_html(report), encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return int(report["counts"].get("violation", 0) > 0 or any(
                row["status"] != "executed" for row in report["cases"]))
        if args.command == "assess":
            from .change import assess
            report = assess(args.manifest, args.repo)
            if args.source_link:
                source_link, source_link_hash = read_json(args.source_link)
                candidate = report["candidate"]
                attach_source_link(report, source_link, source_link_hash,
                                   candidate["contract_sha256"],
                                   candidate["contract_id"], candidate["contract_version"])
            if args.html:
                from .passport import render_html
                args.html.write_text(render_html(report), encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return int(bool(report["risk_flags"]))
        if args.command == "assess-fix":
            from .change import assess_fix
            report = assess_fix(args.original_manifest, args.fixed_manifest, args.repo)
            print(json.dumps(report, sort_keys=True))
            return int(report["fix_check"] != "passed_recorded_controls")
        if args.command == "assess-live":
            from .live import assess_live
            report = assess_live(args.manifest, args.repo)
            if args.html:
                from .passport import render_html
                args.html.write_text(render_html(report), encoding="utf-8")
            print(json.dumps(report, sort_keys=True))
            return int(bool(report["risk_flags"]))
        if args.command == "assess-live-fix":
            from .live import assess_live_fix
            report = assess_live_fix(args.original_manifest, args.fixed_manifest, args.repo)
            print(json.dumps(report, sort_keys=True))
            return int(report["fix_check"] != "passed_recorded_controls")
        contract, digest = read_json(args.contract)
        validate_contract(contract)
        report = {"contract_id": contract["id"], "contract_version": contract["version"],
                  "contract_sha256": digest}
        if args.command == "generate":
            report.update(generate(contract))
        elif args.command in {"verify", "run"}:
            if args.command == "verify":
                observations, input_hash = read_json(args.observations)
                results = verify(contract, observations)
                results = select_case(results, args.case)
                replay = ["verify", str(args.contract), str(args.observations)]
                report["observations_sha256"] = input_hash
            else:
                generated_cases = generate(contract)
                scenarios = select_case(generated_cases["scenarios"], args.case)
                observations, target_hash = collect(args.target, args.function, scenarios)
                results = verify(contract, observations)
                replay = ["run", str(args.contract), str(args.target), args.function, "--trust-local-code"]
                report["target_sha256"] = target_hash
                report["clauses_without_scenarios"] = generated_cases["clauses_without_scenarios"]
            launcher = [sys.argv[0]] if Path(sys.argv[0]).suffix == ".pyz" else ["-m", "veridicta"]
            for result in results:
                result["replay_args"] = [*launcher, *replay, "--case", result["id"]]
            report["environment"] = {"platform": platform.system(), "python": platform.python_version()}
            report["results"] = results
            report["discrepancies"] = sum(not row["match"] for row in results)
        print(json.dumps(report, sort_keys=True))
        return int(report.get("discrepancies", 0) > 0)
    except (OSError, ValueError) as exc:
        print(f"veridicta: {exc}", file=sys.stderr)
        return 2


def attach_source_link(report, link, link_hash, contract_hash, contract_id=None, contract_version=None):
    contract_id = report.get("contract_id") if contract_id is None else contract_id
    contract_version = report.get("contract_version") if contract_version is None else contract_version
    if not isinstance(link, dict) or link.get("kind") != "requirement_to_contract_link" or \
            link.get("contract_sha256") != contract_hash or \
            link.get("contract_id") != contract_id or \
            link.get("contract_version") != contract_version or \
            link.get("status") not in {"locally_reviewer_attested", "unmapped"} or \
            not isinstance(link.get("links"), list) or \
            not all(isinstance(row, dict) for row in link["links"]) or \
            not isinstance(link.get("unmapped_clause_ids"), list):
        raise ValueError("source link does not match the approved contract artifact")
    report["source_link"] = {"status": link.get("status"),
                             "source_locator": link.get("source_locator"),
                             "source_sha256": link.get("source_sha256"),
                             "links": link.get("links"),
                             "unmapped_clause_ids": link.get("unmapped_clause_ids"),
                             "limitations": link.get("limitations"),
                             "report_sha256": link_hash}


def select_case(rows, case):
    if case is None:
        return rows
    selected = [row for row in rows if row["id"] == case]
    if not selected:
        raise ValueError(f"unknown case {case!r}")
    return selected
