# Veridicta delivery roadmap

Status: `IN_PROGRESS`. Dates below are developer-confirmed planning dates, except the **estimated official submission date**, which follows the form's “within one month of your workshop date” wording. The official cutoff time and time zone are `UNKNOWN`; do not infer them. The hard internal submission deadline is **2026-12-27**.

| Milestone | Date / window | Gate and outcome | Current status |
| --- | --- | --- | --- |
| Workshop attendance | 2026-11-28 | Developer-confirmed date for deadline calculation | CONFIRMED_BY_DEVELOPER |
| Project initiation / Phase 0 | 2026-12-02 | Governance and official-form reconciliation | COMPLETED |
| Phase 1 research and scope decision | Started 2026-12-03 | Sourced problem/competitor/feasibility findings; select narrow MVP and record exclusions | IN_PROGRESS; trusted synthetic probe passed, scope decision pending |
| Product development complete | By 2026-12-24 | Functional local-first MVP, executable tests, reproducible setup, evidence | NOT_STARTED |
| Final review, testing, docs, submission readiness | 2026-12-25 to 2026-12-26 | Validate product, security/privacy, release, eight stages, links, and claims | NOT_STARTED |
| Final submission / hard internal deadline | 2026-12-27 | Submit complete form with public repo, pack, and runnable release or live URL | NOT_STARTED |
| Estimated organizer deadline date | 2026-12-28 | One calendar month after workshop; cutoff time/zone unknown | ESTIMATED; organizer clarification pending |

From project initiation on 2026-12-02 through the product target on December 24 there are **23 calendar dates** inclusive. As of 2026-12-03, **22 calendar dates** remain through December 24 inclusive, followed by two review/readiness dates and December 27 for submission. The internal submission date is one calendar date before the estimated organizer date, so the originally desired two-day buffer is not met by the final-submit milestone. Aim to be submission-ready by December 26 and submit early on December 27; seek organizer clarification on the cutoff.

Phase 1 began on 2026-12-03 with [desk research](research/PHASE1_DISCOVERY.md). A [trusted synthetic probe](research/PHASE1_POC_RESULT.md) demonstrated traceable discrepancies. The developer supplied broader synthetic rules and a [domain-independent direction](research/DOMAIN_INDEPENDENT_ASSURANCE.md); the contract-to-counterexample workflow remains a candidate, not a selected MVP. Stakeholder review of an approved contract, untrusted-code execution safety, and target-hardware measurement remain gates before scope approval.

## Priority order before scope is finalized

1. Verify the user problem and choose the smallest useful, defensible MVP through approved Phase 1 research and feasibility checks.
2. Build one reliable end-to-end workflow with meaningful business verification, reproducible evidence, and clear limitations. The exact mechanism remains undecided.
3. Maintain tests, security/privacy review, runnable release, setup instructions, and evidence for all eight mandatory lifecycle stages as part of delivery.
4. Add optional `@codex review`, scheduled tasks, skills, GitHub Actions, extra interfaces, or model features only when they improve engineering and do not threaten the required product and evidence.

Do not compromise core functionality, security, testing, reproducibility, or mandatory organizer requirements to fit optional features. Revisit scope and remaining calendar dates after Phase 1 approval and at each major gate; record any risk-driven change in [tasks](TASKS.md), [state](../PROJECT_STATE.md), and [risk register](engineering/RISK_REGISTER.md). A runnable release is the preferred submission path for a local-first product; a live site is optional.
