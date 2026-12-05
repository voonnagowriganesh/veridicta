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
    commands = parser.add_subparsers(dest="command", required=True)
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
    args = parser.parse_args(argv)
    try:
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


def select_case(rows, case):
    if case is None:
        return rows
    selected = [row for row in rows if row["id"] == case]
    if not selected:
        raise ValueError(f"unknown case {case!r}")
    return selected
