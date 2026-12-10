# 06 — Document

The developer approved the corrected dashboard scope on December 9. The [December 10 workflow checkpoint](../../docs/research/PRODUCT_WORKFLOW_2026-12-10.md), [reproducible judge walkthrough](../../docs/research/END_TO_END_WORKFLOW_DEMO_2026-12-10.md), [CI correction](../../docs/research/WINDOWS_CI_2026-12-10.md), and [local current-source bundle check](../../docs/research/WINDOWS_RELEASE_CANDIDATE_2026-12-10.md) document product modes, exact artifact identity, limitations, tests, hashes and the old-public-release distinction. Base source/evidence is pushed at `f74e553`; its hosted CI passed. The additional demo/test/docs changes are local: the final local suite passed 68/68 product and 9/9 research tests, and the link checker found 74 Markdown files with zero missing targets. They do not yet have hosted CI. Generated Passports and ZIPs stay ignored.

Stage status: `IN_PROGRESS`. Phase 0 is published; Phase 1 research and scope records are prepared. Product setup documentation remains for Phase 2.

The [December 8 case-level dashboard record](../../docs/research/DASHBOARD_CASE_REVIEW_2026-12-08.md) documents the reviewer-found defect, new classification/count semantics, optional report-link syntax, pinned browser-test dependency, actual browser/suite results and remaining recorded-evidence limit. The corrected local HTML is ignored and not yet part of a public release.

The 2026-12-08 [public-safe submission draft](../SUBMISSION_DRAFT_2026-12-08.md) and [readiness audit](../../docs/research/SUBMISSION_READINESS_2026-12-08.md) prepare project, evidence-pack and release links without private form fields. They separate the working branch from the older release tag and leave final submission approval/receipt open.

2026-12-08 `DEV-010`: [Source review](../../docs/research/PROMO002_SOURCE_REVIEW_2026-12-08.md), [actual source/Git binding and failed attempts](../../docs/research/PROMO002_SOURCE_GIT_BINDING_2026-12-08.md), [public-safe scope JSON](../evidence-pack/real-world/promo002-source-git-scope.json), task/status/lifecycle records and model/usage logs were updated. These are local changes pending publication authorization; the prior public release and its setup guide remain the working floor.

The [2026-12-07 source-link record](../../docs/research/SOURCE_LINK_INTEGRATION_2026-12-07.md) documents the command, test results, clean Windows bundle smoke and its local attestation limits. It keeps source/contract handoff separate from automatic semantic approval and public release.

The [public release record](../../docs/research/PUBLIC_RELEASE_2026-12-07.md), [release notes](../../docs/RELEASE_NOTES_0.1.0rc1.md) and [quickstart](../../docs/RELEASE_QUICKSTART.md) now document the actual Windows prerelease, digest, clean unauthenticated download and execution limits. Official competition submission remains open.

Organizer mapping: `CMP-008`, `CMP-010`–`CMP-013`, `CMP-015`. The [evidence pack](../evidence-pack/README.md) links these source-of-truth records; setup instructions must be validated against the future product.

| Field | GOV-001 record |
| --- | --- |
| Task ID / objective | `GOV-001` — establish repository, engineering, and competition governance |
| Codex capabilities used | Documentation; terminal execution |
| Input artifacts | Phase 0 assignment, initial README, Apache 2.0 license, Git metadata |
| Output artifacts | [README](../../README.md), [AGENTS](../../AGENTS.md), [project state](../../PROJECT_STATE.md), [documentation map](../../docs/README.md), [competition index](../EVIDENCE_INDEX.md) and linked records |
| Actual validation | 29 Markdown files / zero broken local links; `git diff --check` clean; secret-pattern/personal-path scan zero matches; status and product-claim consistency reviewed |
| Findings / limitations | Official rules unavailable. No product capability validated or implemented. |
| Git commits / PR | None for Phase 0 |
| Evidence links | [daily progress](../DAILY_PROGRESS.md); [Codex usage](../CODEX_USAGE_LOG.md); [model log](../MODEL_REASONING_LOG.md) |
| Human approval status | Phase 0 task authorized; commit/push pending explicit approval |

Future entry template: task ID; objective; capabilities used; input/output artifacts; actual validation and result; findings/limitations; commit/PR; evidence links; human approval status.

## GOV-002 — official-source intake refinement

Objective: preserve source provenance and distinguish official requirements from engineering goals. Capabilities: repository understanding, terminal execution, documentation. Inputs: developer clarification and existing competition records. Outputs: [rules](../COMPETITION_RULES.md), [judging criteria](../JUDGING_CRITERIA.md), [compliance matrix](../COMPLIANCE_MATRIX.md), and [task tracker](../../docs/TASKS.md). Validation: 29 Markdown files checked with zero broken local links; `git diff --check` clean; secret-pattern scan zero matches. Limitation: official documents have not been supplied, so every proposed weight remains unverified. Commit/PR: none. Human approval: governance update authorized; commit/push pending explicit approval.

