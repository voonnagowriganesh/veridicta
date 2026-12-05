"""Exercise product MCP tools through the official SDK stdio client."""

import asyncio
import json
from pathlib import Path
import sys
import tempfile

from mcp import Client, StdioServerParameters

from examples.change_assessment_demo import main as build_demo


ROOT = Path(__file__).resolve().parent.parent


async def run(data, repo):
    server = StdioServerParameters(
        command=sys.executable,
        args=["-B", "-m", "veridicta.mcp_server", "--data-root", str(data),
              "--repo-root", str(repo)], cwd=ROOT,
    )
    async with Client(server) as client:
        names = sorted(tool.name for tool in (await client.list_tools()).tools)
        assert names == ["assess_change_tool", "generate_scenarios_tool",
                         "retrieve_evidence_tool", "validate_contract_tool",
                         "verify_recorded_tool"], names
        calls = [
            ("validate_contract_tool", {"filename": "baseline-contract.json"}),
            ("generate_scenarios_tool", {"filename": "baseline-contract.json"}),
            ("verify_recorded_tool", {"contract_filename": "baseline-contract.json",
                                      "observations_filename": "baseline-observations.json"}),
            ("assess_change_tool", {"manifest_filename": "original-manifest.json"}),
        ]
        results = [await client.call_tool(name, args) for name, args in calls]
        assert not any(result.is_error for result in results)
        decoded = [json.loads(result.content[0].text) for result in results]
        assert decoded[0]["valid"] is True
        assert decoded[1]["scenario_count"] > 0
        assert len(decoded[2]["discrepancies"]) == 1
        assert decoded[3]["counts"]["new_regression"] == 1
        evidence = await client.call_tool("retrieve_evidence_tool", {"filename": "passport.json"})
        assert not evidence.is_error
        assert json.loads(evidence.content[0].text)["kind"] == "software_change_passport"
        rejected = {}
        for label, name, args in (
            ("path_escape", "validate_contract_tool", {"filename": "../AGENTS.md"}),
            ("malformed", "assess_change_tool", {"manifest_filename": 42}),
            ("execution", "run", {"target": "trusted_targets.py"}),
        ):
            try:
                rejected[label] = (await client.call_tool(name, args)).is_error
            except Exception:
                rejected[label] = True
        assert all(rejected.values()), rejected
        print({"tool_count": len(names), "recorded_discrepancies": len(decoded[2]["discrepancies"]),
               "new_regressions": decoded[3]["counts"]["new_regression"],
               "rejected": rejected})


def main():
    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory) / "demo"
        build_demo(output)
        asyncio.run(run(output / "data", output / "repo"))


if __name__ == "__main__":
    main()
