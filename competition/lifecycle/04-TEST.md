# 04 — Test

Stage status: `IN_PROGRESS` for synthetic experiment tests. No product tests or benchmarks exist. Phase 0 documentation validation is recorded under Document and Review.

Organizer mapping: `CMP-009`, `CMP-010`. Executable product tests and observed results are mandatory evidence; a test plan alone is insufficient. Protect the 2026-12-25–26 final validation window.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; output artifacts; test environment and commands; actual results and failures; findings and limitations; associated Git commit; PR reference; evidence links; human approval status. Identify the oracle, reproducibility conditions, and gaps. A passing check is not proof of bug-free software.

## POC-001 — synthetic controls and replay

Objective: check contract evaluation, known-correct and seeded-defect controls, report stability, and malformed-contract rejection. Capability: test generation and terminal execution. Environment: Python 3.11.8 on this Windows session. Command: `python -B -m unittest discover -s experiments -p 'test_*.py' -v`. Result: four tests passed; the probe printed zero discrepancies for both correct controls, two discount threshold discrepancies and one refund receipt discrepancy for seeded defects. Oracle: manually authored synthetic contract rules; replay re-invokes the trusted function with the reported input. Limits: no user-approved oracle, real defect benchmark, target Mac run, or safe untrusted-code runner. [Detailed result](../../docs/research/PHASE1_POC_RESULT.md). Commit/PR: pending Phase 1 publication. Human approval: Phase 1 work and push authorized.
