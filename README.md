# Veridicta

**Don't trust the code. Trust the evidence.**

Veridicta is a local-first business-rule verification tool. It compares an approved contract with recorded observations or explicitly authorized local execution, classifies changes such as new regressions and pre-existing violations, and produces replayable Software Change Passports. Human approval remains the source of business-rule authority; model suggestions and source mappings are not approval.

**Status: Phase 2 in progress.** [Phase 1 research](docs/research/PHASE1_GATE.md) established the [MVP baseline](docs/requirements/MVP_SCOPE.md). The CLI validates local contracts, generates boundary scenarios, and reports clause-linked discrepancies with single-case replay. Verification will never be represented as a guarantee that software is bug-free.

This is an independent open-source project being prepared for the OpenAI and GeeksforGeeks Build with Codex Challenge. The developer-supplied [submission instructions](competition/COMPETITION_RULES.md) establish mandatory deliverables; the separate judging weights remain provisional. The developer's working submission cutoff is **25 December 2026 at 23:00 Asia/Calcutta**; the organizer's exact time and zone remain unverified. The target is a useful solo-developer MVP, with scope chosen through evidence rather than the breadth of the initial concept.

## Current work

The product includes deterministic contract validation, boundary generation, recorded change comparison, sequential PROMO-002 verification, replay/fix checks, exact source-span linking, offline Passports, a bounded MCP interface, and a case-level dashboard. The integrated source-to-verdict workflow is still limited to recorded evidence. See the [one-command judge walkthrough](docs/research/END_TO_END_WORKFLOW_DEMO_2026-12-10.md), [product status and limits](docs/research/PRODUCT_WORKFLOW_2026-12-10.md), [project state](PROJECT_STATE.md), [roadmap](docs/ROADMAP.md), and [task tracker](docs/TASKS.md). The [judge-facing evidence pack](competition/evidence-pack/README.md) distinguishes observed results from plans and limitations.

![Proposed Veridicta change assurance flow](docs/architecture/veridicta-flow.svg)

The diagram separates the current intake/verification path from the optional local-model pilot. In recorded mode, observations are checked but target code is not executed. Explicitly trusted execution is a separate path and runs with the user's permissions; it is not a sandbox.

## Intake a public requirement source

`intake-requirements` reads a local UTF-8 text or Markdown file, preserves its SHA-256 and line ranges, and flags a few ambiguous words for review. It produces an **unapproved, nonexecutable draft**. It does not infer a business contract, approve a rule, invoke a model, fetch a URL or run source code.

```powershell
python -B -m veridicta intake-requirements path/to/public-policy.md --locator https://example.org/policy --json dist/policy-draft.json
```

The locator is a reviewer-supplied reference; the command reads only the local file. The output path must be new. A genuine pinned public README intake was exercised in the [Option B status review](docs/research/OPTION_B_STATUS_2026-12-06.md), with the limits of paragraph extraction recorded there. Human clause selection and executable-contract approval remain separate steps.

To link selected spans to an **already approved** contract, a reviewer writes a JSON list such as `[{"clause_id":"PROMO2-ITEM-LIMIT","span_id":"span-141","reviewer":"name","reason":"supplementary context only"}]`. Use the actual span and clause IDs from your files. Then run:

```powershell
python -B -m veridicta link-requirements path/to/public-policy.md dist/policy-draft.json path/to/approved-contract.json path/to/reviewer-mappings.json --json dist/source-link.json
```

The command checks exact source bytes, draft, approval and IDs; it reports unmapped clauses. Reviewer identity and policy interpretation are locally attested. For PROMO-002, pass `--source-link dist/source-link.json` to `verify-refund-sequence` or `assess-refund-sequence-fix` to display the mapping in the Passport. [Validation and limits](docs/research/SOURCE_LINK_INTEGRATION_2026-12-07.md).

## Assess a recorded software change

To compare existing Passports in a self-contained local index, run `python -B -m veridicta dashboard first-passport.json second-passport.json --html dashboard.html`. The dashboard shows recorded classifications and risk flags with search and filters; it does not execute code or re-verify business rules. See [scope and local validation](docs/research/OFFLINE_DASHBOARD_2026-12-07.md).

