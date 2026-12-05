# Conditional Option B feasibility handoff

2026-12-03, Asia/Calcutta. Task RES-003. The developer approved Option B as the competitive MVP target and Option A as the minimum reliable release floor. This approval covers isolated feasibility experiments and architecture preparation. Production architecture and large-scale implementation still require review. The developer separately authorized committing and pushing this documentation checkpoint to continue on another laptop.

## Approved scope matrix

| Priority | Capability | Current evidence and acceptance boundary |
| --- | --- | --- |
| P0 | Natural-language intake, AI-assisted rule and acceptance-criteria extraction, ambiguity and missing-rule detection | Manual clause text and unresolved metadata exist. Gate 1 must demonstrate local model drafting and human review. |
| P0 | Human-approved executable contracts and business invariants | Version-attested scalar contracts exist. Gate 4 must demonstrate a meaningful invariant across operations. |
| P0 | Git identity/diff and mapping changes to approved requirements | Product implementation pending. Gate 2 must distinguish human-verified mappings, heuristic suggestions and unmapped paths. |
| P0 | Baseline/candidate verification, adversarial generation and counterexamples | Scalar generation and clause-linked findings exist. Gates 3?4 test paired workload and cross-operation detection. |
| P0 | Replay, independent fix verification and Software Change Passport | Single-case replay and fixture-based retest exist. Gate 6 adds revision and workload attribution, provenance and fix evidence. Passport remains proposed. |
| P0 | Local MCP | Pending. Gate 5 validates four bounded tools without execution authority. |
| P0 | Reproducible benchmark and Windows runnable release/setup | Existing synthetic suites and Windows zipapp smoke evidence. Expanded benchmark, reviewed setup and versioned publication pending. |
| P1 | Interactive dashboard, test integrity, removed tests/weakened assertions, mutation pilot | Reviewer dashboard strongly preferred. Gate 7 checks usability with representative evidence. Test integrity is a separate research item. |
| P1 | Richer stateful invariants, selected concurrency/idempotency, REST, orchestration and tracing | Evaluate narrowly. Gate 4's P0 invariant can use a bounded duplicate-operation fixture. Consider REST, LangGraph, LangChain, Langfuse or OpenTelemetry only for evidenced needs. |

Material narrowing of any P0 capability requires developer approval with evidence and alternatives. Detailed historical implementation statuses and risks are in the [audit matrix](../requirements/PRODUCT_SCOPE_MATRIX.md).

## Experiment plan and latest observations

On Windows, Python 3.11.9 and Node were available. No Ollama or llama-cli command was found and MCP was absent from the checked Python environment. The sandboxed attempt to install mcp==1.26.0 found no distribution and the GitHub release metadata request failed to connect. Escalated retries were interrupted when the developer redirected work to this handoff. The expected ignored dependency folder and release metadata were absent at the handoff check. No gate experiment completed in this session. Prior results remain in the [test record](../../competition/lifecycle/04-TEST.md).

| Gate | Time box (focused hours) | Experiment and acceptance | Handoff state |
| --- | ---: | --- | --- |
| 1. Requirement intelligence | 3?5 | Pin a Windows local runtime and licensed model, then run ~12 synthetic clear/ambiguous/conflicting clauses. Capture valid structured proposals, source-span accuracy (pilot target ?80%), unsupported cases, questions, omissions, latency, peak memory and hardware. Compare with manual drafting. Reviewers approve executable contracts by digest. | Runtime unavailable in checked environment. Retry on the next laptop. |
| 2. Git scope | 2?3 | Read two controlled revisions and diff paths including rename/unmapped paths. Capture commit IDs and dirty state. Demonstrate declared, reviewer-verified and heuristic mapping categories and explicit unknowns. | Queued. No target execution needed. |
| 3. Behavioral Twin | 2?3 | Ingest matched recorded observations for clean, pre-existing violation, approved change and new regression cases. Classify each against approved expectations and preserve missing observations as unknown. | Queued. Depends on stable corpus IDs and versioned expectations. |
| 4. Adversarial invariant | 2?4 | Run a synthetic resettable duplicate-refund sequence or ingest its controlled trace. Clean control has zero findings; defective variant violates a cumulative invariant with a reproducible sequence. Record limits for retry and concurrency. | Queued. No arbitrary repository execution. |
| 5. MCP | 2?3 | Use official Python SDK client and local stdio server to validate contracts, generate scenarios, retrieve evidence and verify recorded observations. Test malformed arguments, disallowed paths and attempts to select execution. No shell or runner tool. | SDK setup attempted; no successful protocol session. |
| 6. Evidence and fix | 2?3 | Capture contract/workload digests, revisions, values, run mode and exact replay; reject identity mismatch. Re-run a fixed case and related controls with preserved original results. | Queued. Prior CLI replay tests remain valid. |
| 7. Reviewer | 2?3 | Show a lightweight interactive fixture report. Ask a reviewer to find requirements, coverage, a finding, replay result and Passport without reading CLI JSON. Record mistakes and feedback. | Queued. Reviewer access is a dependency. |

