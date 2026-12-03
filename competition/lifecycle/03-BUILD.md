# 03 — Build

Stage status: `IN_PROGRESS` for a bounded Phase 1 research probe. No product implementation has begun. Governance documents are recorded under Document.

Organizer mapping: `CMP-002`, `CMP-006`, `CMP-007`, `CMP-010`. The [roadmap](../../docs/ROADMAP.md) targets product completion by 2026-12-24. The prototype is partial Build-stage evidence and does not satisfy runnable product source or release requirements.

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
