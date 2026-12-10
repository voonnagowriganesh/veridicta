# Conditional Option B implementation review — 2026-12-06

## 2026-12-10 product integration status

The local [generalized workflow checkpoint](PRODUCT_WORKFLOW_2026-12-10.md) supersedes the Dec 6/8 capability snapshot below where noted. The developer approved the case-level dashboard scope on Dec 9; the dashboard item is complete for that bounded scope. The product now has two manifest-driven workflows that join exact source/draft/contract/mapping artifacts with paired Git recorded assessment or PROMO-002 three-way recorded comparison and produce a Passport. Full local validation passed 67 product tests and 9 research tests; a current-source Windows candidate was built/extracted and the dashboard browser smoke passed. These changes are not committed or pushed.

| Capability | Current evidence | Remaining acceptance |
| --- | --- | --- |
| Natural-language requirement ingestion | Deterministic UTF-8 span extraction with source digest | Held-out public source review and guided clause selection |
| Local AI-assisted requirement intelligence | Optional explicit local runtime; suggestions remain unapproved; Qwen3 4B holdout 1/3 correct | Better ambiguity performance, actual resource/network isolation and wider independent holdout |
| Contract draft and approval | Versioned approved-contract validator and reviewer-attested source links; workflow consumes approved contracts | Guided contract editing/review UI and authenticated reviewer identity |
| Git change analysis | Paired recorded assessment and workflow integration | Better changed-code coverage and user-facing mapping; target execution remains a separate trust-gated operation |
| Requirement-to-code mapping | Exact source span→clause and candidate contract binding | Human-approved public-policy implementation mapping remains unconfirmed |
| Behavioral Twin | Recorded baseline/candidate/fix comparisons and trace contract checker | Generalized state model across multiple real domains is incomplete |
| Adversarial verification | Deterministic generators and curated boundaries/seeds | Generalized adversarial generation and holdout suite |
| Sequential verification | Approved PROMO-002 exact-cent checks and sum-cap traces | Additional domain rules need separate approval; concurrency/persistence unsupported |
| Counterexample replay and fix verification | Reproducible commands, failing prefixes, baseline/seed/restored comparisons | Generic minimization and an independently engineered real fix |
| Software Change Passport | Escaped offline reports across paired Git, refund, trace and external recording modes; generalized workflow attaches source links | Consolidated navigation/versioned schema and reviewer usability |
| MCP | Bounded local stdio server, five tools, independent local JSON-RPC check, no execution tool | Third-party desktop-client compatibility and packaging |
| Dashboard | Developer-approved case-level filters/search/links, 2 Passport / 12 case controls, browser checked | Release-bundle relative-link check; no verdict recalculation claim |
| Windows distribution | Public `v0.1.0rc1`; current local source has reproducible ZIP and clean extraction smoke | Formal artifact review and separate approval before publication |
| GitHub Actions | Hosted Windows runs passed on previously published revisions | Hosted run on new source requires commit/push approval |

As of Dec 10, 14 calendar days remain to the Dec 24 product target and 17 to the Dec 27 internal deadline. Official submission cutoff time/zone remain `UNKNOWN`. Protect the critical path: full checks, clean release bundle/link/privacy review, submission evidence reconciliation and explicit approval for any publication/submission. Broader AI, MCP and semantic mapping remain P1 and must not be reported as complete.

## 2026-12-08 source/Git integration update

The developer's later [dashboard review](DASHBOARD_CASE_REVIEW_2026-12-08.md) identified Passport-level filtering as a usability defect. The local correction now filters/searches cases, preserves grouping, separates invalid initial states and links optional detailed reports; a headless Edge browser test and 60/60 product plus 9/9 research tests passed at that checkpoint. The developer approved the corrected scope on Dec 9. This P1 work did not change the recorded-only verification boundary; publication of current local edits remains separate.

After the `fa9ba57` source push and successful hosted Windows run, a separate [standard-library MCP wire client](MCP_WIRE_CLIENT_2026-12-08.md) successfully exercised the local product stdio server: five tools, one recorded discrepancy, path traversal rejected and no execution tool. The existing official SDK smoke also passed again. This is one independent local wire client, not third-party desktop-client acceptance; the standalone `.pyz` still has no MCP runtime dependency bundled. This later experiment is local and not in the published commit.

The developer approved two pinned README spans as **related context** to the already approved PROMO-002 formula; exact sequential semantics still come from the explicit developer-approved interpretation. The [joined product record](PROMO002_SOURCE_GIT_BINDING_2026-12-08.md) attaches that link to checked restricted Docker observations and a byte-exact isolated Git baseline/seed/restoration source history. All three executed source hashes matched corresponding Git blobs. The commits were created after execution and were not themselves executed. Product tests 59/59 and research tests 9/9 passed locally. The [public-safe scope summary](../../competition/evidence-pack/real-world/promo002-source-git-scope.json) preserves the 4/2/1 scenario classification and five README-unmapped clauses.

