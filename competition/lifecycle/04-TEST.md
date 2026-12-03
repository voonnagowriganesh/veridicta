# 04 — Test

Stage status: `IN_PROGRESS` for synthetic experiment tests. No product tests or benchmarks exist. Phase 0 documentation validation is recorded under Document and Review.

Organizer mapping: `CMP-009`, `CMP-010`. Executable product tests and observed results are mandatory evidence; a test plan alone is insufficient. Protect the 2026-12-25–26 final validation window.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; output artifacts; test environment and commands; actual results and failures; findings and limitations; associated Git commit; PR reference; evidence links; human approval status. Identify the oracle, reproducibility conditions, and gaps. A passing check is not proof of bug-free software.

## POC-001 — synthetic controls and replay

Objective: check contract evaluation, known-correct and seeded-defect controls, report stability, and malformed-contract rejection. Capability: test generation and terminal execution. Environment: Python 3.11.8 on this Windows session. Command: `python -B -m unittest discover -s experiments -p 'test_*.py' -v`. Result: four tests passed; the probe printed zero discrepancies for both correct controls, two discount threshold discrepancies and one refund receipt discrepancy for seeded defects. Oracle: manually authored synthetic contract rules; replay re-invokes the trusted function with the reported input. Limits: no stakeholder-approved oracle, real defect benchmark, target Mac run, or safe untrusted-code runner. [Detailed result](../../docs/research/PHASE1_POC_RESULT.md). Commit: `562de09`; PR: none. Human approval: Phase 1 work and push authorized.

## POC-002 — cross-domain and local benchmark

Objective: test reused contract evaluator and measure a tiny local workload. Environment: Python 3.11.8 on this Windows session. Commands and output: [feasibility record](../../docs/research/PHASE1_FEASIBILITY.md). Five unit tests passed; the HR leave control had no discrepancy and the seeded defect had one. Two 22,000-evaluation runs took 0.786 and 0.936 seconds with `tracemalloc` peaks of 10,888 and 10,904 bytes. Those are traced Python allocations, not RSS or a Mac result. Oracle: synthetic contract clauses. Limits: no product test, real workload, target Mac benchmark, or untrusted-code execution. Commit: `7c48c0b`; PR: none. Human authorization: Phase 1 completion requested.

## DEV-001 recorded-observation checks

On Windows with Python 3.11.9, three CLI integration tests and five Phase 1 tests passed. The integration tests exercised repeatable output, a seeded discrepancy and corrected observations, missing or stale approval, unresolved rules, duplicate clauses, unsupported operators, and boolean input in an integer field. The sample returns exit code 1 and traces the discrepancy to `L-OVER-BALANCE`. See the [handoff commands](../../PROJECT_STATE.md#clone-and-continue-from-another-laptop). The target Mac run and broader product checks remain under TST-001.

## DEV-002 and TST-001 Windows checks

Windows with Python 3.11.9 passed seven product integration tests and five Phase 1 tests. Generated leave and discount controls produced zero discrepancies for the correct targets and one and two respectively for the seeded defects. The integration tests replayed one finding per domain and retested each against the correct target. They also confirmed exact threshold sampling, repeatable output, missed-clause reporting, and rejection before target loading when trust or approval is missing. A local zipapp smoke test verified exit codes 0, 1 and 2 and replayed the recorded leave discrepancy.

For target validation, run the [release-candidate checks](../../README.md#build-and-check-a-release-candidate) and the two trusted controls on a 16 GB Apple Silicon machine. Record the macOS version, Python version, CPU and RAM details, wall time and peak process memory. Have a stakeholder review the source clauses, resolved assumptions and report in one synthetic domain. Record their feedback before the release decision.
