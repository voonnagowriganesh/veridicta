# Optional Windows MCP bundle

This bundle exposes five local, recorded-evidence tools over MCP stdio. It is a source bundle for Python 3.11+ on Windows. It requires a separate install of the pinned `mcp==2.3.0` SDK and its dependencies. The regular [Windows CLI release](https://github.com/voonnagowriganesh/veridicta/releases/tag/v0.1.0rc2) works without that install.

## Set up

Extract the ZIP into a new directory. In PowerShell, change to that directory and run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-mcp.txt
.\.venv\Scripts\python.exe -m veridicta.mcp_server --data-root .\data --repo-root .
```

The last command is a stdio server: an MCP client should launch it and communicate over standard input and output. It will wait when started directly in a terminal. Configure an MCP client with the absolute path to `.venv\Scripts\python.exe`, arguments `-m veridicta.mcp_server --data-root <absolute extracted data directory> --repo-root <absolute extracted directory>`, and the extracted directory as its working directory. Keep both roots limited to files you intend that client to access.

The bundled `data` directory has a synthetic leave contract and recorded observations. The five tools validate a contract, summarize generated scenarios, verify recorded observations, assess a paired recorded change from a supplied manifest, and retrieve a local Passport summary. No target-code execution tool is exposed. The example contract's approval field is synthetic and does not authenticate a person. The server does not authenticate the origin of recorded observations or Passport files.

To check the archive's member hashes after extraction:

```powershell
Get-Content .\SHA256SUMS.txt
```

Compare the listed SHA-256 values with `Get-FileHash` for each file. The ZIP itself has a SHA-256 recorded in the release notes. Do not feed unknown local files to a client or grant a broader root than needed. See the [MCP source and limits](https://github.com/voonnagowriganesh/veridicta/blob/docs/project-foundation/veridicta/mcp_server.py) in the repository for implementation details.
