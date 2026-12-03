# Phase 1 MVP scope baseline

Status: `BASELINED` for Phase 2 planning on 2026-12-03 (Asia/Calcutta). Decision: [ADR-0001](../architecture/ADR-0001-first-release-boundary.md). Task: `RES-001`. This is an internal product baseline, separate from [organizer requirements](../../competition/COMPLIANCE_MATRIX.md). The developer's discount/refund scenarios are illustrative, not approved customer policies. Revise this baseline with a recorded decision if implementation evidence changes it.

## Target user and outcome

A Product Owner or Business Analyst and a domain specialist approve a small, explicit business contract. An engineer or QA reviewer runs the verifier locally against a trusted implementation or recorded observations. The result links each discrepancy to the approved clause, exact input, expected value, observed value, and a replay command or fixture. The tool reports unresolved requirements instead of inventing expectations. This workflow has stakeholder roles supplied by the developer, but no independent adoption study.

## Included in the first runnable release

| ID | Observable behavior | Acceptance target | Phase 1 evidence |
| --- | --- | --- | --- |
| REQ-001 | Read a versioned contract with clause IDs, source text/locator, typed fields, explicit assumptions, and local approval attestation | Reject absent approval, unresolved expected outcome, duplicate IDs, unsupported operations and malformed types; do not present an attestation as identity proof | [ambiguity analysis](../research/DOMAIN_INDEPENDENT_ASSURANCE.md), [probe](../research/PHASE1_POC_RESULT.md) |
| REQ-002 | Derive deterministic boundary and invalid-input scenarios from supported numeric and boolean rules | Show generated case, clause ID and derivation; require human review for ambiguous or conflicting clauses | [trusted probe](../research/PHASE1_POC_RESULT.md), [Hypothesis comparison](../research/PHASE1_FEASIBILITY.md) |
| REQ-003 | Verify observations against a contract without a domain-specific evaluator | Accept a local recorded input/output file; optionally run a trusted local Python callable selected by the user | [cross-domain probe](../research/PHASE1_FEASIBILITY.md) |
| REQ-004 | Produce replayable discrepancy evidence and fix retest | Stable structured report includes contract version/hash, clause, input, expected/actual result, environment and replay instruction; rerun a case after a fix | [probe](../research/PHASE1_POC_RESULT.md) |
| REQ-005 | State the execution and data boundary | Default to local processing; no network or mandatory model; never claim safe execution of unknown code; warn before trusted-code invocation | [threat record](../research/PHASE1_FEASIBILITY.md) |
| REQ-006 | Ship a tested, reproducible CLI | Runnable release, setup instructions, meaningful tests and a public-safe sample across at least two unrelated domains | [roadmap](../ROADMAP.md), organizer `CMP-006`, `CMP-009`, `CMP-014`, `CMP-015` |

The implementation language baseline is Python 3.11+ with a standard-library core for the first release. Hypothesis is a proven optional research tool and potential later generator; it is not required at runtime by this scope. This choice is revisable if Phase 2 evidence shows a better path. A local approval field is workflow evidence, not cryptographic authorization.

## Explicit exclusions for the first release

- Automatic approval of natural-language requirements, inferred expected outcomes, or a mandatory LLM. A human may manually translate source text into a contract; assisted drafting is future research.
- Safe execution of untrusted repositories, uploaded code, plug-ins or arbitrary containers. The trusted Python adapter will state the host-risk boundary; recorded-output verification avoids code execution.
- General-purpose API fuzzing, multi-language execution adapters, dashboards, remote services and paid inference.
- Full concurrent refund scheduling, payment-provider simulation, distributed-system linearizability, and transactional exactly-once claims. The supplied refund integrity scenario informs future stateful verification work; the initial [probe](../research/PHASE1_POC_RESULT.md) tests a different, much simpler synthetic return decision.
- A claim that Veridicta has verified all listed industries or can prove software bug-free.

## Release gates carried into Phase 2

1. Reproduce installation, unit tests, and sample run on 16 GB Apple Silicon and record wall time and process memory. Python's macOS support [S-018](../research/SOURCE_REGISTER.md) is not a substitute for this run.
2. Compare generated cases with hand-written tests on clean and seeded-defect controls; record false positives and actual detection without extrapolating from tiny fixtures.
3. Validate the local trust warning and prevent unapproved contract execution; review output for secrets and personal data.
4. Give an independent stakeholder the source clause, ambiguity list, candidate contract and report for review. Revise scope if the workflow is unusable. No actual customer policy is needed.
5. Complete product tests, setup, runnable release and eight-stage evidence by the internal deadlines. The official submission cutoff time and zone remain `UNKNOWN`.
