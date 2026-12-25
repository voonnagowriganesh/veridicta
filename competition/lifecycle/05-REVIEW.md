# 05 — Review

2026-12-25 developer disposition: No independent human reviewer has evaluated the Phase 2 packet. The developer directed proceeding with competition submission, leaving the internal [Phase 2 gate](../../docs/research/PHASE2_GATE_2026-12-15.md) open. No independent acceptance is claimed.

2026-12-25 final preparation: The [submission audit](../../docs/research/FINAL_SUBMISSION_AUDIT_2026-12-25.md) found no matches in a targeted working-file token/private-path scan and kept the existing release and reviewer limits explicit. The developer will provide an independent human disposition at the final handoff; no acceptance is inferred. The optional MCP package's external Inspector result is in the [MCP record](../../docs/research/MCP_RELEASE_2026-12-25.md).

2026-12-16 Phase 2: The developer reported reviewing the synthetic walkthrough and finding it okay. At their request, two AI agents separately reviewed product/business clarity and engineering/QA. They found four concrete issues; corrections and local validation are in the [AI review record](../../docs/research/PHASE2_AI_REVIEW_2026-12-16.md). AI feedback and the developer's brief statement do not establish independent human acceptance under the [Phase 2 gate](../../docs/research/PHASE2_GATE_2026-12-15.md).

On December 9, the developer reviewed the corrected [case-level dashboard](../../docs/research/DASHBOARD_CASE_REVIEW_2026-12-08.md) and approved its current scope: case-level Clean/Findings/Invalid filters, search, labels, counts, invalid-state handling, report links, and the recorded-only limitation. Requested nonblocking wording/link refinements are retained as release QA; cosmetic changes are not a separate milestone. The dashboard does not reverify imported classifications.

On December 10, the integrated PROMO-002 workflow report was regenerated and locally parsed. It shows two limited README context spans, seven scenario outcomes and five clauses unmapped to that source; it describes observation mode as recorded only. A separate one-command synthetic [judge demo](../../docs/research/END_TO_END_WORKFLOW_DEMO_2026-12-10.md) now emits a generic Passport with explicit mapped/unmapped counts and parsed HTML; automated tests pass, but no new human reviewer has accepted it. The local [release-candidate review](../../docs/research/WINDOWS_RELEASE_CANDIDATE_2026-12-10.md) found the version-label mismatch: this current-source artifact must not be uploaded under existing `v0.1.0rc1`, which targets older source. No new human contract approval or upstream execution was requested or claimed. The CI failure and correction are in the [hosted validation record](../../docs/research/WINDOWS_CI_2026-12-10.md).

Stage status: `IN_PROGRESS`. Phase 0 received a Codex self-review; independent human review remains pending. Do not claim independent review without a separate reviewer.

**2026-12-07 public release review:** The ZIP was built twice with matching SHA-256, scanned for targeted personal-path and credential markers, and checked for all eight internal file hashes. The public asset digest and fresh unauthenticated download matched the same SHA-256; both extracted HTML files parsed. The [release record](../../docs/research/PUBLIC_RELEASE_2026-12-07.md) separates this artifact review from producer authentication, historical-defect claims and final competition acceptance. The scan is targeted, not proof that every secret or private datum is absent.

**RES-002 scope review (2026-12-03).** Compared the initial Git vision, current developer vision, Phase 1 decisions, product source, tests, and primary research. The [audit](../../docs/requirements/PRODUCT_VISION_RECONCILIATION.md) records where the scope narrowed, supporting evidence and open approvals. Developer approved conditional B with A as the floor. Architecture and stakeholder review remain pending. [Decision and gate record](../../docs/research/OPTION_B_FEASIBILITY.md).

