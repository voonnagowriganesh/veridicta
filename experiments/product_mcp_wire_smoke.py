"""Exercise the product MCP stdio server with a dependency-free JSON-RPC client."""

import asyncio
import json
from pathlib import Path
import sys
import tempfile

from examples.change_assessment_demo import main as build_demo


ROOT = Path(__file__).resolve().parents[1]


async def exchange(process, message):
    process.stdin.write((json.dumps(message, separators=(",", ":")) + "\n").encode())
    await process.stdin.drain()
    if "id" not in message:
        return None
    while True:
        line = await asyncio.wait_for(process.stdout.readline(), timeout=15)
        if not line:
            raise RuntimeError("MCP server closed stdout before its response")
        response = json.loads(line)
        if response.get("id") == message["id"]:
            return response


async def probe(data, repo):
    process = await asyncio.create_subprocess_exec(
        sys.executable, "-B", "-m", "veridicta.mcp_server",
        "--data-root", str(data), "--repo-root", str(repo), cwd=ROOT,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE)
    try:
        initialized = await exchange(process, {"jsonrpc": "2.0", "id": 1,
            "method": "initialize", "params": {"protocolVersion": "2025-06-18",
            "capabilities": {}, "clientInfo": {"name": "veridicta-wire-smoke", "version": "1"}}})
        if "result" not in initialized:
            raise RuntimeError(f"MCP initialize failed: {initialized}")
        await exchange(process, {"jsonrpc": "2.0", "method": "notifications/initialized"})
        listed = await exchange(process, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = sorted(row["name"] for row in listed["result"]["tools"])
        expected_names = ["assess_change_tool", "generate_scenarios_tool", "retrieve_evidence_tool",
                          "validate_contract_tool", "verify_recorded_tool"]
        if names != expected_names:
            raise RuntimeError(f"unexpected MCP tool inventory: {names}")
        verified = await exchange(process, {"jsonrpc": "2.0", "id": 3,
            "method": "tools/call", "params": {"name": "verify_recorded_tool", "arguments": {
                "contract_filename": "baseline-contract.json",
                "observations_filename": "baseline-observations.json"}}})
        if verified.get("result", {}).get("isError"):
            raise RuntimeError(f"recorded verification failed: {verified}")
        payload = json.loads(verified["result"]["content"][0]["text"])
        if payload["mode"] != "recorded" or len(payload["discrepancies"]) != 1:
            raise RuntimeError("unexpected recorded-verification result")
        escaped = await exchange(process, {"jsonrpc": "2.0", "id": 4,
            "method": "tools/call", "params": {"name": "validate_contract_tool",
                                               "arguments": {"filename": "../AGENTS.md"}}})
        if not escaped.get("result", {}).get("isError", False) and "error" not in escaped:
            raise RuntimeError("MCP data-root traversal was not rejected")
        forbidden = await exchange(process, {"jsonrpc": "2.0", "id": 5,
            "method": "tools/call", "params": {"name": "run", "arguments": {"target": "x.py"}}})
        if not forbidden.get("result", {}).get("isError", False) and "error" not in forbidden:
            raise RuntimeError("MCP unexpectedly exposed an execution tool")
        print(json.dumps({"client": "stdlib_json_rpc_separate_process", "tool_count": len(names),
                          "recorded_discrepancies": len(payload["discrepancies"]),
                          "traversal_rejected": True, "execution_tool_rejected": True}, sort_keys=True))
    finally:
        process.stdin.close()
        try:
            await asyncio.wait_for(process.wait(), timeout=5)
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()


def main():
    with tempfile.TemporaryDirectory() as folder:
        output = Path(folder) / "demo"
        build_demo(output)
        asyncio.run(probe(output / "data", output / "repo"))


if __name__ == "__main__":
    main()
