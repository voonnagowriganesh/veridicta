# Product workflow and lifecycle checkpoint — 2026-12-10

## Scope and acceptance

This increment connects existing source intake, approved-contract linking, Git paired assessment or PROMO-002 comparison, and Software Change Passport rendering under `veridicta workflow`. The workflow accepts only a versioned manifest whose artifact paths stay within the selected workspace and whose files obey existing size limits. It does not approve contracts, infer authoritative business rules, execute a target implementation, authenticate reviewer identity, or change the established execution trust boundary.

The two supported modes are:

| Mode | Inputs | Product check | Output and limit |
| --- | --- | --- | --- |
| `refund_sequence_recorded` | Exact source bytes, deterministic intake draft, approved PROMO-002 contract, reviewer-attested mappings, baseline/candidate/fixed observation files | PROMO-002 three-way fix assessment and source-to-contract identity checks | Refund Passport with seven scenario comparisons; observations are recorded input and not freshly executed |
| `paired_git_recorded` | Exact source, deterministic draft, contract byte-identical to the candidate contract, reviewer-attested mappings, paired Git change manifest | Existing Git-scoped change assessment joined to source-link evidence | Generic Software Change Passport; the underlying assessor's provenance and trust limits still apply |

For the second mode, the workflow test constructs a temporary Git repository and demonstrates the full join with one new regression. Its exact candidate contract is used for the source link; reserialized lookalike contracts are not accepted as the candidate identity. Source span mappings remain local attestations, not proof of policy fidelity.

## Reproduction and observed results

From the repository root, Python 3.11+ and the project `.venv`:

```powershell
.\.venv\Scripts\python.exe -B -m veridicta workflow dist/real-world/promo002-workflow-dec8.json --workspace . --json dist/real-world/promo002-workflow-passport-dec10-final.json --html dist/real-world/promo002-workflow-review-dec10-final.html
```

The manifest and referenced local artifacts are retained under ignored `dist/`; the generated report is also ignored. The observed command exited `0`, returned 7 cases, 2 source-link spans and 5 clauses unmapped to the README. Python's `html.parser` parsed the generated 44,835-byte HTML. It contains the integrated workflow section and says explicitly that the command did not execute a target. This run reuses the previously reviewed pinned README source, approved PROMO-002 v2 contract, limited context mappings and existing baseline/seeded/restored observations. No new upstream execution is claimed.

Tests added in `tests/test_workflow.py` cover both workflow modes and workspace path rejection. A paired workflow fixture runs `examples.change_assessment_demo` to produce test inputs, builds an isolated temporary Git repository, commits its test evidence, then invokes the product assessor. This is a product integration test, not a public-policy execution result.

The first full-suite attempt exposed two integration mistakes: the Passport renderer appended workflow HTML before initializing its summary, and the paired test compared a digest against a field intentionally omitted from its display projection. The fixes moved the workflow section after summary construction and compare the assessed candidate digest to the exact workflow contract digest. The targeted workflow/refund/source-link run then passed 17/17; the isolated paired-workflow case passed before the final full rerun.

## Product scope and honest status

