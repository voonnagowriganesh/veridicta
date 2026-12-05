# Project state

Updated: 2026-12-05 (Asia/Calcutta). Source of truth for resuming after a context reset.

## Identity and constraints

Veridicta aims to provide local-first, evidence-driven business intent assurance and adversarial software verification. The target is a practical 28-day solo-developer, free and open-source MVP that can run on ordinary hardware, starting with the available Windows laptop. Avoid mandatory paid inference, proprietary inputs, exposed secrets, and unsupported claims. The existing license is Apache 2.0.

## Current status

- This Windows laptop fetched all remote branches and fast-forwarded `docs/project-foundation` to `168645f` on 2026-12-05; `master` matched `origin/master`. Subsequent work is local and uncommitted. See [Gate results](docs/research/OPTION_B_FEASIBILITY.md#2026-12-05-windows-pilot-update) and accepted [ADR-0002](docs/architecture/ADR-0002-option-b-integration-proposal.md). The deterministic Git, paired-recording, invariant, evidence/fix and MCP stdio pilots passed. Qwen3 4B produced 10/12 correct classifications and 12/12 line references on one synthetic local model run, missing two ambiguities. The developer reviewed one synthetic HTML report successfully, reviewed the architecture document, authorized further product work, and estimated 8–12 focused hours/week through the product target.
- **Conditional Option B approved (2026-12-03).** Option A is the release floor. See the [feasibility record](docs/research/OPTION_B_FEASIBILITY.md) and [ADR-0002](docs/architecture/ADR-0002-option-b-integration-proposal.md) for the phased architecture. The developer requested continued development on this Windows laptop. No business rule or P0 scope cut was approved.
- **DEV-003/004 initial integration (2026-12-05):** the [change-assessment engine](veridicta/change.py) pairs baseline and candidate recorded outcomes against separately approved contract versions, requires explicit expected-change attestations, checks Git scope and provenance declarations, preserves unknowns and hashes, and emits a static [Passport](veridicta/passport.py). A fix check retains original and fixed reports. The [synthetic demo](examples/change_assessment_demo.py), two-domain tests and optional [MCP adapter](veridicta/mcp_server.py) run locally. These records do not authenticate the observation producer or execute unknown code. Real approved-policy review, sequential invariant integration, external MCP client check and release readiness remain open.
- Phase 0: repository foundation and official-form reconciliation under `GOV-001` through `GOV-004` completed; the developer approved commit and push on 2026-12-03. Verify publication state from Git.
- Product implementation: `IN_PROGRESS`. DEV-001 now validates versioned contracts and verifies recorded observations through the local CLI. Phase 1 research and scope selection: `COMPLETED` on 2026-12-03 under `RES-001`, `POC-001`, and `POC-002`. [MVP baseline](docs/requirements/MVP_SCOPE.md) and [ADR-0001](docs/architecture/ADR-0001-first-release-boundary.md) select a local Python 3.11+ contract-to-evidence workflow. DEV-002 adds deterministic scenarios, sampled clause coverage, trusted Python execution, and replay. Windows verification and a local zipapp smoke test passed. Windows is the first release target. The Windows release-candidate checks are recorded; stakeholder review and versioned publication remain pending. macOS validation is deferred.
- The developer supplied original [project-submission form instructions](competition/COMPETITION_RULES.md), which establish 18 mandatory requirements and four encouraged additions in the [compliance matrix](competition/COMPLIANCE_MATRIX.md). The form was not independently checked online. Separate original announcement, full rulebook (if any), and judging criteria remain pending; the 30/25/20/15/10 weights remain provisional.
- Workshop attendance: **2026-11-28**; project initiation: **2026-12-02** (developer-confirmed). Estimated form-derived submission date: **2026-12-28**; official cutoff time and zone `UNKNOWN`. **Hard internal submission deadline: 2026-12-27**. Product work target: 2026-12-24; review/test/docs/readiness: 2026-12-25–26; submit 2026-12-27. See [roadmap](docs/ROADMAP.md) and [risks](docs/engineering/RISK_REGISTER.md).
- Phase 0 approval applied to Phase 0 only. The developer separately authorized Phase 1, requested a Phase 1 push, and asked for completion and cross-laptop continuity. No default-branch merge is claimed.
- Foundation commit `07b46d3` was pushed to `origin/docs/project-foundation` on 2026-12-03. The branch tracks `origin/docs/project-foundation`; inspect Git for later commits and current sync status.
- Phase 1 research and trusted synthetic probe were published in commit `562de09` to `origin/docs/project-foundation` on 2026-12-03. The branch matched its remote after that push. This is not a product release, scope decision, or default-branch merge.
- Phase 1 completion, MVP scope baseline, ADR-0001 and cross-laptop handoff were published in commit `7c48c0b` to `origin/docs/project-foundation` on 2026-12-03. Local `HEAD` and the remote-tracking ref matched after the push. This is still a research publication, not a runnable product or default-branch merge.

## Decisions and assumptions

- Apache 2.0 `LICENSE` is preserved.
- Proposed capabilities are hypotheses, not commitments or implemented features.
- The eight lifecycle stages are evidence categories. Templates alone do not complete a stage.
- Official requirements must retain source provenance and take precedence over internal engineering goals for competition compliance. Record discrepancies rather than silently rewriting either.
- Prioritize the mandatory runnable product, tests, evidence, setup, and privacy/security review before optional capabilities. Do not trade core functionality or mandatory compliance for optional features.
- Phase 1 [gate](docs/research/PHASE1_GATE.md), [comparison](docs/research/COMPETITOR_COMPARISON.md), [feasibility record](docs/research/PHASE1_FEASIBILITY.md), [MVP baseline](docs/requirements/MVP_SCOPE.md), and [ADR-0001](docs/architecture/ADR-0001-first-release-boundary.md) define the selected first-release boundary and its evidence. Developer-supplied discount/refund rules and stakeholder roles are illustrative research inputs, not approved policies or a domain restriction.
- The first release excludes unknown-code execution, concurrent refund scheduling, mandatory inference, and broad multi-language integrations. These are explicit scope decisions, not claims that the underlying problems are solved. Detailed Phase 2 architecture is still open.

## Where to resume

1. Read [AGENTS.md](AGENTS.md), inspect `git status`, and review the assigned task.
2. Review [tasks](docs/TASKS.md), [roadmap](docs/ROADMAP.md), [compliance matrix](competition/COMPLIANCE_MATRIX.md), [evidence pack](competition/evidence-pack/README.md), and [risk register](docs/engineering/RISK_REGISTER.md).
3. Read the [Phase 1 gate](docs/research/PHASE1_GATE.md), [MVP scope](docs/requirements/MVP_SCOPE.md), [ADR-0001](docs/architecture/ADR-0001-first-release-boundary.md), [feasibility record](docs/research/PHASE1_FEASIBILITY.md), and [daily log](competition/DAILY_PROGRESS.md). The experimental probe is research code, not the product.
4. Continue `DEV-003` on this laptop: review the generated Passport with the developer, integrate and test a bounded sequential invariant, and measure a controlled two-domain corpus against a manual workflow. Keep `DEV-004` optional and bounded; do not promote model drafts after the two ambiguity misses without a held-out review. `GOV-005` remains open.

## Clone and continue from another laptop

This is the **single tracked handoff document**. The current working branch is `docs/project-foundation`, tracking `origin/docs/project-foundation`. On another laptop, clone that branch:

```sh
git clone --branch docs/project-foundation https://github.com/voonnagowriganesh/veridicta.git
cd veridicta
git status --short --branch
```

If the repository already exists on that laptop, first inspect `git status --short --branch` and preserve any local changes. On a clean checkout, use:

```sh
git fetch origin
git switch docs/project-foundation
git pull --ff-only origin docs/project-foundation
git status --short --branch
```

A fresh clone or pull restores committed source, examples, tests, and records. Recreate machine-local tooling as needed. From the repository root, verify the checkpoint with Python 3.11+:

```sh
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s experiments -v
python -B -m veridicta validate examples/leave-contract.json
python -B -m veridicta verify examples/leave-contract.json examples/leave-observations.json
```

Expected results are seven product tests, five research tests, a successful contract validation, and an intentional verification exit code of 1 with one discrepancy under `L-OVER-BALANCE`. See the [test evidence](competition/lifecycle/04-TEST.md). Switching laptops uses a Git pull on the working branch. A pull request is for review or merging branches.

Read `AGENTS.md`, this file, [tasks](docs/TASKS.md), [roadmap](docs/ROADMAP.md), [scope](docs/requirements/MVP_SCOPE.md), [compliance](competition/COMPLIANCE_MATRIX.md), and the [evidence pack](competition/evidence-pack/README.md). Recalculate remaining dates before work. After updating from the other laptop, commit and push reviewed changes to the same branch. Back on this laptop, inspect its local status and use `git pull --ff-only origin docs/project-foundation` on a clean checkout before resuming. If either checkout has local changes, reconcile them first; never discard them to force a pull. The default branch may not contain this work until a merge is approved. Local `.venv` and optional Hypothesis installation are ignored and must be recreated as needed; the first-release runtime baseline requires Python 3.11+ with no mandatory model. Keep machine-specific credentials, private form responses, and raw session logs outside the public repository.