The recorded Git `assess` command can also take `--source-link source-link.json`. The link must match the candidate contract artifact exactly; the Passport then shows both locally attested source-to-clause links and Git path mappings. A [synthetic integration check](docs/research/SOURCE_LINK_INTEGRATION_2026-12-07.md) exercised this joined view without changing verdicts.

Create a local synthetic repository, paired observations, and reviewer artifacts:

```sh
python -B -m examples.change_assessment_demo --output dist/my-change-demo
python -B -m veridicta assess dist/my-change-demo/data/original-manifest.json --repo dist/my-change-demo/repo --html dist/my-change-demo/review.html
python -B -m veridicta assess-fix dist/my-change-demo/data/original-manifest.json dist/my-change-demo/data/fixed-manifest.json --repo dist/my-change-demo/repo
```

The first command refuses to replace an existing output directory, so choose another output directory for a later run. The original assessment intentionally exits `1` for a new regression and missing observation; `assess-fix` keeps both reports and checks the related controls. Open the generated HTML locally to review the Software Change Passport. Recorded outputs and reviewer names are declarations, not authenticated execution or approvals. Changed paths without reviewer-attested requirement mappings and untested requirements remain visible as unknowns. The example is synthetic and is not an approved business policy.

An optional local stdio MCP adapter exposes validation, scenario generation, recorded verification, change assessment, and evidence retrieval from a selected data root. It needs the separately installed MCP Python SDK; the core CLI and zipapp do not. The [public MCP companion prerelease](https://github.com/voonnagowriganesh/veridicta/releases/tag/v0.1.0rc2-mcp1) has a [quickstart](docs/MCP_RELEASE_QUICKSTART.md) and [external-client check](docs/research/MCP_RELEASE_2026-12-25.md). It exposes no target-code execution tool.

## Controlled live change validation

The demo generator also creates two pinned Git revisions containing **synthetic, explicitly trusted** Python targets and a shared case set. From a fresh output directory:

```sh
python -B -m examples.change_assessment_demo --output dist/my-live-demo
python -B -m veridicta assess-live dist/my-live-demo/data/live-manifest.json --repo dist/my-live-demo/repo --trust-local-code --html dist/my-live-demo/live-passport.html
python -B -m veridicta assess-live-fix dist/my-live-demo/data/live-manifest.json dist/my-live-demo/data/fixed-live-manifest.json --repo dist/my-live-demo/repo --trust-local-code
```

The original live run exits `1` for a seeded regression and a persistent violation. The fixed run exits `0` for corrected recorded controls while retaining the persistent violation for review. This mode executes the exact Python source stored in the selected Git commits, records source hashes, and uses identical inputs for both revisions. The trust flag is required. Trusted code runs with your user permissions; these commands are for the generated synthetic fixture only. Separately, [real-world validation](docs/research/REAL_WORLD_EXECUTION_2026-12-05.md) executed pinned Beancount and promotion-refund implementations inside restricted Docker containers, then imported their observations into Veridicta. The product's normal execution trust boundary remains unchanged.

## Run the recorded-observation example

From the repository root with Python 3.11 or later:

```sh
python -B -m veridicta validate examples/leave-contract.json
python -B -m veridicta verify examples/leave-contract.json examples/leave-observations.json
```

Exit status `0` indicates valid input with no discrepancies, `1` indicates discrepancies, and `2` indicates a usage or input error. The synthetic example intentionally reports one discrepancy under clause `L-OVER-BALANCE`.

Schema version 1 evaluates the first matching rule. Conditions in a rule must all match, and the final rule provides the fallback. Integer fields support `eq`, `gt`, `gte`, `lt`, and `lte`. Boolean fields support `eq`. Comparisons accept a literal of the field's declared type or a field of the same type. Outcomes are strings, integers, or booleans. Record rule priority and resolve open questions before attesting to the contract version. Approval is a local reviewer attestation. Reports include inputs, outputs, source text, and locators, so use public-safe sample data when sharing them.

## Generate, verify, and replay

```sh
python -B -m veridicta generate examples/discount-contract.json
python -B -m veridicta run examples/discount-contract.json examples/trusted_targets.py discount_defect --trust-local-code
```

The defective discount example returns exit status 1 with two discrepancies at 10,000 cents. For a single-case replay, invoke `python` with the report row's `replay_args` from the same working directory. Switch the callable to `discount_correct` to retest that input against the corrected implementation. The report records the contract hash, source clause, inputs, expected and observed values, environment, and the target or observations hash. Compare those hashes when reviewing a replay.

The generator probes integer boundaries and both boolean values. It lists clauses that no generated scenario reached so a reviewer can investigate whether the rule is shadowed or the grid missed it. That list reflects sampled coverage. The grid is limited to 10,000 cases. Generated wrong-type examples describe verifier rejection and are separate from valid inputs passed to trusted targets.

Only run a Python file you trust. It executes with your user permissions and can read files and contact the network. Use recorded observations to compare outputs without loading a target.

## Import external execution evidence

`import-external` reads an approved contract, normalized observations, raw upstream output, and adapter source through a versioned manifest. It checks local SHA-256 values, case IDs, and direct raw-to-normalized fields where present; it then applies the same deterministic verifier. It never executes the adapter or upstream code. The report calls upstream provenance **declared and unverified** because local hashes cannot authenticate who produced the files. A nonexecuted case is classified as invalid input, execution failure, unsupported scenario, or unknown result, with no Boolean contract verdict.

```powershell
python -B -m veridicta import-external experiments/real_world/external_bc001_baseline.json --root . --html dist/real-world/bc001-import.html
python -B -m veridicta import-external experiments/real_world/external_bc001_seeded.json --root . --html dist/real-world/bc001-seeded-import.html
python -B -m veridicta import-external experiments/real_world/external_promo001_baseline.json --root . --html dist/real-world/promo001-import.html
```

These commands replay the preserved recordings in ignored `dist/real-world/`; the seeded Beancount import intentionally exits 1. See the [public-safe Passports](competition/evidence-pack/real-world/) and [execution record](docs/research/REAL_WORLD_EXECUTION_2026-12-05.md) for the original restricted Docker runs and reconstruction commands. PROMO-001 verifies the cap category; exact refund amounts were checked separately in the experiment evidence.

## Check a sequential trace

`verify-trace` checks whether cumulative approved amounts in a recorded, ordered trace exceed one contract limit. It reports the first failing position and prefix from the start. No global counterexample minimization is claimed. The included contract is a **synthetic fixture**, with no approval for a real refund or accounting rule.

```powershell
python -B -m veridicta verify-trace examples/synthetic-trace-contract.json examples/synthetic-trace-defect.json
python -B -m veridicta verify-trace examples/synthetic-trace-contract.json examples/synthetic-trace-clean.json
```

The first command exits 1 with a three-event counterexample; the second exits 0. This records a single resource's sequential order and does not establish concurrent transaction safety or authenticate the event producer.

## Execute a pinned sequential change

The live trace path executes exact Python Git blobs for a baseline and candidate on the same operations. It requires an explicit trust flag because the selected source runs with your user permissions. The included fixture and contract are synthetic. The generated candidate defect first fails at operation 2; the corrected candidate passes the same sequence.

```powershell
python -B -m examples.trace_change_demo dist/trace-live-run
python -B -m veridicta assess-trace-live dist/trace-live-run/data/live-manifest.json --repo dist/trace-live-run/repo --trust-local-code --html dist/trace-live-run/live-passport.html --json dist/trace-live-run/live-passport.json
python -B -m veridicta assess-trace-live-fix dist/trace-live-run/data/live-manifest.json dist/trace-live-run/data/fixed-live-manifest.json --repo dist/trace-live-run/repo --trust-local-code --json dist/trace-live-run/live-fix-check.json
```

The first assessment intentionally exits 1 and the fix check exits 0. See the [execution record](docs/research/SEQUENTIAL_EXECUTION_2026-12-06.md) for upstream refund sequences checked separately against the approved PROMO-001 rule.

## Verify an approved real refund sequence

[PROMO-002 v2](experiments/real_world/promotion_refund_sequence_contract_v2.json) is developer-approved for exact-cent, distinct, single-quantity sequential refunds. Veridicta verifies recorded per-operation refunds and cumulative totals without executing their producer. The public [baseline, seeded candidate and correction observations](competition/evidence-pack/real-world/) can be compared directly:

```powershell
python -B -m veridicta assess-refund-sequence-fix experiments/real_world/promotion_refund_sequence_contract_v2.json competition/evidence-pack/real-world/promo002-baseline-observations.json competition/evidence-pack/real-world/promo002-seeded-observations.json competition/evidence-pack/real-world/promo002-fixed-observations.json
python -B -m veridicta verify-refund-sequence experiments/real_world/promotion_refund_sequence_contract_v2.json competition/evidence-pack/real-world/promo002-seeded-observations.json --case one_cent_cap
```

The three-way check exits 0 after finding two seeded regressions resolved by the correction; the single-case replay intentionally exits 1. [Actual restricted Docker execution, source hashes, replay and limits](docs/research/PROMO002_PRODUCT_VALIDATION_2026-12-06.md) are documented separately. The seeded change is a local derivative of public upstream code, not an upstream historical defect. The product CLI reads observations only; Docker execution requires a separate reviewed local command.

## Join requirement evidence in a recorded workflow

`workflow` joins exact source text, its deterministic intake draft, an already approved contract, reviewer-authored clause/span mappings and existing verification evidence. It supports the `refund_sequence_recorded` and `paired_git_recorded` manifest modes. The result is a Software Change Passport, with optional offline HTML:

Run a complete synthetic walkthrough that creates isolated Git revisions, extracts source spans, binds a synthetic mapping to the existing approved synthetic contract, and emits a Passport:

```powershell
python -B -m examples.workflow_demo --output dist/workflow-demo
```

Open `dist/workflow-demo/workflow-passport.html` and inspect `workflow-passport.json`. The demonstration uses recorded synthetic observations; its fixture mapping/reviewer and contract approval are not real stakeholder attestations, and it does not execute the generated target code. It shows one compliant case, one pre-existing violation, one approved change, one new regression, and one missing observation. Unmapped clauses remain visible. The output directory must be new for each run.

```powershell
python -B -m veridicta workflow workflow.json --workspace . --json passport.json --html review.html
```

All manifest artifacts must be relative to the selected workspace and remain within its resolved directory. The contract must already be approved; this command does not draft or approve policy. Both workflow modes consume recorded observations and do not execute the target implementation. See the [workflow checkpoint](docs/research/PRODUCT_WORKFLOW_2026-12-10.md) for the supported fields, reproduction results and limits. Direct target execution remains a separate explicitly trusted workflow.

## Build and check a release candidate

```sh
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s experiments -v
python -B scripts/build_release.py dist/veridicta.pyz
python -B dist/veridicta.pyz verify examples/leave-contract.json examples/leave-observations.json
python -B scripts/build_release_bundle.py dist/veridicta-0.1.0rc2-windows.zip
```

The zipapp requires Python 3.11+. The leave example intentionally exits 1. The Windows bundle includes a [quickstart](docs/RELEASE_QUICKSTART.md), approved PROMO-002 recorded example, license and per-file hashes. [v0.1.0rc2](https://github.com/voonnagowriganesh/veridicta/releases/tag/v0.1.0rc2) was published and freshly downloaded with matching SHA-256; see the [release record](docs/research/PUBLIC_RELEASE_2026-12-16.md). The optional MCP source bundle has a separate [build and validation record](docs/research/MCP_RELEASE_2026-12-25.md).

## Repository layout

| Folder | Contents |
| --- | --- |
| `veridicta/` | Product package with the CLI, contract validation, and recorded-observation verification |
| `tests/` | Product integration tests |
| `scripts/` | Standalone release-candidate builder |
| `examples/` | Synthetic contracts and observation files for the CLI |
| `experiments/` | Phase 1 research probes, fixtures, and tests |
| `docs/` | Requirements, architecture, research, and delivery plans |
| `competition/` | Submission requirements and lifecycle evidence |

## Contributing and security

Read [CONTRIBUTING.md](CONTRIBUTING.md) for the current contribution workflow. Report vulnerabilities using [SECURITY.md](SECURITY.md). The repository is public: do not add credentials, private session transcripts, proprietary material, or unsanitized evidence.

## License

Licensed under [Apache License 2.0](LICENSE).