| Capability | Current implementation | Remaining acceptance |
| --- | --- | --- |
| Natural-language requirement ingestion | Deterministic local UTF-8 span extraction with source hash | Broader held-out public-source review and better clause selection UX |
| Local AI-assisted requirement intelligence | Explicitly trusted optional local model subprocess; bounded, unapproved suggestions; one 4B holdout showed 1/3 classifications correct | Better ambiguity performance, resource/network isolation, wider independent holdout and integrated reviewer UI; never an approval oracle |
| Contract drafting and human approval | Existing versioned contract validation and local approval attestations; workflow consumes an already approved contract | Guided draft-to-review UI; reviewer identity remains unauthenticated |
| Git change analysis | Paired baseline/candidate assessment, changed paths and statuses, expected-change attestations | Broader mappings and real-user usability; no automatic semantic mapping claim |
| Requirement-to-code mapping | Exact source span to clause and candidate-contract digest handoff; PROMO README context remains limited | Human-supported implementation mapping remains unconfirmed and must not be inferred |
| Behavioral Twin | Recorded baseline/candidate/fix comparisons and synthetic controls | A calibrated reusable model of expected state transitions across domains is not complete |
| Adversarial scenarios | Deterministic scenario generation and targeted boundary/seeded-defect cases | Generalized adversarial generation and independent holdout corpus |
| Sequential verification | Approved PROMO-002 exact-cent verifier and separate approved sum-cap trace mode | Broader domain contracts require separate approval; concurrency and persistence are unsupported |
| Counterexample replay | Product replay commands and checked local Docker raw evidence for PROMO-002 | More generic automatic minimization; only first failing prefixes are not globally minimal by default |
| Fix verification | Baseline/seeded/restored comparisons; restored PROMO-002 source is original upstream, not a new engineered fix | Broader independently fixed candidate evidence |
| Software Change Passport | Escaped offline static reports for change, trace, refund and imported observations | General schema/versioned renderer and richer report navigation |
| MCP | Bounded stdio server, five tools, one independent local JSON-RPC smoke, no runner tool | Third-party desktop-client interoperability and distribution packaging |
| Reviewer dashboard | User-approved case-level, two-Passport offline dashboard; indexes supplied classifications | Link verification in packaged bundle and generalized Passport discovery tests |
| Windows distribution | Public `v0.1.0rc1` with fresh-download smoke | Current-source candidate reproduced twice and clean-extracted locally; [check](WINDOWS_RELEASE_CANDIDATE_2026-12-10.md) | Current candidate still labels itself `0.1.0rc1`, while the public tag targets older `f91702a`; choose a new version, finish final review, and obtain publication approval before fresh-download validation |
| GitHub Actions | Pinned read-only Windows workflow | Hosted [run 48601017553](https://github.com/voonnagowriganesh/veridicta/actions/runs/48601017553) passed all steps on `f74e553` | Retest each changed/submitted commit; run does not represent any later local edits |

## Lifecycle evidence and next actions

Initial workflow-checkpoint validation before the one-command demo: **67/67 product tests passed in 84.945 seconds; 9/9 research tests passed in 2.670 seconds.** The Edge browser smoke reported 12 cases, 5 clean, 6 finding/review, 1 invalid, search/filter/empty state/escaping/responsive checks passed and zero page errors. Two fresh Windows bundle builds were byte-identical at SHA-256 `26319d2c9c644b3ce89abaedcf1e401aaaa2c22cbbeb97bd42d8d3dfb11a575a` (64,448 bytes); archive member checks passed. Fresh extraction ran version and recorded PROMO-002 review with exit 0, parsed its HTML, and returned expected exit 1 for the seeded one-cent replay. The extracted bundle also ran the new `workflow` command (exit 0, seven cases, two links, five unmapped clauses); its HTML parsed and retained the recorded-only explanation. From that extraction, the bundled dashboard indexed a copied PROMO-002 JSON Passport (CLI exit 0) and its emitted relative `passport.json` and `review.html` links both pointed to files present beside the dashboard. At that checkpoint, `scripts/check_local_links.py` found 70 Markdown files and zero missing local targets; `git diff --check` found no whitespace errors (only line-ending normalization warnings). The path privacy scan checked one configured local profile marker only; it is not a general DLP review. The later full-suite and link counts are in the [December 10 demo report](END_TO_END_WORKFLOW_DEMO_2026-12-10.md) and [follow-up validation](#december-10-follow-up-validation). Hosted run 48601017553 passed for source commit f74e553 before the later local demo increment.

The detailed lifecycle files remain `IN_PROGRESS`; the existence of the eight records does not mean each stage is complete. Current work contributes to Understand (source authority boundaries), Plan (deadline/priorities), Build (workflow and judge-demo integration), Test (product/research/browser/hosted suites), Review (developer-approved dashboard plus explicit limitations), Document (linked reports), Ship (existing release floor plus unreleased candidate), and Automate (successful hosted Windows CI on `f74e553`). No new release or competition submission has occurred.

As of 2026-12-10, 14 calendar days remain to the December 24 product target and 17 to the December 27 internal deadline. The official cutoff time/zone remains `UNKNOWN`. Critical path: (1) full regression and clean Windows `.pyz` build from current source; (2) package/release privacy and dependency review; (3) one fresh local extraction/install run; (4) inspect dashboard/report relative links in that bundle; (5) update competition matrix from evidence; (6) prepare final submission draft and request human approval for any publication or submission. Model quality, general semantic Git mapping, broader MCP clients, concurrency and more domains remain deferred unless the critical path is complete.

## Security and provenance limits

The workspace workflow validates bounded local artifact paths and exact identities. These checks are not a sandbox. The optional model adapter executes a reviewed local runtime with current-user permissions; the trusted Python/Docker execution paths retain their separate explicit gates. Workflow metadata and reviewer names are local attestations. Recorded mode does not establish that a claimed implementation produced the supplied observations. Existing PROMO-002 Docker raw outputs were checked in prior work, but this December 10 workflow only reuses those observations.

## Dependency, license and public-artifact review

The standalone ZIP was inspected: it contains the Veridicta Python package, `LICENSE`, quickstart and four synthetic PROMO-002 JSON examples. The package's runtime imports are Python standard library plus internal Veridicta modules; the MCP SDK import is confined to the optional `mcp_server` module and is not imported by ordinary CLI startup. No third-party package is copied into the ZIP. The project license is Apache-2.0.

The local project `.venv` has optional `mcp==2.3.0` (installed distribution metadata: MIT) and its transitive development/runtime packages; they are not bundled in the ZIP. The isolated ignored browser environment has `playwright==1.65.3` (metadata: Apache-2.0) and `greenlet==3.5.6` (metadata: MIT AND PSF-2.0); those are test-only and not bundled. The local llama.cpp runtime and Qwen3 model are not bundled; license/provenance references and measured 1/3 holdout classification are in [the local model record](LOCAL_AI_PRODUCT_2026-12-08.md). The validated public business-policy repositories and their license decisions remain in the [real-world comparison](REAL_WORLD_VALIDATION_2026-12-05.md) and per-project records.

This is a bounded package/dependency review, not a complete license scan of every transitive package in the local optional MCP environment. A bounded scan of the new ZIP found no configured local-profile path marker; this is not a general secret scanner or DLP certification. The local bundle's archive members and SHA-256 manifest matched. It remains an unpublished candidate pending human approval and final review of the public diff.

## December 10 follow-up validation

After the initial workflow/package validation above, the repository added a one-command synthetic judge walkthrough and test. A fresh final run passed **68/68 product tests** (64.67 seconds), **9/9 research tests** (1.38 seconds), and the link checker found **74 Markdown files with 0 missing local targets**. `python -B -m examples.workflow_demo --output dist/workflow-demo-final-dec10` completed successfully; the emitted JSON parsed, the self-contained HTML passed Python's standard HTML parser, and neither contained the configured personal absolute-path marker. The demo's observation mode remains `paired_recorded_observations`; it does not execute generated source. Exact scenario counts and limitations are in [the demo report](END_TO_END_WORKFLOW_DEMO_2026-12-10.md). These local follow-up changes are not covered by hosted run `48601017553`.
