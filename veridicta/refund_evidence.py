"""Check local raw-to-normalized links for restricted refund execution evidence."""

from decimal import Decimal, InvalidOperation
import hashlib


SIDES = ("baseline", "candidate", "fixed")


def _cents(value):
    try:
        amount = Decimal(str(value)) * 100
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("raw refund amount is not Decimal") from exc
    if not amount.is_finite() or amount != amount.to_integral_value():
        raise ValueError("raw refund amount is not an exact cent")
    return int(amount)


def attach_refund_execution(report, observations, run_meta, raw_outputs, raw_hashes,
                            fixture_hash=None):
    """Attach checked local evidence without authenticating its producer."""
    for side in SIDES:
        meta, raw, rows = run_meta[side], raw_outputs[side], observations[side]
        if not isinstance(meta, dict) or not isinstance(raw, dict) or not isinstance(rows, list):
            raise ValueError("execution evidence has the wrong shape")
        for key in ("repository_url", "upstream_commit", "executed_revision", "source_sha256",
                    "raw_sha256", "cases_sha256", "command", "started_utc", "finished_utc",
                    "container_wall_ms", "exit_code", "host_environment", "isolation", "image"):
            if key not in meta:
                raise ValueError(f"missing execution metadata field {key}")
        if type(meta["exit_code"]) is not int or meta["exit_code"] != 0:
            raise ValueError("execution did not exit successfully")
        if meta["raw_sha256"] != raw_hashes[side] or \
                raw.get("source_sha256") != meta["source_sha256"]:
            raise ValueError("raw output or executed source hash mismatch")
        if fixture_hash is not None and meta["cases_sha256"] != fixture_hash:
            raise ValueError("execution input fixture hash mismatch")
        if not isinstance(meta["command"], list) or meta["command"][:2] != ["docker", "run"] or \
                not isinstance(meta["isolation"], list):
            raise ValueError("execution command or isolation declaration is malformed")
        actual_cases = raw.get("cases")
        if not isinstance(actual_cases, list) or len(actual_cases) != len(rows):
            raise ValueError("raw and normalized case counts differ")
        for expected, actual in zip(rows, actual_cases):
            if expected["id"] != actual.get("id") or \
                    len(expected["operations"]) != len(actual.get("steps", [])):
                raise ValueError("raw and normalized sequence identity mismatch")
            for op, step in zip(expected["operations"], actual["steps"]):
                if op["id"] != step.get("id"):
                    raise ValueError("raw and normalized operation identity mismatch")
                if step.get("status") == "executed":
                    result = step.get("result")
                    if not isinstance(result, dict) or op["observation"] != {
                            "refund_cents": _cents(result.get("refund_amount")),
                            "new_refunded_total_cents": _cents(result.get("refunded_total"))}:
                        raise ValueError("raw result differs from normalized observation")
                elif op["observation"] is not None:
                    raise ValueError("nonexecuted raw operation has a Boolean observation")
    if run_meta["baseline"]["source_sha256"] != run_meta["fixed"]["source_sha256"] or \
            run_meta["candidate"]["source_sha256"] == run_meta["baseline"]["source_sha256"]:
        raise ValueError("baseline, seeded and corrected source identities disagree")
    if len({run_meta[side]["cases_sha256"] for side in SIDES}) != 1 or \
            len({run_meta[side]["image"] for side in SIDES}) != 1:
        raise ValueError("execution workloads or images differ")
    report["execution_evidence_mode"] = "restricted_docker_run_raw_mapping_checked"
    report["execution_provenance"] = run_meta
    report["raw_output_hashes"] = raw_hashes
    report["execution_provenance_limit"] = (
        "Local hashes and raw-to-normalized mapping were checked; metadata and producer identity "
        "remain locally attested, not independently authenticated. The verifier did not execute code.")
    return report
