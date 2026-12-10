# 02 — Plan

**RES-003.** Conditional B and the Option A floor were approved by the developer. See [feasibility gates, effort and dependencies](../../docs/research/OPTION_B_FEASIBILITY.md). Architecture remains open.

2026-12-10 plan: the successful Windows prerelease remains the release floor; the current source branch has passing hosted CI, and the new one-command demo is validated locally but awaits hosted CI after publication approval. Prioritize clean package/versioning, current-source privacy/license/link review, complete public evidence and the final submission decision during the remaining 14 calendar days. Local AI quality, third-party MCP desktop integration and semantic clause-to-code mapping remain P1; do not displace P0 ship/submission gates. The [critical path](../../docs/ROADMAP.md) does not imply approval to publish or submit.

2026-12-08 plan checkpoint: preserve the public Windows `v0.1.0rc1` release floor, complete the genuine policy/source/Git/behavior Passport handoff, then seek human review of the policy-to-code association and joined report. The [source/Git increment](../../docs/research/PROMO002_SOURCE_GIT_BINDING_2026-12-08.md) completes byte-level scope checks but cannot authenticate producer identity or prove that post-execution Git commits were run. Sixteen calendar days remain after today to the December 24 product target and 19 to the December 27 internal deadline; official cutoff time/zone `UNKNOWN`.

Stage status: `IN_PROGRESS`. This records Phase 0 planning and initial Phase 1 feasibility planning.

Organizer mapping: `CMP-003`, `CMP-004`, and `CMP-010`. The developer confirmed attendance on 2026-11-28 and the [internal roadmap](../../docs/ROADMAP.md); official cutoff time/zone remain unknown. Product architecture and MVP plan await feasibility evidence and a scope decision.

| Field | GOV-001 record |
| --- | --- |
| Task ID / objective | `GOV-001` — organize minimal governance, documentation, and evidence for a solo project |
| Codex capabilities used | Planning; documentation |
| Input artifacts | Phase 0 assignment; repository inspection |
| Output artifacts | [documentation map](../../docs/README.md); [task tracker](../../docs/TASKS.md); [project state](../../PROJECT_STATE.md) |
| Actual validation | Cross-link check found zero broken local links in 29 Markdown files; scope and statuses reviewed |
| Findings / limitations | Architecture, stack, MVP, and Phase 1 research deliberately unselected |
| Git commits / PR | None for Phase 0 |
| Evidence links | [evidence index](../EVIDENCE_INDEX.md) |
| Human approval status | Phase 0 task authorized; Phase 1 pending explicit approval |

Future entry template: task ID; objective; capabilities used; input/output artifacts; actual validation and result; findings/limitations; commit/PR; evidence links; human approval status.

## RES-001 — feasibility plan

Objective: constrain the product decision to the remaining delivery window. Capabilities: research synthesis, planning, documentation. Inputs: [initial discovery](../../docs/research/PHASE1_DISCOVERY.md), [roadmap](../../docs/ROADMAP.md), risk register. Output: candidate contract-to-counterexample workflow, explicit exclusions, and observable gates for user validation, deterministic behavior, isolation, portability, and benchmark quality. Result: scope remains a hypothesis; `POC-001` was queued. Limitations: no proof of feasibility or human demand. Commit/PR: none. Human approval: Phase 1 authorized 2026-12-03; no ADR accepted.

## RES-001 — Phase 1 scope decision

Objective: choose a feasible first release while preserving domain-independent intent. Capabilities: research synthesis, planning, documentation. Inputs: [comparison](../../docs/research/COMPETITOR_COMPARISON.md), [feasibility](../../docs/research/PHASE1_FEASIBILITY.md), developer direction, deadline and competition requirements. Outputs: [MVP baseline](../../docs/requirements/MVP_SCOPE.md), accepted [ADR-0001](../../docs/architecture/ADR-0001-first-release-boundary.md), [Phase 1 gate](../../docs/research/PHASE1_GATE.md), Phase 2 tasks. Result: local contract-to-evidence workflow with recorded observations and explicitly trusted Python target selected; unknown-code execution, concurrency scheduling and mandatory inference excluded from first release. Limit: target Mac and stakeholder review are Phase 2 release gates, not completed results. Commit: `7c48c0b`; PR: none. Human authorization: developer instructed completion of Phase 1.

## GOV-004 — deadline and delivery planning

Objective: translate confirmed workshop and internal milestone dates into a delivery sequence without selecting the MVP prematurely. Capabilities: planning, documentation, terminal execution. Inputs: developer-confirmed dates and original form text. Outputs: [roadmap](../../docs/ROADMAP.md), [risk register](../../docs/engineering/RISK_REGISTER.md), [task tracker](../../docs/TASKS.md). Validation: one calendar month from 2026-11-28 gives estimated date 2026-12-28; 22 calendar dates remain from 2026-12-03 through 2026-12-24 inclusive. Limitation: cutoff time/zone unknown; internal December 27 date offers only one calendar-date buffer. Commit/PR: none. Human approval: planning dates supplied; commit/push pending.

## RES-003 — Option B architecture proposal

On 2026-12-05, the [bounded gate evidence](../../docs/research/OPTION_B_FEASIBILITY.md#2026-12-05-windows-pilot-update), developer's 8–12-hour/week capacity, and [ADR-0002](../../docs/architecture/ADR-0002-option-b-integration-proposal.md) defined a reviewable integration order. Option A remains the release floor. The developer reviewed the ADR and requested phased product work on this laptop. No P0 cut or publication is authorized by this planning record. Commit/PR: none.

## RES-004 — two-domain controlled validation plan

The [research matrix](../../docs/research/REAL_WORLD_VALIDATION_2026-12-05.md) selected a lightweight accounting policy first and a separate commerce refund cap after reviewer approval. The [run plan](../../experiments/real_world/BEANCOUNT_OFFLINE_RUN_PLAN.md) specified pinned dependencies, offline container controls, independent cases, raw/normalized observation separation, seeded defect labeling and replay. Actual runs and measured limits are in the [execution record](../../docs/research/REAL_WORLD_EXECUTION_2026-12-05.md). As of December 5, 19 days remain until the December 24 product target and 22 until the December 27 hard internal submission; organizer cutoff time/zone remain unknown. Commit/PR: none.

## Conditional Option B remaining-work review

The [current implementation matrix](../../docs/research/OPTION_B_STATUS_2026-12-06.md) maps 15 capabilities to code, dependencies, acceptance criteria and estimated remaining hours. On December 6, 18 days remain after today to the December 24 product target and 21 to the December 27 internal deadline; at 8–12 focused hours per week, about 21–31 hours remain before the product target. The combined Option B work exceeds that capacity, so the critical path protects the runnable Option A floor. No P0 cut, release or organizer cutoff assumption is approved. Commit/PR: local, uncommitted.
