# PROMO-002 product validation — 2026-12-06

Tasks `RES-004`, `DEV-006`, `TST-001`, `OPS-001`. This record supersedes the exploratory PROMO-002 result in the [earlier sequence report](SEQUENTIAL_EXECUTION_2026-12-06.md), while preserving that draft and PROMO-001 evidence. On December 6, 18 calendar days remain after today to the December 24 product target and 21 to the December 27 internal deadline. The official organizer cutoff time and zone are `UNKNOWN`.

## Authority and approved contract

The developer conditionally approved the [original draft](../../experiments/real_world/promotion_refund_sequence_contract_proposal.json), then explicitly corrected valid-state, nonnegative, exact-cent, item-scope, zero-remaining and invariant semantics. The [approved executable v2 contract](../../experiments/real_world/promotion_refund_sequence_contract_v2.json) records this approval separately from the unchanged draft. Its SHA-256 is `a8ee67f7526d04681674e2c96cd298cd23d94ed38440a9d4df106cd405e14cdd`. The contract identifies four authority types: [public README](https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/README.en.md#L68-L77) for proportional refund context; [source docstrings](https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/promotion_engine/refund.py) for returned state fields; [upstream cap test](https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/tests/test_refund.py#L87-L107); and the developer's explicit interpretation for the exact formula and six invariants. The README alone does not document every sequential semantic.

The approved scope is one order, distinct SKU selections, single quantity, sequential calls, nonnegative valid initial state and integer exact-cent arithmetic. A prior total greater than paid or any negative initial state is `invalid_initial_state`. A missing observation is `unknown_result`; duplicate selection and other scope violations are `unsupported_scenario`. At zero remaining, expected refund is zero and cumulative amount stays unchanged. The categorical `capped` field is outside PROMO-002's required observation schema and remains not applicable when omitted.

## Actual upstream execution and product verification

The genuine [mypromotion-engine-core](https://github.com/faqtong39/mypromotion-engine-core) source is Apache-2.0, project version 0.1.0, untagged commit `e7f3c077371a9b9ecea53ca171a607765b322215`. Pristine `promotion_engine/refund.py` SHA-256 is `d561b2fa088b00cdce2ae78a4b1c55bb12a1f9c545655590b1e539c276a19b92`. The [reviewed adapter](../../experiments/real_world/promotion_refund_sequence.py) invoked its real `calculate_item_discounts` and `calculate_refund` functions and carried the returned total to the next call. The [runner](../../experiments/real_world/run_promo002.py) used pinned Python image `sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34` with no network, read-only mounts/filesystem, nonroot user, dropped capabilities, no-new-privileges, CPU/memory/PID limits and timeouts. Docker Desktop 29.0.1 executed locally on Windows. The Python environment is not the security boundary.

The [fixture](../../experiments/real_world/promotion_refund_sequence_cases_v2.json) contains seven sequences and ten calls: exact remaining, partial then capped, zero remaining, zero-value item, one-cent remaining, large amount, and invalid initial cumulative state. The [normalizer](../../experiments/real_world/normalize_promo002.py) checks execution/source/fixture hashes and maps upstream fields into the product schema. The independent expected oracle is the [product verifier](../../veridicta/refund_sequence.py), using fixture-specified selected-item net values and prior state; it never derives the expected result from upstream output. The [public Software Change Passport](../../competition/evidence-pack/real-world/promo002-change-passport.json) includes per-operation formula/invariant checks, baseline/candidate/fix classifications, local source/image/raw hashes and durations. Full host commands and raw outputs remain in ignored local `dist/real-world/` to avoid publishing personal absolute paths. Local metadata is an attestation, not authenticated provenance.

| Run | Cases | Valid operations checked | Compliant cases | Violating cases | Invalid initial state | Raw SHA-256 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Original upstream | 7 | 9 | 6 | 0 | 1 | `068f0aeab1d27534e21e4cb77ed532c46525b1860f6f310f2796341e7fd5ae49` |
| Seeded local derivative | 7 | 9 | 4 | 2 | 1 | `f73be474eb726e6711287b9b93dd613c7c53b5f458dd151929240341693eb39e` |
| Pristine correction control | 7 | 9 | 6 | 0 | 1 | `13cb3ba45b2c3ac289881317b80c3eae6a351eac9a0bf9a032d86ed1d51cae36` |

All three runs had zero container execution failures. Each of six contract clauses was evaluated nine times per run; baseline and corrected candidate passed all checks on valid cases. The seeded source SHA-256 is `06c05083a83f39eb3597094ff9944d300be10cc763dad09c4d93030d00539b6a`. The only seeded change replaces the remaining-balance cap condition with a total-paid comparison in an isolated derivative. It is **not an upstream historical defect**. The first failing operation in `partial_then_cap` is operation 2: expected refund 4,000 cents, observed 9,000, over by 5,000. `one_cent_cap` fails at operation 1: expected 1 cent, observed 100, over by 99. The [product three-way comparison](../../veridicta/refund_sequence.py) classified both as `seeded_regression_fixed`, four valid cases as `clean_control`, and the invalid initial case separately. It returned `passed_recorded_controls`, with the recorded-producer limitation visible.

The two discrepancy cases were each **re-executed in Docker** against original upstream, seeded derivative and pristine correction. The [replay check](../../competition/evidence-pack/real-world/promo002-replay-check.json) compared decisions and returned state with the original full runs, excluding timing: **6/6 matched**. There was no upstream violation. On these established controls only: false positives 0/6 valid baseline cases, seeded violations detected 2/2, missed seeded violations 0, seeded precision 2/2 and recall 2/2. These are small-corpus measurements, not market-wide performance. Historical upstream reproduction remains unavailable after a bounded search; [Beancount issue history](https://github.com/beancount/beancount/issues) was reviewed but no pinned affected/fixed pair was executed.

## Reproduction

```powershell
python -B experiments/real_world/run_promo002.py baseline
python -B experiments/real_world/run_promo002.py seeded
python -B experiments/real_world/run_promo002.py fixed
python -B experiments/real_world/normalize_promo002.py baseline
python -B experiments/real_world/normalize_promo002.py seeded
python -B experiments/real_world/normalize_promo002.py fixed
python -B -m veridicta assess-refund-sequence-fix experiments/real_world/promotion_refund_sequence_contract_v2.json dist/real-world/promo002-baseline-observations.json dist/real-world/promo002-seeded-observations.json dist/real-world/promo002-fixed-observations.json --baseline-run dist/real-world/promo002-baseline-run.json --candidate-run dist/real-world/promo002-seeded-run.json --fixed-run dist/real-world/promo002-fixed-run.json --json dist/real-world/promo002-fix-passport-provenance.json
python -B -m veridicta verify-refund-sequence experiments/real_world/promotion_refund_sequence_contract_v2.json dist/real-world/promo002-seeded-observations.json --case one_cent_cap
```

The runner and normalizer refuse to overwrite prior local run evidence. Reproduce from a fresh isolated `dist/real-world/` location or preserve and move previous ignored files first. The final single-case command intentionally exits 1. Restricted Docker execution is a separate action from product recorded verification; neither MCP nor AI drafting exposes this runner. `--trust-local-code` on the synthetic runner is explicit consent to current-user execution, not a sandbox.

## Option B implementation status and critical path

| Capability | Current evidence | Status |
| --- | --- | --- |
| Natural-language intake | Manual source text/locator in JSON contracts; no guided intake | PARTIAL |
| Local AI-assisted drafting | Qwen3 4B one-off pilot, 10/12 classifications; no product adapter | PILOT ONLY |
| Ambiguity detection | Pilot missed two vague clauses; unresolved list blocks contract verification | PARTIAL |
| Human approval | Version-matched local reviewer attestation; no signature or approval UI | PARTIAL |
| Git change analysis / business mapping | Changed paths, commits, reviewer-attested path mappings, unmapped risks | IMPLEMENTED, bounded |
| Behavioral Twin | Paired recorded and trusted synthetic comparisons against independent contracts | IMPLEMENTED, bounded |
| Sequential/adversarial verification | Synthetic trace and approved PROMO-002 product verifier; controlled seeded defect | IMPLEMENTED, bounded |
| Counterexample replay / fix verification | First failing prefix, case replay, synthetic and real-upstream seed/fix controls | IMPLEMENTED, bounded |
| Software Change Passport | JSON and escaped static HTML for change modes; PROMO-002 JSON Passport | PARTIAL UI |
| Local MCP server | Bounded stdio tools, no execution tool; official SDK smoke only | PARTIAL |
| Interactive dashboard | Static HTML reports; no interactive dashboard | NOT STARTED |
| Windows runnable release | Deterministic local `0.1.0rc1` zipapp candidate; unpublished | CANDIDATE |
| GitHub Actions | No workflow directory or remote CI run | NOT STARTED |

At 8–12 focused hours per week and 18 calendar days after today, roughly **21–31 developer hours** remain before the product target. This is an estimate, not measured capacity. Remaining **P0** work is a coherent source/approval → Git-scoped workload → deterministic verification → Passport/replay path, a Windows setup/release check, public safety review and competition pack verification (**approximately 16–24 hours**). Remaining **P1** work includes bounded model drafting with human review, external MCP client validation, dashboard usability and GitHub Actions (**approximately 16–28 additional hours**). The combined range exceeds available time; no P0 cut is assumed or approved. Critical path: freeze the approved contract workflow, complete the CLI/reviewer walkthrough and release artifact, then use remaining capacity for the highest-value Option B increment. Product target is December 24; December 25–26 are reserved for final review and December 27 for internal submission.

## Limits and next action

The exact-cent contract covers only the stated sequential scope. It does not verify duplicate requests, repeated quantities, concurrency, persistence or network services. The raw upstream output and adapter are preserved locally with hashes, but a hash alone does not prove an external producer's identity or that the adapter semantics are correct. The seeded defect demonstrates detection for two selected cases; it does not establish historical upstream defect detection or general recall. The next product action is a reviewer-facing end-to-end workflow and Windows release readiness, followed by bounded MCP/model/dashboard increments. At the time of validation, commit and push were withheld; see the publication addendum below.

Final local validation: **42/42 product tests in 82.072 seconds**, **9/9 research tests in 2.669 seconds**, **53 Markdown files with zero missing local links**. Two `0.1.0rc1` zipapp builds matched SHA-256 `55cdbf4cf81a287b5ff35c7be521302269404e283b87ded3363c1e4a8932f006`; the PROMO-002 three-way comparison exited 0 through that zipapp from a clean working directory. The artifact is local and unpublished.

Publication addendum: the developer later authorized a source/evidence push. Commit `69e1035` reached `origin/docs/project-foundation`; local HEAD and remote-tracking ref matched. The zipapp itself was not published as a runnable release.
