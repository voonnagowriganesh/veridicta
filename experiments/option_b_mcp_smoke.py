"""Run the optional MCP 2.3.0 stdio interoperability pilot."""

import asyncio
import json
from pathlib import Path
import sys

from mcp import Client, StdioServerParameters


ROOT = Path(__file__).resolve().parent.parent


async def main():
    server = StdioServerParameters(
        command=sys.executable,
        args=["-B", "-m", "experiments.option_b_mcp_server"],
        cwd=ROOT,
    )
    async with Client(server) as client:
        tools = await client.list_tools()
        names = sorted(tool.name for tool in tools.tools)
        expected = ["generate_scenarios_tool", "retrieve_evidence_tool",
                    "validate_contract_tool", "verify_recorded_tool"]
        assert names == expected, names
        valid = await client.call_tool("validate_contract_tool", {"contract_name": "leave"})
        scenarios = await client.call_tool("generate_scenarios_tool", {"contract_name": "leave"})
        evidence = await client.call_tool("retrieve_evidence_tool", {"evidence_id": "leave-recorded"})
        verification = await client.call_tool("verify_recorded_tool", {
            "contract_name": "leave", "evidence_id": "leave-recorded"})
        assert not any(r.is_error for r in (valid, scenarios, evidence, verification))
        decoded = [json.loads(r.content[0].text) for r in
                   (valid, scenarios, evidence, verification)]
        assert decoded[0]["valid"] is True
        assert decoded[1]["scenario_count"] > 0
        assert decoded[2]["mode"] == "recorded"
        assert decoded[3]["discrepancies"] == 1
        assert decoded[3]["finding_clauses"] == ["L-OVER-BALANCE"]
        rejected = {}
        for label, name, args in (
            ("disallowed_path", "validate_contract_tool", {"contract_name": "../../AGENTS.md"}),
            ("malformed_arguments", "verify_recorded_tool", {"contract_name": 42}),
            ("execution_selection", "run", {"target": "examples/trusted_targets.py"}),
        ):
            try:
                result = await client.call_tool(name, args)
                rejected[label] = bool(result.is_error)
            except Exception:
                rejected[label] = True
        assert all(rejected.values()), rejected
        print({"sdk": "mcp==2.3.0", "transport": "stdio", "tool_count": len(names),
               "recorded_discrepancies": decoded[3]["discrepancies"],
               "rejected": rejected})


if __name__ == "__main__":
    asyncio.run(main())
