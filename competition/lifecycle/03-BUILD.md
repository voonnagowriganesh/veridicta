# 03 — Build

2026-12-10 `DEV-011/DEV-012`: Added `veridicta.workflow` for exact source/draft/approved-contract/mapping joins and two recorded-evidence modes. Added [`examples.workflow_demo`](../../examples/workflow_demo.py), which generates a synthetic Git-paired Passport in one command. It explicitly labels the fixture as recorded-only; no generated target code is executed and no human business approval is claimed. [Workflow evidence](../../docs/research/PRODUCT_WORKFLOW_2026-12-10.md), [demo result](../../docs/research/END_TO_END_WORKFLOW_DEMO_2026-12-10.md). Base source is pushed at `f74e553`; hosted run 48601017553 passed. The additional one-command demo and focused test have passed local validation but remain uncommitted and are not covered by that hosted run.

Stage status: `IN_PROGRESS`. Product CLI, paired change assessment, Passport and bounded MCP adapter have local implementations. Governance documents are recorded under Document.

Organizer mapping: `CMP-002`, `CMP-006`, `CMP-007`, `CMP-010`. The [roadmap](../../docs/ROADMAP.md) targets product completion by 2026-12-24. Local runnable source is partial Build-stage evidence; versioned release requirements remain open.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; output artifacts; actual validation commands and results; findings and limitations; associated Git commit; PR reference; evidence links; human approval status. Link requirements and ADRs where applicable. A template or generated code alone does not complete this stage.

## POC-001 — trusted synthetic contract probe

Objective: test whether explicit rule priority can yield a traceable discrepancy. Capabilities: code generation, terminal execution, debugging, documentation. Input: [Phase 1 candidate](../../docs/research/PHASE1_DISCOVERY.md). Output: [experiment](../../experiments/README.md) with two synthetic contracts and trusted correct/seeded-defect controls. Actual result: 11 cases, zero correct-control discrepancies, three seeded-defect discrepancies. Limitation: no candidate-code execution, generated cases, product integration, or accepted architecture. Commit: `562de09`; PR: none. Human approval: Phase 1 work and push explicitly authorized.

## POC-002 — unrelated fixture and comparison scripts

Objective: test whether the same research evaluator handles a non-commerce decision and compare existing generation. Capabilities: code generation and terminal execution. Output: [HR leave fixture and scripts](../../experiments/README.md), [feasibility record](../../docs/research/PHASE1_FEASIBILITY.md). Result: five-case leave rule produced no correct-control discrepancies and one seeded over-balance discrepancy; Hypothesis found the discount threshold at 10,000 cents. Limit: still a trusted synthetic probe, not product implementation or evidence of all-domain support. Commit: `7c48c0b`; PR: none. Human authorization: Phase 1 completion requested.

## DEV-001 recorded-observation CLI

