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

## DEV-005 controlled synthetic live checks

The new [live integration tests](../../tests/test_live.py) passed on Windows. The generated baseline/candidate Git blobs received the same five cases: one approved change, two clean, one new regression and one persistent violation. The original CLI exit was 1; the fixed CLI exit was 0 with the new regression resolved and the persistent violation still visible. A missing trust flag returned usage exit 2; a parent-traversal target was rejected; editing a worktree source after the commit left the pinned result unchanged and raised `dirty_worktree`. The generated [live HTML Passport](../../README.md#controlled-live-change-validation) identifies the execution mode and source hashes. This verifies the synthetic trusted path. The separately approved real external execution is recorded below.

## RES-004 real-world implementation results

The [actual execution record](../../docs/research/REAL_WORLD_EXECUTION_2026-12-05.md) documents Beancount 3.2.3 baseline 10/10 matched, a labeled comparator bypass detected in three cases, a pristine fix 10/10 matched, and 3/3 counterexample replays. Thirteen additional Beancount scenarios were executed as exploratory cases, with invalid and unsupported outcomes kept outside BC-001. The pinned promotion refund module ran six approved cap cases, including two holdouts: six actual amounts and six Veridicta verdicts matched. No execution failures occurred in these recorded runs. These are bounded local measurements, not a current upstream-bug claim or release gate. Historical issue #48 was researched but not reproduced. Commit/PR: none.

Final repository checks for this continuation: `python -B -m unittest discover -s tests -v` passed 15 tests in 42.172 seconds; `python -B -m unittest discover -s experiments -v` passed nine in 1.920 seconds. Both approved contracts validated. A single-case Veridicta replay of the seeded one-cent mismatch returned the expected discrepancy exit 1. [Local-link scan](../../scripts/check_local_links.py) checked 50 Markdown files with zero missing targets; `git diff --check` found no whitespace errors. Proposal Python syntax and JSON artifacts parsed; a targeted credential-pattern scan of the new public evidence found no hits. These checks do not prove total secret absence or cross-platform behavior.

## 2026-12-06 external import checks

The new [import tests](../../tests/test_external.py) passed controls for compliant/violating cases, local hash and path tampering, raw-to-normalized mismatch, duplicate/unmatched cases, escaped HTML, and an invalid-input case excluded from Boolean verdicts. Rebuilding the [three product Passports](../evidence-pack/real-world/) from preserved ignored local recordings reported BC-001 pristine 10 compliant, seeded 7 compliant/3 violations, PROMO-001 pristine 6 compliant. This is a replay of December 5 files, not a fresh Docker execution or performance benchmark. The importer does not authenticate the upstream producer or semantically prove the adapter mapping.

After the duplicate/unmatched-case control and DEV-006 trace checks were added, the full product suite passed **23/23 in 45.796 seconds**. Four external-import tests and four trace tests cover hash/path/identity rejection, raw mapping, escaped output, first failing prefix replay, clean retest, version approval and malformed events. The nine research tests passed in a separate 2.098-second run.