**RES-003 synthetic reviewer walkthrough (2026-12-05).** The developer opened the [local HTML fixture](../../experiments/option_b_review.html) and reported finding the approved rule change, new regression, missing observation, and remaining violation without confusion. This is one synthetic fixture and one reviewer, with no timed task or independent stakeholder acceptance. The [gate record](../../docs/research/OPTION_B_FEASIBILITY.md#2026-12-05-windows-pilot-update) keeps architecture and production integration subject to later review.

**DEV-003 review pending.** The developer reviewed [ADR-0002](../../docs/architecture/ADR-0002-option-b-integration-proposal.md) and requested continued product work on this laptop. The implemented [Passport](../../veridicta/passport.py) passed automated escaping and classification checks, but its generated product report still needs a human walkthrough and a business-approved contract. The earlier research fixture review does not transfer automatically to the product report.

**RES-004 source review.** Independently read the [Beancount balance-assertion documentation](https://beancount.github.io/docs/balance_assertions_in_beancount/), pinned source and tests, the [Oscar offer documentation](https://docs.oscarcommerce.com/en/latest/ref/apps/offer.html), pinned source and availability tests, and Frappe leave rules. [Comparison and limits](../../docs/research/REAL_WORLD_VALIDATION_2026-12-05.md) identify Beancount as the first Windows candidate. Contract authority and third-party execution require developer review; no upstream defect is claimed.

Organizer mapping: `CMP-010`, `CMP-016`–`CMP-018`; optional `CMP-019` only if useful and actually exercised. Final review window: 2026-12-25–26.

| Field | GOV-001 record |
| --- | --- |
| Task ID / objective | `GOV-001` — check foundation for broken links, unsupported claims, and public data exposure |
| Reviewer / capabilities | Codex self-review; terminal execution and code review |
| Input / output artifacts | Draft documents and working-tree diff; [daily progress](../DAILY_PROGRESS.md) records findings |
| Actual validation | Local-link scan of 29 Markdown files: zero broken; `git diff --check`: no diff errors; secret-pattern/personal-path scan: zero matches; status and scope wording reviewed |
| Findings / disposition | README had CRLF line endings and was normalized to LF. Original LICENSE CRLF preserved. No product capability presented as implemented. |
| Limitations | Static scans cannot prove that all secrets are absent; independent reviewer has not examined the work. |
| Git commits / PR | None for Phase 0 |
| Evidence links | [evidence index](../EVIDENCE_INDEX.md) |
| Human approval status | Phase 0 authorized; commit/push pending explicit approval |

Future entry template: task ID; objective; reviewer and review type; Codex capabilities actually used; input artifacts and diff; findings and disposition; actual validation; limitations; output artifacts; associated Git commit; PR reference; evidence links; human approval status.

## GOV-004 — governance self-review

Codex self-reviewed the supplied-form mapping and public-safe documents. Inputs: compliance matrix, source record, roadmap, and working-tree changes. Observed checks: 22 unique IDs with 18 mandatory/four encouraged; 33 Markdown files with zero broken local links or missing final newlines; `git diff --check` clean; secret/personal-path scan zero matches. Findings: judging weights still provisional; cutoff time/zone unknown; untracked files are not covered by `git diff --check`, so the separate Markdown and pattern scans covered them. Limitations: no independent human review or live-form check; static scans cannot prove all secrets absent. Output: [matrix](../COMPLIANCE_MATRIX.md) and [daily progress](../DAILY_PROGRESS.md). Commit/PR: none. Human approval: pending for commit/push.

## RES-001 / POC-002 — Phase 1 self-review

Reviewer: Codex self-review. Inputs: [Phase 1 gate](../../docs/research/PHASE1_GATE.md), [MVP scope](../../docs/requirements/MVP_SCOPE.md), [feasibility](../../docs/research/PHASE1_FEASIBILITY.md), code and Git diff. Focus: distinguish synthetic probes from product claims, preserve human rule authority, check exclusion of untrusted-code execution, keep competition requirements separate, and verify cross-laptop handoff. Actual validation and public-safety scan are recorded in [daily progress](../DAILY_PROGRESS.md). Independent reviewer and target Mac validation remain pending. Commit: `7c48c0b`; PR: none. Human authorization: Phase 1 completion requested.

## RES-004 — real-world evidence review

The developer conditionally approved BC-001 after its date, tolerance, account/currency and adapter questions were resolved, then explicitly approved the narrow PROMO-001 refund cap. [Passports](../evidence-pack/real-world/) were checked for independent expected values, exact source/image hashes, error classification and seeded-versus-historical labels. No current upstream defect is claimed; Beancount issue #48 is historical research without an affected/fixed execution pair. Reviewer names remain attestations, and the external Passports are produced by validation scripts from actual upstream and Veridicta output rather than a first-class product external provenance mode. Commit/PR: none; publication not approved.

## 2026-12-06 specialist audit and disposition

Three Codex review tasks independently examined product provenance, validation controls, and evidence accuracy. They identified the lack of a first-class external import, stale active `NOT_RUN` wording, and a seeded-metric formula that depended on the expected Boolean rather than an independent behavior-change label. The [importer](../../veridicta/external.py) and [product Passports](../evidence-pack/real-world/) now cover the first gap; the active wording and metric formula were corrected. The audit also confirmed PROMO-001's Veridicta verdict checks the cap category, while six exact refund amounts are a separate experiment check. These were agent reviews, not independent human signoff or authenticated upstream provenance. Commit/PR: none.

## DEV-007 contract and result review

The developer reviewed the original two-domain dashboard and found both Passports, the 2/12/6 summary and recorded-only limitation clear, but found that Clean hid whole Passports. The [December 8 correction](../../docs/research/DASHBOARD_CASE_REVIEW_2026-12-08.md) moves filtering/search to case rows, separates invalid controls, adds labels/links and passed browser checks. Human review of the revised local HTML remains pending; no publication authorization was granted for this later work.

The 2026-12-08 [submission readiness audit](../../docs/research/SUBMISSION_READINESS_2026-12-08.md) checked matrix counts, tracked-file privacy markers, all eight preserved ZIP entries, public branch/hosted run evidence and unresolved private/organizer gates. Targeted scans found no actual personal path or credential in the reviewed artifacts; final exact-submission review remains open. No form data were placed in Git.

On 2026-12-08 the developer approved only two public README spans as **related context** for PROMO-002's refund formula. Five clauses remain unmapped to that README; exact sequential semantics retain their earlier developer-approved authority. [Decision and source limits](../../docs/research/PROMO002_SOURCE_REVIEW_2026-12-08.md). The developer first reviewed the Git-only HTML and identified its missing source context, then reviewed the corrected joined `promo002-git-source-bound-review.html` and selected **“Approve joined explanation.”** The page labels policy-to-code mapping unconfirmed. Three isolated Git commits match executed source bytes but were made after execution; local metadata does not authenticate the producer. No new contract or broader mapping was approved.

The developer approved PROMO-002 with explicit valid-state and exact-cent corrections. The [v2 contract](../../experiments/real_world/promotion_refund_sequence_contract_v2.json) retains the original draft and distinguishes README context, source docstrings, upstream tests and developer interpretation. [Actual-run review](../../docs/research/PROMO002_PRODUCT_VALIDATION_2026-12-06.md) classified the invalid initial case separately, labeled the local cap bypass as seeded, and kept historical upstream detection unavailable. A reviewer-facing integrated walkthrough and publication review remain open.

The developer reviewed the first PROMO-002 HTML, correctly found both seeded regressions and the invalid case, and identified missing execution metadata. The [revised public-safe reviewer snapshot](../evidence-pack/real-world/promo002-review.html) presents the derived scenario summary, clause checks, replay and invalid-state rationale. The local executed variant adds fresh raw Docker outputs, source/input/output hashes, commands, environment, duration and restrictions after product-level mapping checks. Its producer remains locally attested. Human acceptance of the revised view and publication remain pending; no commit or push was authorized for this change.

The developer subsequently approved the controlled-execution reviewer report for its supported scope and specified seven minor corrections. The [review response](../../docs/research/PROMO002_REVIEWER_APPROVAL_2026-12-06.md) records their disposition and fresh validation. Source identity and a single seed change were checked against the actual local runs; metadata and producer identity are still local attestations. This approval does not authorize release publication, commit or push. A public-artifact privacy review and fresh postpublication download remain open.
