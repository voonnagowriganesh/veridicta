# ADR-0002 — Change-assurance integration proposal

Status: `ACCEPTED` for phased implementation on this laptop. Date: 2026-12-05 (Asia/Calcutta). Task: `RES-003`. Decision owner: developer. The developer reviewed this document and instructed Codex to continue product work, improve gaps and add justified open-source features. This acceptance does not cut a P0 capability, approve any business rule, authorize a release, or change the trusted-code boundary in [ADR-0001](ADR-0001-first-release-boundary.md).

## Context and evidence

The developer conditionally approved Option B with Option A as the release floor, and authorized isolated feasibility and architecture preparation. The [seven-gate Windows record](../research/OPTION_B_FEASIBILITY.md#2026-12-05-windows-pilot-update) demonstrates small synthetic Git, paired-recording, sequential invariant, fix-evidence, MCP stdio and reviewer-view slices. Qwen3 4B produced 12/12 line references and 10/12 classifications in one 120.742-second run at 7.27 GB peak working set, missing two ambiguous clauses. No model has approval authority. The developer estimated 8–12 focused hours per week. There are 19 calendar days after December 5 to the product target and 22 to the internal submission deadline; the organizer cutoff time/zone remain unknown.

The first release must be runnable on Windows, preserve the existing no-model CLI path, and support tests, setup, privacy review and eight lifecycle evidence categories under [CMP-006 through CMP-015](../../competition/COMPLIANCE_MATRIX.md). Pilot code under `experiments/` is not production code.

## Options

| Option | Fit and cost |
| --- | --- |
| Extend the existing standard-library Python core in one local process | Reuses working contract validation, verification, generation and replay; easiest to test and package. Requires explicit versioned data schemas and bounded adapters. |
| Adopt a graph framework, database, web API or services now | Could support larger workflows later, but adds setup, migrations, state and security surface without a demonstrated MVP consumer. |
| Make model inference the contract authority | Reduces manual drafting effort if correct, but the pilot missed ambiguities and cannot authenticate stakeholder intent. This would weaken the approval boundary. |

## Proposed decision for developer review

Use one modular Python 3.11+ local application. Keep deterministic evaluation as the only source of verification verdicts. Add these interfaces in this order:

1. **Versioned change manifest and Git scope.** Record repository root, base/candidate commit IDs, dirty status, changed and renamed paths, and explicit path-to-requirement declarations. Require reviewer confirmation before a declaration is called verified. Heuristic suggestions never count as coverage; unmapped and dirty inputs remain visible. Git calls are read-only and bound to an authorized root.
2. **Paired recorded workload.** Join baseline and candidate by stable case ID and equal input, evaluate each against its approved contract version, and retain clean, pre-existing, approved-change, new-regression and unknown/missing states. Record both contract and raw workload hashes. An approved change requires explicit expected-change metadata, not merely a different approved contract version.
3. **Adversarial and fix evidence.** Reuse deterministic scalar scenarios, add one versioned sequential invariant/trace format, and produce a case-specific counterexample. Preserve original and fixed runs separately; reject mismatched contract, revision, workload or case identity. Label recorded evidence distinctly from trusted Python execution. No concurrency or arbitrary-code claim.
4. **Software Change Passport and reviewer export.** Emit immutable local JSON run records linked by IDs and a derived escaped static HTML view. Include source/approval, Git scope, run mode, clause results, unknowns, coverage, replay/fix linkage, limits and reviewer disposition. The static view remains usable without a server or model.
5. **Bounded optional entry points.** Expose the same deterministic engine through a local stdio MCP adapter with allow-listed roots and no runner tool. Offer model-assisted drafting with a replaceable local adapter and explicit human review of every source span, ambiguity and contract digest. A model is absent by default; failed inference cannot block manual intake. Add an interactive dashboard only after the static report has a reviewer usability need and time remains.

JSON is the proposed portable artifact format for this release. Add SQLite only if measured history/search needs justify it. Do not add FastAPI, agent graphs, external tracing or a general repository runner to this release without separate evidence and approval. MCP, model and HTML must consume validated core interfaces rather than duplicate rule evaluation.

## Sequencing and acceptance

By December 8, review this ADR, the model misses, the 8–12-hour/week capacity and a first public-safe corpus. By December 16–19, aim for a complete Option A path: approved source → Git-scoped paired observations → deterministic verdict → fix retest → Passport → static reviewer export, with two synthetic domains and a clean/defect/approved-change/unknown corpus. Reserve December 20–24 for the bounded MCP and model drafting increments only if A remains runnable and the gates pass. Protect December 25–26 for security/privacy, setup, tests, documentation and release review; use December 27 for the internal submission. Re-estimate after the first integrated slice. The earlier [work estimate](../research/OPTION_B_FEASIBILITY.md#benchmark-and-conditional-roadmap) exceeds the stated human-hour budget, so this sequence is a risk-controlled proposal, not a promise that every P0 feature will fit.

Acceptance requires deterministic repeatability; wrong-root/path, malformed and identity-mismatch rejection; explicit unknown and untested counts; original and fixed evidence retained; no unknown-code execution; two-domain clean and seeded-defect controls; a reviewed contract digest; a reviewer able to locate provenance and findings; a Windows setup/release smoke; and public-safe evidence. A passing synthetic corpus does not establish real-world defect detection or concurrency safety.

## Approval and remaining decisions

The developer approved the phased direction after review. If the model, MCP or invariant cannot be delivered with the release floor by the product target, bring the measured limitation and a proposed P0 scope change to the developer; this ADR does not pre-approve a cut. A human reviewer must decide actual business rules and export contents. The organizer cutoff and any separate rulebook remain under `GOV-005`.
