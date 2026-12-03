# Phase 1 competitor and ecosystem comparison

Task: `RES-001`. Date: 2026-12-03 (Asia/Calcutta). Method: primary project documentation, repository licenses, and one local Hypothesis experiment. This is a feature-overlap analysis, not a market-size estimate or independent quality ranking. Sources are in the [register](SOURCE_REGISTER.md).

| Tool | Documented capability | Overlap with Veridicta candidate | Important gap for our proposed workflow | Evidence level |
| --- | --- | --- | --- | --- |
| Hypothesis [S-001, S-002, S-017] | Python property/stateful generation, model checks, shrinking and replay | Input discovery and regression examples | Business-rule authority and stakeholder approval are outside the tool's documented core workflow | Documentation plus [local probe](PHASE1_FEASIBILITY.md) |
| fast-check [S-003] | JavaScript/TypeScript model-based commands and replay | Stateful scenario generation | No observed stakeholder approval or source-clause evidence workflow | Documentation only; preview 5.x page |
| Schemathesis [S-004, S-005] | Schema-based API tests, workflows, reproducing failures | API scenario generation and reports | API schema alone does not state the intended business result for every input | Documentation only |
| Accordant [S-006] | Executable behavioral specifications and generated .NET tests | Business-rule model and conformance check | Veridicta must demonstrate value beyond a model and generated tests; approval and evidence usability remain hypotheses | Maintainer documentation only |
| Open Policy Agent [S-015, S-016] | Declarative policies, tests, and decision logs | Policy authoring, test runs and audit data | A policy can be a contract, but verifying a separate implementation against a human-approved policy still needs a target adapter and case/evidence workflow | Official documentation only |
| Porcupine [S-014] | Concurrent-history checking against a sequential model | Refund concurrency verification | Needs a reliable operation history and approved sequential semantics; out of the initial pure-decision slice | Maintainer documentation only |
| Cosmic Ray [S-007] | Python mutation testing | Test strength assessment | Tests existing suites rather than establishing business intent | Maintainer documentation only |

The distinctive **hypothesis** is a versioned chain from natural-language source clause to human-approved executable expectation to reproducible discrepancy and fix retest. [nl2spec](SOURCE_REGISTER.md) already researches interactive source-to-formula mapping [S-012], so even that chain is not claimed as invention. Veridicta must win on a practical, local, cross-domain workflow and evidence quality; user adoption has not been measured.

## Hands-on overlap check

Hypothesis 6.170.27 was installed into the ignored local `.venv` solely for comparison. The reproducible [comparison script](../../experiments/phase1_hypothesis_comparison.py) used `find` over 0–20,000 cents with a deterministic setting and no example database. It found the seeded discount threshold defect at **10,000 cents**, expected 10 and observed 0. This shows existing property-testing machinery can find and shrink this example. The Veridicta probe's separate evidence is the explicit rule ID and expected/observed record; no comparative usability claim follows from this one run. The package was not added as a required product dependency.

## Ecosystem and license decision

Hypothesis source is MPL-2.0 [S-001], Schemathesis and Accordant are MIT [S-004, S-006], OPA is Apache-2.0 [S-015], Porcupine is MIT [S-014], and Cosmic Ray is MIT [S-007]. These are source-repository license observations, not a legal compatibility review. The initial product should not vendor or redistribute their source without a separate license review. The MVP can run without any mandatory model, cloud API, or paid inference; optional integration with existing generators should be judged by a concrete reduction in work and dependency cost.
