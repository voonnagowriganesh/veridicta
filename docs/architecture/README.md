# Architecture workspace

The [Option B architecture recommendation](../research/OPTION_B_FEASIBILITY.md#architecture-recommendation-for-review) is provisional pending the seven feasibility gates and developer approval. ADR-0001 records the historical Phase 1 boundary.

Status: `IN_PROGRESS`. [ADR-0001](ADR-0001-first-release-boundary.md) accepts the first-release scope and execution boundary after Phase 1 research and small feasibility experiments. Detailed component and data design remain for Phase 2.

## Design topics to evaluate

System context; high-level and low-level design; data architecture; local multi-agent architecture; MCP integration; API design; candidate execution isolation; observability; evidence format and replay. Evaluate alternatives against privacy, security, reproducibility, performance on ordinary hardware, maintainability, and 28-day feasibility.

## ADR convention

Create `ADR-####-short-title.md` only for a real decision. Record status (`PROPOSED`, `ACCEPTED`, `SUPERSEDED`), date, task ID, context and constraints, considered options, evidence, decision rationale, consequences, validation plan, and superseding link if applicable. A proposal is not an approval. Link accepted ADRs from requirements and tasks.

Accepted ADRs: [ADR-0001 — First release verification boundary](ADR-0001-first-release-boundary.md).
