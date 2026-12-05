# Veridicta

**Don't trust the code. Trust the evidence.**

Veridicta is a proposed local-first, evidence-driven software assurance platform. Its aim is to challenge software implementations against approved business intent and produce reproducible verification evidence. It is intended for human-written and AI-generated software.

**Status: Phase 2 in progress.** [Phase 1 research](docs/research/PHASE1_GATE.md) established the [MVP baseline](docs/requirements/MVP_SCOPE.md). The CLI validates local contracts, generates boundary scenarios, and reports clause-linked discrepancies with single-case replay. Verification will never be represented as a guarantee that software is bug-free.

This is an independent open-source project being prepared for the OpenAI and GeeksforGeeks Build with Codex Challenge. The developer-supplied [submission instructions](competition/COMPETITION_RULES.md) establish mandatory deliverables; the separate judging weights remain provisional. The hard internal submission deadline is **27 December 2026**. The target is a useful solo-developer MVP, with scope chosen through evidence rather than the breadth of the initial concept.

## Current work

Phase 0 established the repository foundation. Phase 1 selected a local, domain-independent contract-to-evidence workflow, using synthetic discount, refund, and HR examples for research. See the [Phase 1 gate](docs/research/PHASE1_GATE.md), [project state](PROJECT_STATE.md), [roadmap](docs/ROADMAP.md), and [task tracker](docs/TASKS.md). The [judge-facing evidence pack](competition/evidence-pack/README.md) links only observable work.

![Proposed Veridicta change assurance flow](docs/architecture/veridicta-flow.svg)

The diagram marks existing code, bounded pilots, and planned integration. The paired change assessment, static Passport, and bounded MCP adapter now have initial product implementations. Model suggestions require human approval; recorded evidence does not execute target code.

## Assess a recorded software change

Create a local synthetic repository, paired observations, and reviewer artifacts:

```sh
python -B -m examples.change_assessment_demo --output dist/my-change-demo
python -B -m veridicta assess dist/my-change-demo/data/original-manifest.json --repo dist/my-change-demo/repo --html dist/my-change-demo/review.html
python -B -m veridicta assess-fix dist/my-change-demo/data/original-manifest.json dist/my-change-demo/data/fixed-manifest.json --repo dist/my-change-demo/repo
```

The first command refuses to replace an existing output directory, so choose another output directory for a later run. The original assessment intentionally exits `1` for a new regression and missing observation; `assess-fix` keeps both reports and checks the related controls. Open the generated HTML locally to review the Software Change Passport. Recorded outputs and reviewer names are declarations, not authenticated execution or approvals. Changed paths without reviewer-attested requirement mappings and untested requirements remain visible as unknowns. The example is synthetic and is not an approved business policy.

An optional local stdio MCP adapter exposes validation, scenario generation, recorded verification, change assessment, and evidence retrieval from a selected data root. It needs the separately installed MCP Python SDK; the core CLI and zipapp do not. See [adapter source](veridicta/mcp_server.py) and [SDK smoke](experiments/option_b_product_mcp_smoke.py). It exposes no target-code execution tool.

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

## Build and check a release candidate

```sh
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s experiments -v
python -B scripts/build_release.py dist/veridicta.pyz
python -B dist/veridicta.pyz verify examples/leave-contract.json examples/leave-observations.json
```

The zipapp requires Python 3.11+. The example command intentionally exits 1. Windows is the first release target. The Windows candidate has passed the local checks; the versioned release is pending review. See the [delivery order](docs/ROADMAP.md#delivery-order) for MCP, API, and dashboard plans.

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