Total 15?24 focused hours. Do Git, workload, invariant and evidence work in parallel with machine setup where possible for a solo developer. Prioritize getting a coherent paired-recording slice to a reviewer. Apply one time box per gate, record blocked requirements and escalate scope trade-offs before reducing P0.

## Architecture recommendation for review

Keep one modular Python process and versioned artifact interfaces. The existing deterministic evaluator, generation and replay are the only pieces with repository execution evidence. Extend through replaceable adapters for bounded Markdown/text intake, approved contracts, read-only Git, paired recorded observations, deterministic invariants, and local Passport storage. MVP storage alternatives are versioned JSON or SQLite if history/search demands it. Prefer simple CLI orchestration, an optional local llama.cpp/Ollama model adapter, official SDK stdio MCP and a lightweight local reviewer view. Add FastAPI only for a concrete API consumer, agent graphs only for measured orchestration needs, and redacted local logs before external tracing. Microservices would increase setup and operations for this solo Windows-first workflow. The recommendation remains provisional until gate review. [Technology alternatives and sources](../requirements/PRODUCT_SCOPE_MATRIX.md#technical-choices-to-evaluate).

Apply authorized project roots, structured tool arguments and bounded file reads. Treat repository content and model drafts as untrusted data. Models cannot approve rules or execute targets. Recorded verification never loads code and must be labeled as recorded. Trusted Python needs separate explicit human approval and runs with host privileges today. Evaluate timeout, resource/process cleanup and environment minimization in an isolated pilot. A subprocess alone does not enforce filesystem or network isolation. Evaluate stronger OS isolation before any future untrusted execution decision. Do not route secrets through tools or exports.

## Benchmark and conditional roadmap

Use at least two public-safe synthetic domains, clean controls and known seeded defects. Include scalar threshold, unintended regression, approved change, and one duplicate-operation/state invariant if feasible. Record detection per defect, false positives, repeatable counterexample and fix checks, mode/provenance, runtime and memory. Keep historical synthetic measurements separate. Pin all inputs, versions and reproduction commands. Preserve the current runnable foundation throughout and preserve a runnable Option A once its integrated workflow passes.

As of December 3, there are 21 calendar days to December 24 and 24 to December 27. Assume provisionally 8?12 focused hours per week alongside employment, about 24?36 hours over three weeks. The 15?24 hours of gates plus a preliminary 24?40 hours for integrating and hardening A or 38?65 hours for B (including A) may exceed that availability. Confirm real hours and revise estimates after the first pilot. Target platform setup and first gate review by Dec 8, A integration by Dec 16?19 if authorized and attainable, optional increments by Dec 21, then acceptance/evidence freeze by Dec 24. Protect Dec 25?26 for final review and release preparation and Dec 27 for internal submission. Official cutoff time/zone remains unknown under GOV-005.

Critical path is available Windows runtime and developer time ? Git/contract/workload identity ? matched Twin/invariant results ? Passport and fix replay ? reviewer acceptance, privacy checks and approved release. Model and MCP setup are separate P0 feasibility dependencies. Escalate now at the next review if hours are closer to 24?36 than the work estimate. Confirm actual hours, the model/license and client, the production architecture after experiments, any material scope changes, reviewer/date, and publication of any eventual release. The Git handoff authorization is for this documentation checkpoint.

Maintain all eight [lifecycle records](../../competition/EVIDENCE_INDEX.md). This checkpoint supplies planning, continuity and review evidence. It supplies no new product benchmark, independent review, working MCP, model results or versioned release evidence.

## 2026-12-05 Windows pilot update

The developer moved work to this Windows laptop. `git fetch --all --prune` and a fast-forward pull brought `docs/project-foundation` to `168645f`; local `master` and the working branch matched their remote refs, and the tree was clean before these experiments. There are **19 calendar days until the December 24 product target** and **22 until the December 27 internal submission deadline**, excluding today. The official cutoff time and zone remain `UNKNOWN`.

These are bounded research probes under the existing approval, not production architecture or P0 scope reduction. Run from the repository root:

```sh
python -B -m unittest discover -s experiments -p 'test_option_b_probe.py' -v
.venv/Scripts/python.exe -B -m experiments.option_b_mcp_smoke
python -B -m experiments.build_option_b_review
```

The MCP smoke command needs `mcp==2.3.0` in the ignored virtual environment. [PyPI](https://pypi.org/project/mcp/) reports Python 3.10+ and MIT for that release; the [official SDK client documentation](https://github.com/modelcontextprotocol/python-sdk/blob/main/docs/client/transports.md) describes local stdio. No SDK dependency has been added to the product or release archive.

| Gate | Observed result | Remaining limit |
| --- | --- | --- |
| 1. Requirement intelligence | See the measured model table below. Qwen3-4B produced 12 valid rows with 12 correct line references and 10/12 correct rule/ambiguity/conflict classifications. The two misses were vague clauses labeled as clear rules. Full raw output stays in ignored `.private/`; the [pilot script](../../experiments/option_b_model_pilot.py) and rubric are public. | Human draft comparison and contract-by-digest review, repeated latency, and a held-out corpus remain. No AI-drafted contract is approved; a model must not silently promote ambiguous text. |
| 2. Git scope | A temporary two-commit repository demonstrated commit IDs, a rename with reviewed source-path mapping, an unreviewed declaration, a heuristic suggestion without coverage credit, an unmapped path and a dirty working tree. | Reviewer verification is simulated in the fixture; no product read-only Git adapter or real repository mapping approval. |
| 3. Behavioral Twin | Five matched synthetic IDs classified as clean, persistent pre-existing violation, approved change, new regression and missing candidate observation. Input drift becomes unknown. Repeated reports match. | Recorded scalar observations only; no live workload, response projection or baseline trust claim. |
| 4. Adversarial invariant | A sequential two-attempt refund trace has zero clean findings; the seeded second approval takes a 10,000-cent limit to 12,000 and yields one reproducible finding at attempt 2. Duplicate attempt IDs are rejected. | One synthetic order, no concurrency, atomicity, side-effect, retry-system or production policy claim. |
| 5. MCP | Official Python SDK 2.3.0 client connected to a local stdio server with four bounded tools: contract validation, scenario summary, evidence identity and recorded verification. The known leave discrepancy was returned. A path attempt, malformed arguments and execution-tool selection were rejected. | Allow-listed synthetic files only; no external client interoperability or production security review. The server has no trusted-runner tool. |
| 6. Evidence and fix | The pilot pins canonical contract/workload digests, keeps original and fixed paired results, rejects a tampered contract identity and wrong fixed workload identity, and confirms the new regression clears while the pre-existing violation remains. | Canonical JSON digests are experimental and do not attest raw file bytes, signing or fresh-checkout identity. No product Passport yet. |
| 7. Reviewer | A local escaped HTML fixture presents source, five case statuses, missing coverage, fix check and Passport preview. The developer reported finding the approved rule change, new regression, missing observation and remaining violation without confusion. | One reviewer and one synthetic fixture; no measured task time, accessibility audit or independent stakeholder acceptance. |

All three models ran locally through llama.cpp b13004 on this 16 GB Windows laptop with Q4_K_M quantization, the same 12 synthetic clauses, temperature 0 and a JSON-schema constrained response. The 4B run set `enable_thinking=false`. These are single runs, not p50/p95 measurements. The model publisher pages list Apache 2.0 for [Qwen2.5 0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF), [Qwen2.5 1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF), and [Qwen3 4B](https://huggingface.co/Qwen/Qwen3-4B-GGUF); model bytes and output were kept out of the public repository.

| Model | Valid rows / 12 | Correct line references / 12 | Correct classifications / 12 | Seconds | Peak working set |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5 0.5B | 11 | 11 | 2 | 26.585 | 1,197,797,376 bytes |
| Qwen2.5 1.5B | 12 | 12 | 3 | 55.987 | 2,400,489,472 bytes |
| Qwen3 4B | 12 | 12 | 10 | 120.742 | 7,274,598,400 bytes |

The downloaded model file SHA-256 digests were `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db` (0.5B), `6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e` (1.5B), and `7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5` (4B). The respective publisher snapshots were `9217f5db79a29953eb74d5343926648285ec7e67`, `91cad51170dc346986eccefdc2dd33a9da36ead9`, and `bc640142c66e1fdd12af0bd68f40445458f3869b`.

The two smaller models marked every clause as a conflict, so they are unsuitable for this drafting task. The 4B candidate is more useful, but missed two ambiguous phrases ("promptly" and "large requests"). All 12 line references were correct; exact character-span accuracy was not measured, so the original 80% source-span criterion is still open. No time saving over manual drafting has been demonstrated. The model gate remains **partial** until a reviewer assesses each proposal and approves an executable contract by digest. The deterministic product works with no model.

The deterministic tests passed (four new probe tests; seven product and five earlier research tests passed after the pull). With the developer's stated **8–12 focused hours per week**, approximately 22–33 focused hours remain from December 5 through the December 24 target at that pace. The original 38–65-hour Option B implementation estimate exceeds this budget before final hardening. Preserve Option A as the release floor and seek explicit approval for a sequenced, evidence-backed architecture and any P0 trade-off. The December 8 first-review target needs a prompt architecture review.
