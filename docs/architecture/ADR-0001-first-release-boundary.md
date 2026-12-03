# ADR-0001 — First release verification boundary

Status: `ACCEPTED` for Phase 2 planning. Date: 2026-12-03 (Asia/Calcutta). Task: `RES-001`. Decision owner: Codex under the developer's instruction to complete Phase 1; this does not approve any individual business rule. Supersedes: none.

## Context and evidence

Veridicta has 22 calendar dates inclusive from 2026-12-03 through the 2026-12-24 product target, plus review/readiness on December 25–26 and hard internal submission on December 27. The [competition form requirements](../../competition/COMPLIANCE_MATRIX.md) demand a runnable product, tests, setup and lifecycle evidence; they do not require a particular language, model, sandbox or domain. The developer requested a domain-independent business assurance engine and supplied synthetic discount/refund examples. Research found overlapping test generators, model-based tools, OPA policy tests and concurrent-history checkers [source register](../research/SOURCE_REGISTER.md). The [local probes](../research/PHASE1_FEASIBILITY.md) show a small generic contract evaluator working across e-commerce and HR examples; Hypothesis found the same discount defect. No target Mac run, real customer study or safe untrusted-code runner exists.

## Considered options

| Option | Benefit | Limiting evidence or cost |
| --- | --- | --- |
| Broad adversarial runner across languages and repositories | Wide applicability | Host isolation, adapters and oracle quality unproven in the remaining window |
| Model-first natural-language conversion | Easier contract drafting if reliable | Ambiguity, hallucinated requirements, model and hardware burden; no local evaluation |
| Generic policy engine or API fuzzer | Mature ecosystem | OPA and Schemathesis already cover much of this space; would obscure the approval/evidence workflow |
| Narrow, local, human-approved contract verification | Credible authority boundary, reproducible evidence and small delivery path | Authoring burden; limited first-release rule types and execution trust |

## Decision

Build the [MVP scope baseline](../requirements/MVP_SCOPE.md): a local Python 3.11+ CLI with a standard-library core, versioned human-approved contracts, deterministic rule-aware cases, verification of recorded observations, and an optional explicitly trusted local Python target. Keep business terms in fixture data rather than domain-specific engine code. Produce stable clause-linked discrepancies and a fix retest path. No mandatory model or paid service. The initial release will not run unknown code or promise concurrent/distributed correctness. Research stateful and concurrent assurance separately after the first reliable workflow.

## Consequences and validation

This narrows the first release while preserving a path to multiple domains through typed rules and recorded observations. It trades automation breadth for reviewable authority and repeatability. A contract approval field cannot authenticate a person; it records a local workflow attestation. A trusted Python target still has host privileges. The release must warn about that boundary and provide recorded-observation mode. Validate with two unrelated public-safe domains, clean and seeded-defect controls, explicit ambiguity rejection, replay/fix retest, Windows release-candidate measurements, and a stakeholder review. If those gates fail, revisit this ADR rather than broadening claims.
