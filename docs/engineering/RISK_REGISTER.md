# Risk register

Updated: 2026-12-03 (Asia/Calcutta). Status values: `OPEN`, `MITIGATING`, `CLOSED`, `ACCEPTED`. Likelihood and impact are qualitative planning estimates, not measured probabilities. Revisit at each delivery gate.

| ID | Risk / trigger | Likelihood | Impact | Mitigation / next action | Owner | Status |
| --- | --- | --- | --- | --- | --- | --- |
| R-001 | Official cutoff time/zone is unknown; “within one month” may be interpreted differently | Medium | Critical | Treat 2026-12-27 as hard internal submission date, seek organizer clarification, submit early with receipt | Developer | OPEN |
| R-002 | Narrow 23-date build window is consumed by overbroad capability list | High | Critical | Phase 1 chooses one useful MVP with explicit exclusions; gate scope by Dec 24 product target | Developer | MITIGATING |
| R-003 | Mandatory runnable product, tests, setup, or eight-stage evidence incomplete at deadline | Medium | Critical | Track `CMP-005`–`CMP-015`; build evidence and tests alongside work, review on Dec 25–26 | Developer | OPEN |
| R-004 | Candidate-code execution or imported material exposes host, secrets, or private data | Medium | Critical | Threat model and isolate execution before implementation; use public-safe synthetic inputs; review diffs and artifacts | Developer | OPEN |
| R-005 | Local inference exceeds 16 GB Apple Silicon or makes workflow unreliable | Medium | High | Measure during approved feasibility work; design deterministic fallback; avoid mandatory paid API | Developer | OPEN |
| R-006 | Unverified judging weights drive poor prioritization | Medium | Medium | Keep weights provisional; prioritize explicit form requirements and useful product; seek official judging source | Developer | MITIGATING |
| R-007 | Actual model/reasoning metadata unavailable, weakening evidence | Medium | Medium | Log `UNKNOWN` honestly, capture identifiers from visible UI/runtime when available, never infer hidden settings | Developer | MITIGATING |
| R-008 | Public release or evidence pack leaks credentials, personal form details, employer code, or customer data | Medium | Critical | Manual review plus secret-pattern scans before publish; keep form fields and raw session logs outside repo | Developer | OPEN |
| R-009 | One-date internal submission buffer leaves little recovery time | High | High | Reach full readiness Dec 26, submit early Dec 27, keep Dec 28 only as contingency pending cutoff clarification | Developer | OPEN |

The risk register records identified hazards, not incidents or completed mitigations. Link a task and actual validation evidence before closing a risk.
