# Project state

Updated: 2026-12-03 (Asia/Calcutta). Source of truth for resuming after a context reset.

## Identity and constraints

Veridicta aims to provide local-first, evidence-driven business intent assurance and adversarial software verification. The target is a practical 28-day solo-developer, free and open-source MVP that can run on ordinary hardware, including Apple Silicon with 16 GB unified memory. Avoid mandatory paid inference, proprietary inputs, exposed secrets, and unsupported claims. The existing license is Apache 2.0.

## Current status

- Phase 0: repository foundation and official-form reconciliation under `GOV-001` through `GOV-004` completed; the developer approved commit and push on 2026-12-03. Verify publication state from Git.
- Product implementation: `NOT_STARTED`. Phase 1 research: `IN_PROGRESS` after explicit approval on 2026-12-03. A bounded trusted-code contract probe passed; architecture, MVP scope, stack, and model selection remain unapproved.
- The developer supplied original [project-submission form instructions](competition/COMPETITION_RULES.md), which establish 18 mandatory requirements and four encouraged additions in the [compliance matrix](competition/COMPLIANCE_MATRIX.md). The form was not independently checked online. Separate original announcement, full rulebook (if any), and judging criteria remain pending; the 30/25/20/15/10 weights remain provisional.
- Workshop attendance: **2026-11-28**; project initiation: **2026-12-02** (developer-confirmed). Estimated form-derived submission date: **2026-12-28**; official cutoff time and zone `UNKNOWN`. **Hard internal submission deadline: 2026-12-27**. Product work target: 2026-12-24; review/test/docs/readiness: 2026-12-25–26; submit 2026-12-27. See [roadmap](docs/ROADMAP.md) and [risks](docs/engineering/RISK_REGISTER.md).
- Repository at inspection: `docs/project-foundation`, clean, initial commit `6d96d3c`; remote `origin`; branch has no upstream. No product code or test commands existed.
- Phase 0 changes are approved for commit and push to `docs/project-foundation`; no merge or Phase 1 research is authorized by that approval.
- Foundation commit `07b46d3` was pushed to `origin/docs/project-foundation` on 2026-12-03. The branch tracks `origin/docs/project-foundation`; inspect Git for later commits and current sync status.
- Phase 1 research and trusted synthetic probe were published in commit `562de09` to `origin/docs/project-foundation` on 2026-12-03. The branch matched its remote after that push. This is not a product release, scope decision, or default-branch merge.

## Decisions and assumptions

- Apache 2.0 `LICENSE` is preserved.
- Proposed capabilities are hypotheses, not commitments or implemented features.
- The eight lifecycle stages are evidence categories. Templates alone do not complete a stage.
- Official requirements must retain source provenance and take precedence over internal engineering goals for competition compliance. Record discrepancies rather than silently rewriting either.
- Prioritize the mandatory runnable product, tests, evidence, setup, and privacy/security review before optional capabilities. Do not trade core functionality or mandatory compliance for optional features.
- Phase 1 was approved on 2026-12-03. [Discovery](docs/research/PHASE1_DISCOVERY.md), [domain-independent analysis](docs/research/DOMAIN_INDEPENDENT_ASSURANCE.md), and a [bounded synthetic probe](docs/research/PHASE1_POC_RESULT.md) support a contract-to-counterexample workflow for further validation. Developer-supplied discount/refund rules and stakeholder roles are illustrative research inputs, not approved policies or a domain restriction. No product technology choice is approved yet.
- No ADR has been approved. Record future decisions in [architecture](docs/architecture/README.md).

## Where to resume

1. Read [AGENTS.md](AGENTS.md), inspect `git status`, and review the assigned task.
2. Review [tasks](docs/TASKS.md), [roadmap](docs/ROADMAP.md), [compliance matrix](competition/COMPLIANCE_MATRIX.md), [evidence pack](competition/evidence-pack/README.md), and [risk register](docs/engineering/RISK_REGISTER.md).
3. Review the Phase 0 validation record in [lifecycle evidence](competition/lifecycle/06-DOCUMENT.md), [self-review](competition/lifecycle/05-REVIEW.md), and the [daily progress log](competition/DAILY_PROGRESS.md).
4. Continue `RES-001` with review of the illustrative rules and ambiguity list, hands-on tool comparison, target-platform measurement, and candidate execution isolation. Confirm official cutoff time/zone and any separate rulebook or judging source when available.

## Clone and continue from another laptop

This is the **single tracked handoff document**. After the approved Phase 0 push, clone the working branch:

```sh
git clone --branch docs/project-foundation https://github.com/voonnagowriganesh/veridicta.git
cd veridicta
git status --short --branch
```

Then read `AGENTS.md` and this file, review the current task and [roadmap](docs/ROADMAP.md), and check [compliance](competition/COMPLIANCE_MATRIX.md) and the [evidence pack](competition/evidence-pack/README.md). Recalculate remaining calendar dates before choosing work. The default branch may not yet contain Phase 0; use `docs/project-foundation` until a merge is explicitly approved. No application dependencies or local models have been selected or installed. Keep machine-specific credentials, private form responses, and raw session logs outside the public repository; never copy them into this handoff.
