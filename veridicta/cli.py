"""Command line interface for offline contract verification."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

from .contracts import validate_contract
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
        description="Verify local JSON data without executing candidate code.",
        epilog="Approval is a local reviewer attestation. Reports include input and source text.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="check a versioned contract and its attestation")
    validate.add_argument("contract", type=Path)
    recorded = commands.add_parser("verify", help="compare recorded JSON observations locally")
    recorded.add_argument("contract", type=Path)
    recorded.add_argument("observations", type=Path)
    args = parser.parse_args(argv)
    try:
        contract, digest = read_json(args.contract)
        validate_contract(contract)
        report = {"contract_id": contract["id"], "contract_version": contract["version"],
                  "contract_sha256": digest}
        if args.command == "verify":
            observations, _ = read_json(args.observations)
            results = verify(contract, observations)
            report["results"] = results
            report["discrepancies"] = sum(not row["match"] for row in results)
        print(json.dumps(report, sort_keys=True))
        return int(report.get("discrepancies", 0) > 0)
    except (OSError, ValueError) as exc:
        print(f"veridicta: {exc}", file=sys.stderr)
        return 2
