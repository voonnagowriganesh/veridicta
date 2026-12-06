# Competition requirements cross-check — 2026-12-06

Source: the developer-supplied original submission-form text in [COMPETITION_RULES.md](COMPETITION_RULES.md), mapped to [CMP-001–022](COMPLIANCE_MATRIX.md). A live attempt to open the form on December 6 still failed, so cutoff time, time zone, separate rulebook and judging weights remain `UNKNOWN`. The December 24 product target and December 27 internal submission deadline are project decisions, not organizer requirements. Eighteen calendar days remain after December 6 to the product target; 21 to the internal submission deadline.

## Mandatory criteria against current evidence

| Requirement group | Evidence now | Readiness and remaining action |
| --- | --- | --- |
| Solo, new project, challenge window (`CMP-001–004`) | Developer-confirmed workshop November 28 and project start December 2; [history](../PROJECT_STATE.md) | In progress. Developer must confirm solo/new provenance for submission; actual submission receipt and official cutoff remain open. |
| Public repository, source, commits, AGENTS.md, tests (`CMP-005–009`) | Existing public-branch history, [AGENTS.md](../AGENTS.md), product source, 42 passing product tests and nine research tests | Source, tests, audit and PROMO-002 evidence were pushed in commit `69e1035`; local and remote-tracking refs matched. Final public accessibility should be checked after push. |
| Eight lifecycle stages (`CMP-010`) | [Understand](lifecycle/01-UNDERSTAND.md), [Plan](lifecycle/02-PLAN.md), [Build](lifecycle/03-BUILD.md), [Test](lifecycle/04-TEST.md), [Review](lifecycle/05-REVIEW.md), [Document](lifecycle/06-DOCUMENT.md), [Ship](lifecycle/07-SHIP.md), [Automate](lifecycle/08-AUTOMATE.md) contain actual work | All eight have evidence, but Ship has only a local candidate and Automate has repeatable local scripts, not CI. Do not describe the full lifecycle or submission as complete yet. |
| Codex evidence pack, capabilities, models (`CMP-011–013`) | [Judge entry](evidence-pack/README.md), [capability log](CODEX_USAGE_LOG.md), [model/reasoning log](MODEL_REASONING_LOG.md), task/test/replay links | Logs record actual use. Current Codex model ID and effective reasoning effort are `UNKNOWN` where not independently exposed. This satisfies honest documentation practice; no source requires a particular model, effort setting or count of capabilities. Review public links after push. |
| Live URL **or** runnable release and setup (`CMP-014–015`) | Local deterministic Windows `0.1.0rc1` zipapp and [README](../README.md) commands; clean-directory PROMO-002 smoke passed | **Open mandatory gate.** Package and publish a versioned runnable artifact or provide a live URL, then test a fresh download/setup. A source-branch push alone is not the release. |
| No employer code, customer data or credentials (`CMP-016–018`) | Public-source/synthetic fixtures; [risk register](../docs/engineering/RISK_REGISTER.md); targeted pattern and path scan before this push | Staged diff, path and targeted credential/email scans passed; final submission review remains. Pattern scanning cannot prove total absence. |

## Codex capability and reasoning use

Observed capabilities: repository and Git review, public-source research, planning/architecture, code generation, terminal/Docker execution, test generation, debugging, review of diff/evidence, documentation, local release packaging, and bounded MCP SDK testing. [CODEX_USAGE_LOG.md](CODEX_USAGE_LOG.md) links each claim to a result. A prior local Qwen3 4B feasibility pilot ran once and matched 10/12 classifications; it was a product research model, not the Codex model for this work. [MODEL_REASONING_LOG.md](MODEL_REASONING_LOG.md) records Qwen details by reference and uses `UNKNOWN` for unverified Codex model ID/effort. No hidden reasoning text is recorded or required.

The form welcomes, but does not mandate, PRs with `@codex review`, scheduled tasks, custom skills and GitHub Actions (`CMP-019–022`). No PR review, scheduled task, custom skill or CI run is claimed. Prioritize the mandatory runnable release and reviewer workflow before optional additions; add an optional capability only when it improves product quality and can be validated.

## Product and competition distinction

PROMO-002's [actual upstream baseline/seed/fix execution](../docs/research/PROMO002_PRODUCT_VALIDATION_2026-12-06.md) strengthens product credibility but is not a form requirement by itself. Its public [Passport](evidence-pack/real-world/promo002-change-passport.json) demonstrates Build, Test, Review, Document and Automate with clause-level traceability. The remaining product gaps include guided intake, product AI drafting, interactive dashboard and external MCP client validation; these are Option B goals, not additional organizer mandates. Do not trade the required release and setup evidence for optional surface area.

## Next gate

The authorized source/evidence push completed as `69e1035`; verify public browser access to final links. Then complete the versioned runnable release with fresh-download Windows setup and reviewer walkthrough, update `CMP-014–015`, and perform the final privacy/secret review. Before submitting on or before the internal December 27 deadline, the developer must supply private form fields directly to the form and confirm solo/new provenance. Organizer cutoff time and zone remain unresolved; submit early rather than infer them.