## GOV-003 — provisional competition brief

Objective: preserve supplied workshop summary while keeping original organizer requirements distinct. Capabilities: targeted web research and documentation. Inputs: participant brief and organizer-owned public announcement. Outputs: [participant brief](../PARTICIPANT_BRIEF.md), [source register](../COMPETITION_RULES.md), [judging register](../JUDGING_CRITERIA.md). Validation: public announcement checked for competition and prize figures; 30 Markdown files checked with zero broken local links, `git diff --check` clean, secret-pattern scan zero matches. Limitation: detailed rules and weights remain unverified. Commit/PR: none. Human approval: brief supplied; commit/push pending.

## GOV-004 — official-form reconciliation

Objective: provide a public-safe judge entry and source-backed requirement map. Capabilities: documentation, planning, terminal execution. Inputs: developer-supplied original submission text and dates, earlier Phase 0 files. Outputs: [evidence-pack entry](../evidence-pack/README.md), [rules](../COMPETITION_RULES.md), [compliance matrix](../COMPLIANCE_MATRIX.md), [roadmap](../../docs/ROADMAP.md), and [risk register](../../docs/engineering/RISK_REGISTER.md). Validation: 22 unique CMP IDs (18 mandatory, four encouraged); 33 Markdown files/zero broken local links; `git diff --check` clean; secret/personal-path scan zero matches. Limitation: live form not independently checked; cutoff time/zone and judging weights unknown. Commit/PR: none. Human approval: changes authorized, commit/push pending.

## RES-001 — Phase 1 research and handoff

Objective: publish sourced research, decision and reproducible resumption steps. Capabilities: documentation and terminal validation. Outputs: [Phase 1 gate](../../docs/research/PHASE1_GATE.md), [MVP scope](../../docs/requirements/MVP_SCOPE.md), [ADR-0001](../../docs/architecture/ADR-0001-first-release-boundary.md), [single tracked handoff](../../PROJECT_STATE.md), updated [task tracker](../../docs/TASKS.md) and [evidence pack](../evidence-pack/README.md). Validation and limitations: [daily progress](../DAILY_PROGRESS.md); target Mac and stakeholder review remain Phase 2 gates. Commit: `7c48c0b`; PR: none. Human authorization: Phase 1 completion requested.

## RES-004 — reproducible external-run record

The [research map](../../docs/research/REAL_WORLD_VALIDATION_2026-12-05.md), [actual execution report](../../docs/research/REAL_WORLD_EXECUTION_2026-12-05.md), [offline run instructions](../../experiments/real_world/BEANCOUNT_OFFLINE_RUN_PLAN.md) and [two Passports](../evidence-pack/real-world/) record policy clauses, exact artifacts, commands, inputs, actual outputs, normalized observations, metrics and limits. Historical defect reproduction is explicitly unavailable. Documentation remains local and uncommitted. Commit/PR: none.

## DEV-007 approved sequential product record

The [PROMO-002 execution and feature-status report](../../docs/research/PROMO002_PRODUCT_VALIDATION_2026-12-06.md), [CLI instructions](../../README.md#verify-an-approved-real-refund-sequence), [approved contract](../../experiments/real_world/promotion_refund_sequence_contract_v2.json) and [evidence pack](../evidence-pack/real-world/promo002-change-passport.json) connect authority, observed behavior, per-clause product verdicts, replay, security limits, remaining P0/P1 work and deadline. Commit/PR: none.

The [reviewer approval and correction record](../../docs/research/PROMO002_REVIEWER_APPROVAL_2026-12-06.md) now links exact run/replay results, dependency and license review, privacy checks and state-field semantics. The [Option B status matrix](../../docs/research/OPTION_B_STATUS_2026-12-06.md) lists evidence, remaining effort, dependencies and acceptance for each approved capability; the [release quickstart](../../docs/RELEASE_QUICKSTART.md) remains recorded-observation only. Current documentation is local and uncommitted. Public release setup and organizer cutoff time/zone remain unresolved.

The [README intake guide](../../README.md#intake-a-public-requirement-source) documents the new offline, nonauthoritative draft command and its source/approval boundary. The [Option B matrix](../../docs/research/OPTION_B_STATUS_2026-12-06.md) records the measured pinned public README intake and the remaining reviewer-selection and model-adapter tasks. The Windows quickstart still documents recorded-observation verification; its source code and no-pip build include the intake command, which was smoke-tested separately.
