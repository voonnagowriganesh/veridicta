# Contributing

Veridicta is in research and design. Discuss scope against [tasks](docs/TASKS.md) and [requirements](docs/requirements/README.md) before adding product code. Keep contributions public-safe and limited to approved work.

## Workflow

1. Start from an issue or task ID with objective, acceptance criteria, and validation requirements.
2. Use a branch such as `docs/GOV-001-foundation`, `research/RES-001-discovery`, or `feat/DEV-001-cli`. Avoid committing directly to the default branch.
3. Make focused changes. Update requirement traceability, decisions, tests, documentation, and evidence as applicable.
4. Run relevant checks, inspect the diff, and scan added content for secrets and private data.
5. Use Conventional Commits, for example `docs(governance): establish Phase 0 foundation`.
6. Open a PR describing task IDs, acceptance criteria, actual validation, limitations, security review, and evidence links. Request independent review when available; for solo work, perform and record a separate self-review pass without claiming independence.

## Definition of done

Acceptance criteria are met; relevant regression and security checks pass or failures are documented; evidence is reproducible and sanitized; documentation, state, task tracker, and lifecycle logs reflect actual work; the diff has been reviewed. A PR is merged or a release is published only under the applicable approval policy. See [engineering standards](docs/engineering/README.md).

## Releases

Use versioned tags and a [changelog](CHANGELOG.md) after a working product exists. Record known limitations and validation evidence. No release is currently planned or claimed.