This closes a bounded genuine source-context and Git source identity handoff. The developer reviewed and approved the corrected joined explanation; any stronger clause-to-code assertion remains unconfirmed. Commit `fa9ba57` was pushed and [hosted Windows CI](https://github.com/voonnagowriganesh/veridicta/actions/runs/47983134174) succeeded. It does not close model-assisted drafting, external MCP-client interoperability, broader adversarial generation or final submission. The Windows `v0.1.0rc1` release floor remains public, without this later source/Git increment. The older December 7 and December 6 matrices below are dated snapshots. After December 8, 16 calendar days remain to the product target and 19 to the internal deadline; official cutoff time/zone remain `UNKNOWN`.

## 2026-12-07 release and integration update

The developer-approved [public Windows prerelease](https://github.com/voonnagowriganesh/veridicta/releases/tag/v0.1.0rc1), [fresh-download result](PUBLIC_RELEASE_2026-12-07.md) and two successful hosted Windows runs close the previous release/CI gates for the bounded Windows candidate. The original table below is the December 6 snapshot; current capability status is:

| Capability | Current evidence | Remaining acceptance gate |
| --- | --- | --- |
| Natural-language requirement ingestion | Deterministic local UTF-8 span extraction | Human selection against a held-out public source |
| Local AI-assisted requirement intelligence | Qwen3 4B pilot only; two ambiguity misses | Product adapter with uncertainty, offline fallback and manual benchmark |
| Contract drafting and approval | Versioned approved contracts and new exact source-link handoff | Guided reviewer editing/approval of a new draft and digest check |
| Git change analysis | Scoped read-only Git assessment | Complete public-policy linked walkthrough, including dirty/unmapped review |
| Requirement-to-code mapping | Reviewer-attested path mapping and source-to-clause links; synthetic joined test | Human-attested genuine public-policy mapping; uncovered paths visible |
| Behavioral Twin | Bounded baseline/candidate and three-way comparisons | End-to-end public-policy Git-linked comparison with reviewer acceptance |
| Adversarial scenarios | Scalar generator and curated sequential boundaries | Additional approved-contract boundaries and independent holdouts |
| Sequential verification | Approved PROMO-002 product engine, actual upstream recordings | Preserve scope; no duplicate/concurrency/persistence claim |
| Counterexample replay | Recorded and restricted Docker replay evidence | Guided cross-link from finding to exact command in broader workflow |
| Fix verification | Original/seed/restored three-way evidence | Keep restoration label and baseline violations; no historical defect claim |
| Software Change Passport | Escaped summary-first refund reviewer report and generic Git Passport | Review the joined source/Git report with a human |
| Local MCP | Bounded stdio adapter and SDK smoke | External-client interoperability and allow-listed root check |
| Interactive dashboard | Offline two-report index with search/filter; 3 tests | Cross-report reviewer acceptance; no re-verification claim |
| Windows distribution | **Public v0.1.0rc1 and unauthenticated clean download passed** | Preserve release link and recheck at submission |
| GitHub Actions | **Two hosted Windows runs passed** | Preserve checks on later code changes |

The P0 critical path is a genuine source/contract mapping reviewed by a human, one coherent source → Git scope → paired behavior → Passport walkthrough, and final privacy/competition submission review. A rough remaining **6–10 focused hours** for these gates is an engineering estimate, not measured completion. Local model integration, external MCP validation, broader adversarial coverage and dashboard reviewer acceptance add roughly **11–19 focused hours** if pursued. The ranges overlap and are uncertain; the developer's 8–12 hours/week and 17 calendar days after December 7 leave little buffer. No P0 scope cut is assumed. The official competition cutoff time and zone remain `UNKNOWN`.

The developer approved [ADR-0002](../architecture/ADR-0002-option-b-integration-proposal.md) as a phased target with Option A as the runnable release floor. This is a repository inspection and planning estimate, not a claim that every capability is complete. There are 18 calendar days after December 6 to the December 24 product target and 21 to the December 27 hard internal submission deadline. At the developer's 8–12 focused hours per week, about 21–31 focused hours remain before the product target. Official organizer cutoff time and zone remain `UNKNOWN`.

| Capability | Current implementation and evidence | Status | Next dependency and acceptance criterion | Estimated remaining focused hours |
| --- | --- | --- | --- | ---: |
| Natural-language requirement ingestion | Offline UTF-8 [intake command](../../veridicta/intake.py) preserves file hash and line-bounded text blocks; no semantic clause extraction | BOUNDED IMPLEMENTATION | Add reviewer selection and source-to-contract handoff; validate selected clauses against held-out public documents | 2–4 |
| Local AI-assisted requirement intelligence | Qwen3 4B [pilot](OPTION_B_FEASIBILITY.md#2026-12-05-windows-pilot-update) classified 10/12; two ambiguity misses; no product adapter. Intake has only heuristic ambiguity markers | PILOT ONLY | Optional local adapter emits draft and uncertainty, never approval; benchmark against manual ground truth and work offline | 5–8 |
| Business contract drafting and approval | Versioned JSON contracts, unresolved-question gate and reviewer/version attestation in [validation](../../veridicta/refund_sequence.py); no guided approval screen | PARTIAL | Connect source clause → editable draft → digest → explicit human approval; reject altered/unapproved digest | 3–5 |
| Git change analysis | Read-only scoped diffs/renames and commit identities in [change engine](../../veridicta/change.py) | BOUNDED IMPLEMENTATION | One guided CLI walkthrough that binds changed paths to contract and run evidence; verify wrong-root and dirty states | 2–4 |
| Business requirement-to-code mapping | Explicit path declarations plus heuristic suggestions in [change engine](../../veridicta/change.py); suggestions are not verified coverage | PARTIAL | Reviewer confirms mappings; show unmapped paths and untested clauses in Passport | 2–4 |
| Behavioral Twin | Baseline/candidate paired observation comparison in [change engine](../../veridicta/change.py) and [PROMO-002](../../veridicta/refund_sequence.py) | BOUNDED IMPLEMENTATION | Connect a single guided contract/Git/observation workflow across two domains; retain pre-existing failures and unknowns | 2–4 |
| Adversarial scenario generation | Deterministic scalar [generator](../../veridicta/scenarios.py) plus curated sequential boundary corpus | PARTIAL | Generate approved-contract boundaries, label unsupported cases, preserve independent holdouts; no concurrency claim | 3–5 |
| Sequential verification | [Approved PROMO-002 engine](../../veridicta/refund_sequence.py) and synthetic trace verifier | BOUNDED IMPLEMENTATION | Keep valid/invalid/unknown distinction and first failing prefix; broaden only after separately approved contract | 1–2 |
| Counterexample replay | Case-selecting CLI and controlled Docker [runner](../../experiments/real_world/run_promo002.py) | BOUNDED IMPLEMENTATION | Separate recorded replay from implementation re-execution in Passport; verify both commands and expected exit | 1–2 |
| Fix verification | Three-way comparison against original, seeded derivative, and restored original source; [Passport](../../veridicta/refund_sequence.py) | BOUNDED IMPLEMENTATION | Label restoration correctly; preserve baseline violations and one-defect/two-scenario metrics | 1–2 |
| Software Change Passport | JSON plus escaped offline [reviewer HTML](../../veridicta/passport.py) | BOUNDED IMPLEMENTATION | Human acceptance of revised report; source/approval/provenance/replay/limitations visible | 1–2 |
| MCP integration | [Local stdio adapter](../../veridicta/mcp_server.py), official SDK smoke; no runner tool | PARTIAL | External-client interoperability and allow-listed root test; no execution-authority bypass | 2–4 |
| Interactive reviewer dashboard | Expandable self-contained HTML Passport; no interactive multi-report dashboard | PARTIAL UI | Add only if a reviewer task requires cross-report navigation; preserve local offline rendering and escaping | 4–7 |
| Windows distribution | Reproducible local `.pyz` and ZIP [candidate](RELEASE_READINESS_2026-12-06.md) | RELEASE CANDIDATE | Publish versioned runnable artifact after approval, download afresh, follow quickstart from clean directory | 3–5 |
| GitHub Actions automation | No `.github/workflows` or hosted run | NOT STARTED | Add a narrow test/build workflow, then record an actual hosted run; optional under organizer form | 2–4 |

The ranges are engineering estimates and overlap where work is shared; summing every row would overstate a serial plan. The full Option B wish list still exceeds the available 21–31 focused hours. The immediate critical path is the coherent source/approval → Git-scoped behavioral comparison → Passport/replay walkthrough, followed by Windows publication and fresh-download validation. Model drafting, MCP external-client validation, dashboard and hosted CI should consume remaining time only after that release floor is secure. No P0 cut or release publication is approved by this review.

The new `intake-requirements` CLI was run against the pinned public promotion-engine `README.en.md`: source SHA-256 `4181dcd8e47ee792fdddc2715811cab707c3510844c693c6f3910476c0ff9a46`, 51 blank-line blocks, one block carrying a heuristic ambiguity marker. The ignored local output is `dist/real-world/promo002-readme-intake-draft.json`. These blocks include headings and examples; they are **not** 51 verified business clauses. The command creates no executable contract and no approval. Synthetic intake tests checked line ranges, source hash, invalid/binary input and overwrite rejection; an independent human clause-selection study remains open.

The independently approved PROMO-002 verifier supplies a real-policy proof within a narrow distinct-item sequential scope. Its two failing scenarios expose **one** deliberately seeded remaining-balance cap bypass. The corrected run restores the exact original upstream source and commit. This is not a historical upstream defect or independently engineered correction. Beancount remains a separate accounting-domain validation track; synthetic cases remain in place. See the [product validation report](PROMO002_PRODUCT_VALIDATION_2026-12-06.md), [research comparison](REAL_WORLD_VALIDATION_2026-12-05.md) and [requirements audit](../../competition/REQUIREMENTS_AUDIT_2026-12-06.md).
