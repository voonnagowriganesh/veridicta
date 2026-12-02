# Engineering workspace

Status: governance outline; product-specific standards await architecture and stack decisions.

Current deadline and delivery sequence: [roadmap](../ROADMAP.md). Active risks: [risk register](RISK_REGISTER.md).

## Development and review

Use focused branches, Conventional Commits, task-linked PRs, explicit acceptance criteria, and the [definition of done](../../CONTRIBUTING.md). Keep a separate review pass with findings and disposition. For solo work, label self-review honestly. Preserve regression evidence and maintain the [changelog](../../CHANGELOG.md) when releases begin.

## Plans and records to develop

| Topic | Required evidence before implementation or release |
| --- | --- |
| Security and threat model | Assets, trust boundaries, attacker actions, prompt/tool injection, candidate-code execution risks, mitigations, residual risk |
| Test strategy | Unit, integration, property/stateful, differential, concurrency, mutation, regression, and replay tests where relevant; oracle credibility |
| Benchmark strategy | Public-safe cases, baseline, metrics, reproducible setup, known bias, no invented results |
| Deployment strategy | Local installation, isolation, CI, versioning, release checks, rollback and support limits |
| Technology evaluation | Alternatives, licensing, hardware fit, runtime cost, maintenance, decision evidence |
| Dependency and model licensing | Version, source, license, compatibility, redistribution and inference terms |
| Risk register | Risk ID, likelihood, impact, mitigation, owner, trigger, status |
| Known limitations | Observed gaps, affected scenarios, severity, workaround, evidence |

Public evidence must be sanitized. Secrets and raw private Codex session logs never belong in the repository. See [SECURITY.md](../../SECURITY.md).
