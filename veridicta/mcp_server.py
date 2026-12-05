"""Optional local stdio MCP adapter for bounded recorded evidence only."""

import argparse
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from .change import MAX_ARTIFACT_BYTES, assess
from .cli import read_json
from .contracts import validate_contract
from .scenarios import generate
from .verification import verify


def create_server(data_root, repo_root):
    data_root = Path(data_root).resolve()
    repo_root = Path(repo_root).resolve()
    if not data_root.is_dir() or not repo_root.is_dir():
        raise ValueError("data and repository roots must exist")
    server = MCPServer("Veridicta recorded evidence")

    def selected(name):
        if (not isinstance(name, str) or not name or name in {".", ".."}
                or Path(name).name != name or "/" in name or "\\" in name):
            raise ToolError("select a filename in the approved data root")
        path = (data_root / name).resolve()
        if not path.is_relative_to(data_root) or not path.is_file():
            raise ToolError("file is outside the approved data root or missing")
        if path.stat().st_size > MAX_ARTIFACT_BYTES:
            raise ToolError("file exceeds the 1 MB limit")
        return path

    @server.tool()
    def validate_contract_tool(filename: str) -> dict:
        """Validate a selected contract without loading target code."""
        contract, digest = read_json(selected(filename))
        validate_contract(contract)
        return {"contract_id": contract["id"], "contract_sha256": digest,
                "valid": True}

    @server.tool()
    def generate_scenarios_tool(filename: str) -> dict:
        """Summarize deterministic scenarios for a selected approved contract."""
        contract, digest = read_json(selected(filename))
        validate_contract(contract)
        scenarios = generate(contract)
        return {"contract_sha256": digest, "scenario_count": len(scenarios["scenarios"]),
                "clauses_without_scenarios": scenarios["clauses_without_scenarios"]}

    @server.tool()
    def verify_recorded_tool(contract_filename: str, observations_filename: str) -> dict:
        """Verify selected recorded observations; never execute target code."""
        contract, contract_hash = read_json(selected(contract_filename))
        validate_contract(contract)
        observations, observations_hash = read_json(selected(observations_filename))
        rows = verify(contract, observations)
        return {"contract_sha256": contract_hash,
                "observations_sha256": observations_hash,
                "mode": "recorded", "case_count": len(rows),
                "discrepancies": [{"id": row["id"], "clause_id": row["clause_id"],
                                   "expected": row["expected"], "observed": row["observed"]}
                                  for row in rows if not row["match"]]}

    @server.tool()
    def assess_change_tool(manifest_filename: str) -> dict:
        """Summarize a paired recorded change assessment from the selected roots."""
        report = assess(selected(manifest_filename), repo_root)
        return {"change_id": report["change_id"], "manifest_sha256": report["manifest_sha256"],
                "mode": report["mode"], "counts": report["counts"],
                "risk_flags": report["risk_flags"],
                "case_statuses": [{"id": row["id"], "status": row["status"]}
                                  for row in report["cases"]]}

    @server.tool()
    def retrieve_evidence_tool(filename: str) -> dict:
        """Summarize a selected local Passport; its origin is not authenticated."""
        report, digest = read_json(selected(filename))
        if not isinstance(report, dict) or report.get("kind") != "software_change_passport":
            raise ToolError("selected file is not a Software Change Passport")
        return {"report_sha256": digest, "kind": report["kind"],
                "change_id": report.get("change_id"), "risk_flags": report.get("risk_flags"),
                "origin": "selected local file; unauthenticated"}

    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, required=True)
    args = parser.parse_args()
    create_server(args.data_root, args.repo_root).run(transport="stdio")


if __name__ == "__main__":
    main()
