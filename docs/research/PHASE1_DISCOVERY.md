# Phase 1 discovery: initial evidence and feasibility gates

Task: `RES-001`. Status: `IN_PROGRESS`. Accessed 2026-12-03. This is a desk-research and local-tool inventory, not user validation or an approved architecture. Organizer requirements are tracked separately in the [compliance matrix](../../competition/COMPLIANCE_MATRIX.md); provisional judging weights did not determine this scope.

## Question and method

Question: what small, useful business-intent verification workflow can one developer build, test, and release by 2026-12-24? I reviewed primary project documentation and the abstract of one research paper, compared overlap, and checked local runtime availability. I did not interview users, install dependencies, run candidate code, benchmark Apple Silicon, or verify the live submission form.

## Observations

| Area | Sourced observation | Implication / uncertainty |
| --- | --- | --- |
| Existing test generation | Hypothesis supports rule-based stateful tests, model comparison, invariants, and failure replay [S-001, S-002]. fast-check supports model-based command sequences and replay [S-003]. | Generating random sequences or replay alone is not a distinctive product. |
| API testing | Schemathesis generates tests from API schemas, including stateful workflows, and offers failure reports [S-004, S-005]. | A generic API fuzzer or report would overlap substantially. Business rules need an explicit source of authority beyond schema conformance. |
| Business-rule models | Accordant presents model-based tests against behavioral specifications, with examples and an MIT license [S-006]. | Claiming model-based business-rule testing as novel would be unsupported. A narrower workflow and clear comparison are needed. |
| Mutation testing | Cosmic Ray changes Python source and runs tests against mutants [S-007]. | Mutation analysis is a possible later measure of test strength, not a necessary MVP feature. |
| Oracle limits | A research paper's abstract describes metamorphic relations as one way to test when exact expected outputs are hard to specify [S-008]. | Relations can supplement a contract, but cannot establish whether the contract captures the real business intent. Human review is still needed. |
| Candidate execution | Docker's security documentation warns that container defaults and mounts can provide incomplete isolation [S-009]. | No claim that a simple subprocess or default container safely runs adversarial code. Threat model and isolation proof are gates before accepting untrusted implementations. |

Source IDs and links are in the [source register](SOURCE_REGISTER.md). The comparison reflects documented capabilities, not a hands-on quality or performance assessment.

## Narrow candidate workflow for validation

**Proposed audience:** a Product Owner or Business Analyst who approves intent, a domain specialist who checks its meaning, and engineers and QA who verify implementation. The developer supplied these stakeholder roles and synthetic discount/refund examples for research. Willingness to adopt the workflow remains unverified.

1. A human writes or approves a structured contract with input fields, expected outcomes, boundaries, and explicitly unresolved cases.
2. The tool derives reviewable examples around thresholds, missing fields, and conflicting rules. Each case retains a link to the contract clause that authorized its expectation.
3. A deterministic checker compares observed output to approved expectations and produces a minimal, replayable discrepancy record with input, expected result, actual result, and rule reference.
4. The reviewer can reject or correct the contract; the tool does not silently treat generated expectations as business truth.

This is a **hypothesis for an MVP**, not an approved requirement or commitment to Python, JSON, a model, or a specific runner. Its possible distinction is traceability from an approved business clause to a reproducible counterexample. That distinction must be tested against existing tools and users. The [domain-independent analysis](DOMAIN_INDEPENDENT_ASSURANCE.md) investigates reusable rules, invariants, state and concurrency; discount/refund examples are fixtures, not a product-domain limit.

## Alternatives and scope pressure

| Option | Value | Main cost / risk | Current disposition |
| --- | --- | --- | --- |
| General-purpose adversarial verifier across languages and repositories | Broad appeal | Isolation, oracle quality, integration, and evaluation exceed the remaining window | Exclude from Phase 1 candidate |
| API schema fuzzing | Mature input generation | Direct overlap with Schemathesis; schema cannot express every business intent | Do not lead with this |
| Contract-to-counterexample workflow for one deterministic rule type | Reviewable business authority and small end-to-end demo | Contract authoring burden and uncertain demand | Test first |
| Local LLM to infer business intent | Lower authoring effort if reliable | Hallucinated rules, hardware and model evaluation burden | Optional research only; no required inference |

## Feasibility gates before a scope decision

| Gate | Observable pass condition | Current result |
| --- | --- | --- |
| Problem validation | At least one developer/reviewer describes a real rule verification task and reviews a sample contract and discrepancy; record feedback without private data | `IN_PROGRESS`; developer supplied illustrative rules and stakeholders, but no actual customer policy or reviewed contract; adoption feedback absent |
| Contract expressiveness | Two synthetic rule examples can represent priority, boundaries, and invalid input without ambiguity; unresolved expectations are rejected rather than guessed | `PARTIAL`; two hand-authored examples and unresolved-outcome rejection passed [POC-001](PHASE1_POC_RESULT.md); no outside review |
| Deterministic vertical slice | A known-correct and a seeded-defect implementation yield stable pass/fail and a replayable discrepancy on repeated runs | `PARTIAL`; trusted synthetic controls passed [POC-001](PHASE1_POC_RESULT.md); no generated cases or user code |
| Execution safety | Threat model, supported trust boundary, and isolation checks for intended platform are documented and exercised before processing untrusted code | `NOT_STARTED`; Docker daemon unavailable in this session |
| Portability and cost | Actual runtime and memory measured on target 16 GB Apple Silicon or equivalent supported machine; no mandatory paid service | `NOT_STARTED`; current Windows inventory is not target-hardware evidence |
| Benchmark value | Synthetic/public-safe corpus includes known defects, clean controls, false-positive review, and reproducible commands | `PARTIAL`; 11 hand-authored cases, two clean controls and two seeded defects; too small for performance or detection claims |

Local inventory on 2026-12-03: Python 3.11.8 and Node 24.12.0 respond to version checks. `docker version --format '{{.Server.Version}}'` could not connect to a daemon; the config file was also inaccessible in this environment. No package or model installation was attempted. This neither proves Docker is unavailable on the target Mac nor that a container would be sufficient isolation.

## Decision and next action

No stack or architecture is approved. `RES-001` remains in progress. The [bounded probe](PHASE1_POC_RESULT.md) supports traceable discrepancies for trusted synthetic functions. Next, assess the [broader synthetic rules and ambiguities](DOMAIN_INDEPENDENT_ASSURANCE.md) with stakeholders, compare a hands-on workflow with established tools, and evaluate candidate execution isolation and target hardware. If no credible safe execution route is available by the scope gate, limit the first release to trusted local code with explicit warnings and do not describe it as an adversarial sandbox. The deadline remains 2026-12-24 for product work and 2026-12-27 for internal submission; the organizer cutoff time and zone remain `UNKNOWN`.