The standard-library CLI validates schema version 1, checks a reviewer attestation for the contract version, and evaluates ordered rules against recorded observations. It emits clause provenance, the contract hash, inputs, and expected and observed outcomes. The [synthetic leave example](../../README.md#run-the-recorded-observation-example) reproduces a discrepancy for an over-balance request. No candidate code runs during this workflow.

Three CLI integration tests and five Phase 1 tests passed on Windows with Python 3.11.9. Deterministic generation, trusted-callable execution, and target Mac validation remain pending.

## DEV-002 deterministic scenarios and replay

The CLI samples integer boundaries and boolean values, reports which clauses lack a generated case, and accepts explicitly trusted local Python targets. Reports carry case-specific replay arguments and hashes for the contract and observations or target. The [README](../../README.md#generate-verify-and-replay) demonstrates two synthetic domains and how to retest a fix.

## RES-003 bounded Option B probes

On 2026-12-05, built isolated [synthetic Git, paired-recording, invariant and fix probes](../../experiments/option_b_probe.py), [four-tool MCP stdio pilot](../../experiments/option_b_mcp_server.py), and a [local reviewer fixture](../../experiments/option_b_review.html). These are research artifacts outside `veridicta/`; no production architecture or arbitrary-code execution surface was added. See [observations and limits](../../docs/research/OPTION_B_FEASIBILITY.md#2026-12-05-windows-pilot-update). Commit/PR: none. Human authorization: isolated feasibility experiments approved; architecture review pending.

## DEV-003/004 local integration

Under accepted [ADR-0002](../../docs/architecture/ADR-0002-option-b-integration-proposal.md), added a versioned change manifest, read-only Git scope inspection, paired baseline/candidate evaluation, case-level expected-change attestation, explicit unknowns, raw hashes, fix reassessment and escaped offline [Passport](../../veridicta/passport.py). The [CLI](../../veridicta/cli.py) exposes `assess` and `assess-fix`; the [synthetic generator](../../examples/change_assessment_demo.py) creates a reviewable fixture. The optional [MCP adapter](../../veridicta/mcp_server.py) exposes five bounded read-only tools through the SDK and no target-code runner. Inputs and outputs are local recorded data. Git IDs and producer declarations do not authenticate output provenance. See [test results](04-TEST.md). Commit/PR: none. Human authorization: further development requested on this laptop; publication not authorized.

## DEV-005 trusted pinned-source live validation

The [live engine](../../veridicta/live.py) reads the exact Python blobs at the manifest's Git commits, checks file type/path/size, and executes them only through the CLI's explicit `--trust-local-code` path. Both sides receive the same cases; the report identifies the commits, Git blobs, source hashes and mode. The [demo generator](../../examples/change_assessment_demo.py) supplies synthetic baseline, defective candidate and fixed target commits. The original/fixed reports reuse the deterministic Passport and fix comparison. This is a trusted local execution path with current-user permissions, not a third-party sandbox. See [test results](04-TEST.md). Commit/PR: none for this continuation.

## RES-004 — external adapters and evidence builders

Added reviewed [Beancount adapters, corpus, normalizer, seeded-image recipe and Passport builder](../../experiments/real_world/BEANCOUNT_OFFLINE_RUN_PLAN.md), plus a separate [promotion refund adapter and normalizer](../../experiments/real_world/promotion_refund_explore.py). Third-party code ran only in restricted Docker; Veridicta imported normalized observations via its existing `verify` command. The evidence scripts created [two public-safe Passports](../evidence-pack/real-world/) with source hashes, raw output, expected/observed values, replay and limits. This is validation tooling, not a general product unknown-code runner. Commit/PR: none; developer authorized controlled execution but not publication.

## DEV-005 / RES-004 imported external Passport

On 2026-12-06, added [versioned external import](../../veridicta/external.py) and [single-run escaped renderer](../../veridicta/passport.py). `import-external` reads pinned local artifacts, validates hashes, raw/normalized case links and typed nonexecuted states, applies the approved scalar contract, and records declared project/version/source/command/environment details. It executes no third-party code. The [rebuild script](../../experiments/real_world/render_external_imports.py) generated [product Passports](../evidence-pack/real-world/external_bc001_baseline.html) from the preserved Beancount and promotion recordings. Producer declarations and adapter meaning remain subject to human review. Commit/PR: none; publication not authorized.

## DEV-006 synthetic sequential trace

Added a distinct [versioned trace contract and checker](../../veridicta/trace.py) plus CLI `verify-trace`. It validates the full recorded event sequence, computes the approved cumulative amount, and returns the first failing prefix with contract and trace hashes. The [example policy](../../examples/synthetic-trace-contract.json) is synthetic and has no authority over the real-world contracts. It does not execute targets or claim concurrent safety. Paired revision integration and real-policy approval remain open.

## DEV-007 approved PROMO-002 integration

On 2026-12-08, `DEV-010` added read-only [Git source binding](../../veridicta/refund_evidence.py) and CLI arguments to the PROMO-002 fix Passport. A reviewed [source-context mapping](../../experiments/real_world/promo002_readme_context_mappings.json) attaches two public README spans while preserving the developer-approved contract as authority. The isolated [history builder](../../experiments/real_world/build_promo002_git_scope.py) records exact Windows executed source bytes, a seeded cap-bypass commit and restored original source in a source-only repository. The [public-safe export](../evidence-pack/real-world/promo002-source-git-scope.json) omits personal paths. The commits were created after execution; no Git commit execution or authenticated producer claim was added. [Full record](../../docs/research/PROMO002_SOURCE_GIT_BINDING_2026-12-08.md). This source/evidence increment was later pushed as `fa9ba57`; its publication addendum is recorded in the linked research report. The December 10 demo/test delta is separate and remains local.

The [approved v2 contract](../../experiments/real_world/promotion_refund_sequence_contract_v2.json) and [product verifier](../../veridicta/refund_sequence.py) add exact-cent sequential refund checks with six clause results per operation, separate invalid/unsupported/unknown states, and a three-way baseline/candidate/fix Passport through the CLI. The [execution record](../../docs/research/PROMO002_PRODUCT_VALIDATION_2026-12-06.md) links reviewed Docker runs and public-safe evidence. The original PROMO-002 draft and PROMO-001 evidence remain intact. Commit/PR: none; local changes only.

Reviewer-approved correction: the verifier now distinguishes last compliant cumulative state, the expected total at first failure, and an unavailable final expected total after divergence. The [Passport renderer](../../veridicta/passport.py) separates observation replay from actual Docker re-execution, explains modes, labels one seeded defect across two scenarios and identifies the restored original source. The [restricted runner](../../experiments/real_world/run_promo002.py) accepts bounded unique output tags for repeatable re-execution. The [validation record](../../docs/research/PROMO002_REVIEWER_APPROVAL_2026-12-06.md) contains actual results and remaining limits. No product trust boundary was relaxed. The developer subsequently authorized this source/evidence Git push; release publication remains separate.

The next bounded Option B increment added [source intake](../../veridicta/intake.py) to the product CLI. It reads local UTF-8 text only, preserves source SHA-256 and line ranges, flags heuristic ambiguity words and emits an unapproved, nonexecutable draft. It neither invokes a model nor grants contract authority. The pinned public promotion-engine README was processed with 51 text blocks and one flagged block; blocks include headings/examples and need human clause selection. The [status matrix](../../docs/research/OPTION_B_STATUS_2026-12-06.md) keeps the remaining handoff and AI adapter open.

On 2026-12-07, `DEV-008` added the [source-link module](../../veridicta/source_link.py) and `link-requirements` CLI. It checks exact intake/source identity, approved contract status, clause/span IDs and locally attested reviewer reasons, then exposes unmapped clauses. An optional matching report can enter the PROMO-002 Passport. The [validation record](../../docs/research/SOURCE_LINK_INTEGRATION_2026-12-07.md) distinguishes this bounded integration from automatic drafting or semantic proof. Published in `fff7b13`; PR none.

`DEV-009` added a [bounded offline dashboard](../../veridicta/dashboard.py) that indexes existing product Passport classifications with local search and filters. It uses strict JSON input, file/count limits and HTML escaping; it does not re-evaluate contracts. [Local two-domain result](../../docs/research/OFFLINE_DASHBOARD_2026-12-07.md). Published in `fff7b13`; PR none.

After developer review on December 8, `DEV-009` changed the reusable dashboard to filter/search individual case rows while grouping by Passport; added semantic classification labels, separate invalid-state counts, active result/empty-state UI and generic optional full-report links. The [dashboard correction](../../docs/research/DASHBOARD_CASE_REVIEW_2026-12-08.md) remains outside the older public `v0.1.0rc1` release and does not alter the verification engine.
