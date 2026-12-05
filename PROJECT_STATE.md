# Project state

Updated: 2026-12-06 (Asia/Calcutta). Source of truth for resuming after a context reset.

## Identity and constraints

Veridicta aims to provide local-first, evidence-driven business intent assurance and adversarial software verification. The target is a practical 28-day solo-developer, free and open-source MVP that can run on ordinary hardware, starting with the available Windows laptop. Avoid mandatory paid inference, proprietary inputs, exposed secrets, and unsupported claims. The existing license is Apache 2.0.

## Current status

- **Published checkpoint (2026-12-06):** Commit `1d01650241283f8da78a6a3e7750a37fc45e731e` pushed the real-world validation, external import, synthetic live and sequential trace work to `origin/docs/project-foundation`. The push completed on this Windows laptop after 23 product and nine research tests, a 50-file local-link check, staged whitespace check and targeted public-safety scan. This is a branch checkpoint, not a versioned runnable release, default-branch merge or submission. Use Git to verify the current remote ref after any later work.
- **2026-12-06 external evidence integration:** [product import mode](veridicta/external.py) now checks pinned contract, raw output, normalized observation and adapter hashes, ties case IDs, classifies nonexecuted cases without a Boolean verdict, and emits an escaped single-run Passport. It imports the preserved BC-001 pristine and seeded runs plus PROMO-001: 10 compliant, 7 compliant/3 seeded violations, and 6 compliant, respectively. Four importer tests passed; the full product suite passed 23/23 and research suite 9/9. Hashes establish local file integrity, not authenticated upstream execution or adapter semantics. The original restricted Docker results remain in the [execution record](docs/research/REAL_WORLD_EXECUTION_2026-12-05.md). The developer authorized committing and pushing this checkpoint on December 6; inspect Git for publication state. As of December 6, 18 calendar days remain to the December 24 product target and 21 to the December 27 internal deadline, excluding today.
- **2026-12-06 sequential trace slice:** [DEV-006](veridicta/trace.py) adds a versioned, locally attested sequential sum-cap contract and a `verify-trace` CLI that reports the first failing prefix. The [fixture](examples/synthetic-trace-contract.json) is explicitly synthetic; no BC-001/PROMO-001 approval was extended. Ordered, single-resource traces do not prove concurrent safety or producer identity. Paired Git-change integration remains open.
- This Windows laptop fetched all remote branches and fast-forwarded `docs/project-foundation` to `168645f` on 2026-12-05; `master` matched `origin/master`. Commit `faa07be` subsequently published the first integration slice to `origin/docs/project-foundation`; inspect Git for later local work. See [Gate results](docs/research/OPTION_B_FEASIBILITY.md#2026-12-05-windows-pilot-update) and accepted [ADR-0002](docs/architecture/ADR-0002-option-b-integration-proposal.md). The deterministic Git, paired-recording, invariant, evidence/fix and MCP stdio pilots passed. Qwen3 4B produced 10/12 correct classifications and 12/12 line references on one synthetic local model run, missing two ambiguities. The developer reviewed one synthetic HTML report successfully, reviewed the architecture document, authorized further product work, and estimated 8–12 focused hours/week through the product target.
- **Conditional Option B approved (2026-12-03).** Option A is the release floor. See the [feasibility record](docs/research/OPTION_B_FEASIBILITY.md) and [ADR-0002](docs/architecture/ADR-0002-option-b-integration-proposal.md) for the phased architecture. The developer requested continued development on this Windows laptop. No business rule or P0 scope cut was approved.
- **DEV-003/004 initial integration (2026-12-05):** the [change-assessment engine](veridicta/change.py) pairs baseline and candidate recorded outcomes against separately approved contract versions, requires explicit expected-change attestations, checks Git scope and provenance declarations, preserves unknowns and hashes, and emits a static [Passport](veridicta/passport.py). A fix check retains original and fixed reports. The [synthetic demo](examples/change_assessment_demo.py), two-domain tests and optional [MCP adapter](veridicta/mcp_server.py) run locally. These records do not authenticate the observation producer or execute unknown code. Real approved-policy review, sequential invariant integration, external MCP client check and release readiness remain open.
- **DEV-005 / RES-004 continuation (2026-12-05):** a separate [live mode](veridicta/live.py) executes only explicitly trusted Python source from pinned synthetic Git commits on the same case set, with source hashes, a Passport and fix check. The developer authorized restricted real-world execution and approved `BC-001` plus the separate `PROMO-001` cap rule. The [execution record](docs/research/REAL_WORLD_EXECUTION_2026-12-05.md) shows actual upstream Beancount 3.2.3 and pinned promotion-engine refund-module runs: BC-001 baseline 10/10 matched, three artificial seeded violations detected and replayed, pristine fix 10/10 matched; PROMO-001 6/6 matched. [Passports](competition/evidence-pack/real-world/) preserve raw outputs, hashes, normalized observations, Veridicta verdicts and limits. Exploratory Beancount cases remain outside BC-001; historical upstream defect reproduction remains unrun. Pinned Oscar 4.2.1 source remains statically mapped, not executed.
- Commit `faa07be` published the prior local change-assurance slice to `origin/docs/project-foundation`; the branch matched its remote immediately after the push. Inspect Git for the current worktree status.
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
4. Continue on this laptop: review the [real-world Passports](competition/evidence-pack/real-world/) and [execution report](docs/research/REAL_WORLD_EXECUTION_2026-12-05.md), connect the new sequential trace to paired change/fix assessment, and complete human reviewer and Windows versioned-release checks. The external importer pins local evidence but cannot authenticate its producer; keep that limitation visible. Keep model drafts under human review after the two ambiguity misses. `GOV-005` remains open. The developer authorized commit and push of the December 6 checkpoint; future publication still follows the task's approval scope.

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
