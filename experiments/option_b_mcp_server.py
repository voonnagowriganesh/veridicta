"""RES-003 Gate 5 local stdio pilot. Synthetic allow-listed data only."""

from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from veridicta.cli import read_json
from veridicta.contracts import validate_contract
from veridicta.scenarios import generate
from veridicta.verification import verify


EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
CONTRACTS = {"leave": "leave-contract.json", "discount": "discount-contract.json"}
OBSERVATIONS = {"leave": "leave-observations.json"}
mcp = MCPServer("Veridicta Gate 5 pilot")


def load_contract(name):
    if name not in CONTRACTS:
        raise ToolError("unknown synthetic contract")
    contract, digest = read_json(EXAMPLES / CONTRACTS[name])
    validate_contract(contract)
    return contract, digest


@mcp.tool()
def validate_contract_tool(contract_name: str) -> dict:
    """Validate one allow-listed synthetic contract and report its digest."""
    contract, digest = load_contract(contract_name)
    return {"contract_id": contract["id"], "contract_sha256": digest,
            "valid": True}


@mcp.tool()
def generate_scenarios_tool(contract_name: str) -> dict:
    """Generate bounded scenarios from one allow-listed synthetic contract."""
    contract, digest = load_contract(contract_name)
    report = generate(contract)
    return {"contract_sha256": digest, "scenario_count": len(report["scenarios"]),
            "clauses_without_scenarios": report["clauses_without_scenarios"]}


@mcp.tool()
def retrieve_evidence_tool(evidence_id: str) -> dict:
    """Retrieve the known synthetic observation artifact identity; no arbitrary file reads."""
    if evidence_id != "leave-recorded":
        raise ToolError("unknown synthetic evidence ID")
    rows, digest = read_json(EXAMPLES / OBSERVATIONS["leave"])
    return {"evidence_id": evidence_id, "observations_sha256": digest,
            "observation_count": len(rows), "mode": "recorded"}


@mcp.tool()
def verify_recorded_tool(contract_name: str, evidence_id: str) -> dict:
    """Verify known recorded observations without loading or running target code."""
    if contract_name != "leave" or evidence_id != "leave-recorded":
        raise ToolError("unsupported synthetic contract/evidence pairing")
    contract, contract_digest = load_contract(contract_name)
    rows, observations_digest = read_json(EXAMPLES / OBSERVATIONS["leave"])
    results = verify(contract, rows)
    return {"contract_sha256": contract_digest,
            "observations_sha256": observations_digest,
            "discrepancies": sum(not row["match"] for row in results),
            "finding_clauses": [row["clause_id"] for row in results if not row["match"]],
            "mode": "recorded"}


if __name__ == "__main__":
    mcp.run(transport="stdio")
