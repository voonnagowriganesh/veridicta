# 04 — Test

Stage status: `IN_PROGRESS`. Research tests, product integration tests and synthetic measurements are recorded below. Phase 0 documentation validation is recorded under Document and Review.

Organizer mapping: `CMP-009`, `CMP-010`. Executable product tests and observed results are mandatory evidence; a test plan alone is insufficient. Protect the 2026-12-25–26 final validation window.

**RES-002 audit rerun (2026-12-03).** Seven product tests and five research tests passed. The probe benchmark took 1.079 seconds for 22,000 evaluations with 3,000 seeded discrepancies and 10,904 bytes of peak traced Python allocations. The [test audit](../../docs/requirements/PRODUCT_VISION_RECONCILIATION.md#3-implementation-and-test-audit) lists individual checks and limits. Developer review pending.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; output artifacts; test environment and commands; actual results and failures; findings and limitations; associated Git commit; PR reference; evidence links; human approval status. Identify the oracle, reproducibility conditions, and gaps. A passing check is not proof of bug-free software.

## POC-001 — synthetic controls and replay

Objective: check contract evaluation, known-correct and seeded-defect controls, report stability, and malformed-contract rejection. Capability: test generation and terminal execution. Environment: Python 3.11.8 on this Windows session. Command: `python -B -m unittest discover -s experiments -p 'test_*.py' -v`. Result: four tests passed; the probe printed zero discrepancies for both correct controls, two discount threshold discrepancies and one refund receipt discrepancy for seeded defects. Oracle: manually authored synthetic contract rules; replay re-invokes the trusted function with the reported input. Limits: no stakeholder-approved oracle, real defect benchmark, target Mac run, or safe untrusted-code runner. [Detailed result](../../docs/research/PHASE1_POC_RESULT.md). Commit: `562de09`; PR: none. Human approval: Phase 1 work and push authorized.

## POC-002 — cross-domain and local benchmark

Objective: test reused contract evaluator and measure a tiny local workload. Environment: Python 3.11.8 on this Windows session. Commands and output: [feasibility record](../../docs/research/PHASE1_FEASIBILITY.md). Five unit tests passed; the HR leave control had no discrepancy and the seeded defect had one. Two 22,000-evaluation runs took 0.786 and 0.936 seconds with `tracemalloc` peaks of 10,888 and 10,904 bytes. Those are traced Python allocations, not RSS or a Mac result. Oracle: synthetic contract clauses. Limits: no product test, real workload, target Mac benchmark, or untrusted-code execution. Commit: `7c48c0b`; PR: none. Human authorization: Phase 1 completion requested.

## DEV-001 recorded-observation checks

On Windows with Python 3.11.9, three CLI integration tests and five Phase 1 tests passed. The integration tests exercised repeatable output, a seeded discrepancy and corrected observations, missing or stale approval, unresolved rules, duplicate clauses, unsupported operators, and boolean input in an integer field. The sample returns exit code 1 and traces the discrepancy to `L-OVER-BALANCE`. See the [handoff commands](../../PROJECT_STATE.md#clone-and-continue-from-another-laptop). This entry records DEV-001; the current Windows release criteria are below.

## DEV-002 and TST-001 Windows checks

Windows with Python 3.11.9 passed seven product integration tests and five Phase 1 tests. Generated leave and discount controls produced zero discrepancies for the correct targets and one and two respectively for the seeded defects. The integration tests replayed one finding per domain and retested each against the correct target. They also confirmed exact threshold sampling, repeatable output, missed-clause reporting, and rejection before target loading when trust or approval is missing. A local zipapp smoke test verified exit codes 0, 1 and 2 and replayed the recorded leave discrepancy.

Windows is the first release target. On Windows build 26300 (AMD64) with Python 3.11.9, all seven product and five research tests passed again. A fresh zipapp detected both seeded discount discrepancies and exited 1. One instrumented run measured 0.0984 seconds for archive invocation and a peak process working set of 20,815,872 bytes, including the Python harness. This is a synthetic sample and a single timing. Have a stakeholder review the source clauses, resolved assumptions and report in one synthetic domain, then record their feedback before publication. Validate macOS before advertising macOS support.

## RES-003 Windows feasibility tests

On 2026-12-05, `python -B -m unittest discover -s experiments -p 'test_option_b_probe.py' -v` passed four tests covering Git rename and mapping categories, paired verdicts, a seeded sequential invariant, and fix identity rejection. The full suites passed seven product and nine research tests. The official MCP Python SDK 2.3.0 stdio smoke client passed four tools and three rejection checks. On a 12-clause local model rubric, Qwen2.5 0.5B and 1.5B matched only 2 and 3 classifications; Qwen3 4B matched 10 with all 12 source lines but missed two ambiguities. The 4B run took 120.742 seconds and peaked at 7,274,598,400 bytes working set. These single synthetic runs are not product validation or proof of manual time benefit. [Full result and limits](../../docs/research/OPTION_B_FEASIBILITY.md#2026-12-05-windows-pilot-update). Commit/PR: none.

## DEV-003/004 local integration checks

On this Windows laptop, `python -B -m unittest discover -s tests -v` passed 13 product tests, including six change-assessment tests over two synthetic domains. They cover paired status classification, explicit approval matching, unknowns, Git/path rejection, provenance mismatch visibility, fix identity and related-regression detection, deterministic output, and HTML escaping. The [synthetic demo](../../examples/change_assessment_demo.py) generated one approved change, one new regression, one persistent violation, one clean case and one missing observation; its fixed candidate passed recorded controls while retaining the pre-existing violation. A fresh zipapp ran `assess` and returned exit 1 for the original risk flags. The optional [official SDK client smoke](../../experiments/option_b_product_mcp_smoke.py) passed five tools and rejected traversal, malformed input and an execution request. These are synthetic recorded outputs; no producer authentication, real-policy oracle, external MCP client or release acceptance is claimed. Commit/PR: none.
