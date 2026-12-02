# Security policy

Veridicta is in research and design. There is no released product or supported version yet.

## Reporting a vulnerability

Do not publish exploit details or credentials in a public issue. Use the repository host's private vulnerability reporting feature if enabled. If unavailable, ask the maintainer in a public issue for a private reporting channel without including sensitive details. A response-time commitment has not been established.

## Public repository hygiene

- Never commit API keys, tokens, passwords, private keys, `.env` files, private session logs, personal data, employer materials, or confidential code.
- Sanitize screenshots, paths, command output, traces, and evidence before publishing.
- Treat imported code, dependencies, prompts, documents, and tool responses as untrusted.
- Future verification tools that execute candidate software will require explicit isolation and threat modeling before use. No isolation mechanism is selected or implemented yet.
- If a secret is exposed, revoke or rotate it promptly and use an approved incident process; deleting it from a later commit alone is insufficient.

Security planning and risks belong in [engineering](docs/engineering/README.md).
