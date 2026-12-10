# Independent MCP wire-client check — 2026-12-08

Task `DEV-004`, lifecycle Build/Test/Automate. The [standard-library client](../../experiments/product_mcp_wire_smoke.py) launched the actual [product MCP server](../../veridicta/mcp_server.py) in a separate local stdio process. It did not use the MCP Python client SDK; the server used the already installed optional `mcp==2.3.0` package in the dedicated project `.venv` on Python 3.11.8. No package installation, network service, model or target-code execution was needed.

From the repository root:

```powershell
.\.venv\Scripts\python.exe -B -m experiments.product_mcp_wire_smoke
```

The command exited **0** and observed five tools, one recorded discrepancy, rejection of a `../AGENTS.md` data-root traversal, and rejection of an unexposed `run` tool. The client exchanged JSON-RPC initialize, initialized notification, tools/list and tools/call messages over stdio. The earlier [official SDK product smoke](../../experiments/option_b_product_mcp_smoke.py) also exited **0** when rerun, with the same five tools and the same three rejected cases (path escape, malformed arguments and missing execution tool). Both smokes create temporary synthetic Git/recorded evidence; no new real-policy MCP run is claimed.

This demonstrates independent wire-level interoperability with one local client implementation and confirms the server's bounded tool inventory. It does not prove compatibility with every desktop MCP client, authenticate clients, or give MCP permission to execute Python. The product's allow-listed data/repository roots and explicit execution boundary remain in force. The test uses the already installed optional dependency, so the standalone no-pip Windows `.pyz` release still does not include an MCP server runtime. This local experiment occurred after commit `d38a3fc` and is not yet published.
