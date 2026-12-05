# Architecture workspace

The [Option B architecture recommendation](../research/OPTION_B_FEASIBILITY.md#architecture-recommendation-for-review) was reviewed by the developer. [ADR-0002](ADR-0002-option-b-integration-proposal.md) accepts phased integration on this laptop, based on the December 5 Windows pilots. ADR-0001 records the Phase 1 boundary.

The [DEV-005 live path](../../veridicta/live.py) is a bounded implementation of ADR-0001's explicit trusted-code boundary: the CLI requires `--trust-local-code`, reads exact Git blobs, and reuses the deterministic change assessor. It does not sandbox unknown code. The [RES-004 public-policy track](../research/REAL_WORLD_EXECUTION_2026-12-05.md) executed separately approved contracts in restricted Docker. The [external importer](../../veridicta/external.py) now produces a first-class single-run Passport from pinned raw and normalized files without running third-party code. Local artifact hashes and case ties are verified; upstream producer and adapter semantics remain declared provenance requiring review. The earlier combined external Passports remain experiment-generated evidence.

The [DEV-006 trace checker](../../veridicta/trace.py) implements ADR-0002's bounded sequential invariant as a distinct versioned contract kind. It verifies an ordered single-resource sum and provides a first failing prefix. The example is synthetic; a separate real policy requires human approval. This check makes no concurrency claim and is not yet paired across Git revisions.

Status: `IN_PROGRESS`. [ADR-0001](ADR-0001-first-release-boundary.md) accepts the first-release scope and execution boundary after Phase 1 research and small feasibility experiments. Detailed component and data design remain for Phase 2.

## Design topics to evaluate

System context; high-level and low-level design; data architecture; local multi-agent architecture; MCP integration; API design; candidate execution isolation; observability; evidence format and replay. Evaluate alternatives against privacy, security, reproducibility, performance on ordinary hardware, maintainability, and 28-day feasibility.

## ADR convention

Accepted integration direction: [ADR-0002 — Change-assurance integration](ADR-0002-option-b-integration-proposal.md).

Create `ADR-####-short-title.md` only for a real decision. Record status (`PROPOSED`, `ACCEPTED`, `SUPERSEDED`), date, task ID, context and constraints, considered options, evidence, decision rationale, consequences, validation plan, and superseding link if applicable. A proposal is not an approval. Link accepted ADRs from requirements and tasks.

Accepted ADRs: [ADR-0001 — First release verification boundary](ADR-0001-first-release-boundary.md).
