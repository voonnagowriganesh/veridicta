# Real-world execution evidence — 2026-12-05

Tasks `RES-004`, `DEV-005`, `TST-001`. On this Windows laptop, two actual public Python implementations were executed in restricted local Docker containers. Their outputs were normalized into recorded observations and passed to Veridicta `verify`. This is controlled validation evidence, not a claim of production adoption or an upstream defect. Product target: December 24, 19 calendar days after this run; hard internal submission: December 27, 22 days after this run. Organizer cutoff time and zone remain `UNKNOWN`.

## Approved contract identity and provenance

| Domain | Approved scope | Exact upstream identity | Evidence |
| --- | --- | --- | --- |
| Accounting `BC-001` | Developer conditionally approved the [single USD account, exact-cent balance assertion](../../experiments/real_world/beancount_balance_contract_proposal.json) on 2026-12-05 after the [conditions were resolved](REAL_WORLD_VALIDATION_2026-12-05.md#bc-001-conditional-approval-resolved-before-execution). Contract `bc-001-v1`, SHA-256 `190a561faaa35ccf8959cda0ab9e0bb7a7bf41030cc45c3251cc3f133f475aa4`. | [Beancount repository](https://github.com/beancount/beancount), release `3.2.3`, tag commit `eeda2aa2a3204ffb980dab11220b2abde5e80b38`, GPL-2.0-only. Linux wheel SHA-256 `94a7d1713191af4645c27431b190248cc6aa3bd7535926be479723e93604459e`; runtime metadata returned `3.2.3`. | [Public rule](https://beancount.github.io/docs/balance_assertions_in_beancount/), [implementation](https://github.com/beancount/beancount/blob/3.2.3/beancount/ops/balance.py), [upstream tests](https://github.com/beancount/beancount/blob/3.2.3/beancount/ops/balance_test.py), [Passport JSON](../../competition/evidence-pack/real-world/beancount-bc001-passport.json), [HTML](../../competition/evidence-pack/real-world/beancount-bc001-passport.html) |
| Commerce `PROMO-001` | Developer approved the [narrow cumulative refund cap](../../experiments/real_world/promotion_refund_cap_contract_proposal.json) on 2026-12-05. Contract `promo-001-v1`, SHA-256 `71abd511ef76c1d04e9c07fe560fa998b7d424b85c6692164b7a2f10c7eea74f`. Only nonnegative proportional cases and categorical cap behavior are approved. | [mypromotion-engine-core repository](https://github.com/faqtong39/mypromotion-engine-core), project version `0.1.0`, untagged commit `e7f3c077371a9b9ecea53ca171a607765b322215`, Apache-2.0. `promotion_engine/refund.py` SHA-256 `d561b2fa088b00cdce2ae78a4b1c55bb12a1f9c545655590b1e539c276a19b92`. | [README refund feature](https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/README.en.md), [source](https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/promotion_engine/refund.py), [cap test](https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/tests/test_refund.py), [Passport JSON](../../competition/evidence-pack/real-world/promotion-promo001-passport.json), [HTML](../../competition/evidence-pack/real-world/promotion-promo001-passport.html) |

The Beancount public balance page describes an older Beancount generation; the tagged source and tests were checked for the selected release. The promotion README describes refund allocation, while its exact cap is clearest in an upstream test. The developer separately approved that narrow rule; this approval does not extend to other promotions or refund semantics.

## Actual results

`BC-001`: Ten independently authored ledgers were executed on pristine upstream 3.2.3, a deliberately defective derivative image, and the pristine image again as a fix control. The expectation was calculated from the signed integer-cent postings and asserted amount, not from Beancount output. The upstream adapter called `beancount.loader.load_string`, recorded ledger SHA-256, actual errors and source line, and passed only the three-field observation to Veridicta. Pristine baseline: **10/10 matched**, zero discrepancies, CLI exit 0. Seeded candidate: **3/10 violated** the approved contract and Veridicta detected all three, CLI exit 1. Fixed pristine control: **10/10 matched**, CLI exit 0. Each of the three counterexamples was re-executed on both images; **3/3 reproduced** and **3/3 returned to the approved result**. The defect was a one-line comparator bypass in an isolated derived image, recorded by before/after source hashes. It is **artificially seeded**, never an upstream bug claim.

`PROMO-001`: Six synthetic orders, including two holdouts authored before the approved run, were executed against the pinned real refund module. Independent expectations use known order prices, allocated discounts and remaining paid amount; the upstream return value was not used to set them. All **6/6 actual refund amounts matched** and Veridicta's categorical cap verdicts matched **6/6**, CLI exit 0. This is a clean upstream baseline. No defect was introduced or detected for this domain, so detection precision/recall and discrepancy replay are unavailable here.

### Measured metrics

| Metric | Beancount | Promotion refunds |
| --- | ---: | ---: |
| Unique scenarios attempted | 23: 10 approved + 13 exploratory | 6 approved |
| Recorded case evaluations | 49 across baseline, seeded, fix, exploration and six individual replays; excludes an earlier four-case diagnostic run | 6 approved; an earlier four-case exploratory run is separate |
| Execution failures | 0 | 0 |
| Invalid-input scenarios | 2 exploratory, both produced upstream errors | 0 |
| Unsupported contract scenario | 1 intraday scenario, explicitly unapproved | 0 in approved corpus |
| Known-correct controls | 10 pristine BC-001 cases | 6 pristine PROMO-001 cases |
| Seeded violations detected / missed | 3 / 0 | No seeded target; unavailable |
| False positives on these controls | 0 | 0 |
| Detection precision / recall | 3/3 = 1.0 / 3/3 = 1.0 on this seeded corpus only | Unavailable |
| Counterexample replay / fix success | 3/3 / 3/3 | No discrepancy; unavailable |
| Approved contract clauses exercised | 2/2 | 2/2 |
| Historical upstream defects reproduced | 0 | 0 |
| Local container wall time | Baseline 1.131 s; seeded 2.188 s; fix 1.103 s; exploratory 1.433 s; six replay invocations 9.824 s total | Six-case approved run 1.960 s |

These are single local timing measurements including Docker startup. They do not estimate general throughput or real application latency. False-positive and recall figures are limited to the stated controls and seeded defect.

## Business rule coverage and classification

| Requested scenario | Executed evidence and classification | Contract treatment |
| --- | --- | --- |
| Exact and incorrect balances; one-cent difference | BC-001 pristine observations matched the independent sums; one-cent mismatch produced a `BalanceError`. | Approved Boolean verdict |
| Zero and negative balances | Empty and offsetting zero ledgers, and a negative balance, succeeded as expected. | Approved Boolean verdict |
| Multiple deposits/withdrawals and cumulative balance | Multiple signed postings, including a deliberate cumulative mismatch, behaved as expected. | Approved Boolean verdict |
| Large amount | `9,999,999,999.99` USD asserted after two postings succeeded. | Approved Boolean verdict |
| Same-day, future-dated and out-of-file-order entries | Exploratory actual runs confirmed beginning-of-day and date-sort behavior for these fixtures. | No BC-001 verdict; expanded date-order contract needs review |
| Multiple currencies and independent accounts | Exploratory actual runs confirmed a USD assertion did not implicitly check CAD or another account in these fixtures. | No BC-001 verdict; expanded contract needed |
| Historical transaction correction | An earlier dated negative correction changed the later balance as expected in one exploratory run. | No BC-001 verdict |
| Decimal precision and configurable tolerances | A three-decimal assertion succeeded; a one-cent difference passed under the default-style `0.5` multiplier, while a two-cent difference failed. | No BC-001 verdict; exact-cent contract sets multiplier `0` |
| Multiple assertions | Two assertions around a later posting succeeded in one exploratory run. | No BC-001 verdict |
| Invalid syntax and unbalanced transaction | Upstream produced `LexerError` and `ValidationError` respectively. | `invalid_input`, never forced to a Boolean policy result |
| Intraday assertion | A mid-day intent produced a beginning-of-day `BalanceError`. Official docs say intraday assertions are unsupported. | `unsupported_scenario`, not an upstream defect |

The [exploratory ledger and raw-error records](../../competition/evidence-pack/real-world/beancount-bc001-passport.json) include the exact generated input and per-case durations. BC-001 cannot represent dates, currencies, multiple accounts, tolerance, parse errors or multi-assertion outcomes in its present fields. No expanded rule has inherited approval.

## Historical defect investigation

Beancount [issue #48](https://github.com/beancount/beancount/issues/48) reports that enabling `account_rounding` could suppress balance-related errors. The tagged [CHANGES record](https://github.com/beancount/beancount/blob/3.2.3/CHANGES) says it was fixed on 2015-05-20. This is a **historical upstream report**, distinct from the seeded comparator bypass above. The issue provides a transaction example, but the affected and fixed executable commits/package versions were not pinned in this run. That old environment and a BC-001-compatible oracle would need additional work; therefore **historical reproduction and fix verification are NOT_RUN**, and historical detection metrics are unavailable. No current 3.2.3 upstream bug is claimed.

## Security, licensing and reproducibility

Both upstream repositories were statically inspected before execution. Beancount's binary wheel and dependency hashes, Dockerfile, base and derived image IDs, 3.2.3 runtime version, and source-change hashes are in the [offline plan](../../experiments/real_world/BEANCOUNT_OFFLINE_RUN_PLAN.md) and Passport. The promotion core declares zero dependencies in `pyproject.toml`; only its reviewed `refund.py` was mounted and loaded. The public source was not copied into the Veridicta product. Beancount remains GPL-2.0-only and the promotion engine Apache-2.0; redistribution or product integration requires separate license review.

Runtime containers had no network, read-only root and bind mounts, dropped capabilities, no privilege escalation, an unprivileged UID, a bounded tmpfs, 64 PID limit, 1 CPU, 256–512 MiB memory and a 30-second command timeout. Only public synthetic fixtures were mounted. These controls reduce exposure but are not a formal sandbox guarantee. No employer data, customer data, credentials, production systems or paid resources were used. Docker Desktop build installed wheels offline; the promotion core needed no install.

Reproduce BC-001 from the repository root after downloading and hashing the listed wheel inputs, building [Beancount.Dockerfile](../../experiments/real_world/Beancount.Dockerfile) with `docker build --network none`, and running the [adapter](../../experiments/real_world/beancount_adapter_proposal.py) with the [case JSON](../../experiments/real_world/beancount_cases_proposal.json) in the restricted container. Then run:

```powershell
python -B experiments/real_world/normalize_beancount.py experiments/real_world/beancount_cases_proposal.json dist/real-world/beancount-bc001-raw.json dist/real-world/beancount-bc001-observations.json
python -B -m veridicta verify experiments/real_world/beancount_balance_contract_proposal.json dist/real-world/beancount-bc001-observations.json
python -B experiments/real_world/summarize_beancount.py
```

Reproduce PROMO-001 with the [pinned source](https://github.com/faqtong39/mypromotion-engine-core/tree/e7f3c077371a9b9ecea53ca171a607765b322215), mount only `promotion_engine/` read-only in the same Python image, and run the [adapter](../../experiments/real_world/promotion_refund_explore.py) and [cases](../../experiments/real_world/promotion_refund_cases.json). Then run:

```powershell
python -B experiments/real_world/normalize_promotion_refund.py experiments/real_world/promotion_refund_cases.json experiments/real_world/promotion_refund_expectations.json dist/real-world/promotion-refund-approved-raw.json dist/real-world/promotion-refund-observations.json
python -B -m veridicta verify experiments/real_world/promotion_refund_cap_contract_proposal.json dist/real-world/promotion-refund-observations.json
python -B experiments/real_world/summarize_promotion.py
```

For exact Docker flags, image IDs, seeded diff and all per-case replay arguments, see the [run plan](../../experiments/real_world/BEANCOUNT_OFFLINE_RUN_PLAN.md) and both Passport JSON artifacts. Generated local `dist/real-world/` records remain ignored; the public-safe Passports preserve the case inputs, raw upstream outputs, normalized verdicts, hashes, limits and replay arguments.

## Recommended next work

1. The 2026-12-06 [product importer](../../veridicta/external.py) and [three product-generated Passports](../../competition/evidence-pack/real-world/external_bc001_baseline.html) now pin local contract, raw, normalized and adapter artifacts and render an escaped reviewer view. Upstream execution still occurs separately in Docker; producer provenance and adapter semantics require human review. The original combined Passports above remain experiment-generated evidence.
2. Obtain human approval for a separate date-order/tolerance/multi-currency contract before using exploratory cases as authoritative policy verdicts.
3. For historical-defect validation, pin a runnable affected/fixed Beancount pair and a separate contract. Do not convert the 2015 issue report into a measured detection result without reproducing it.
4. Evaluate Django Oscar's offer cap in isolated Linux only if the remaining time permits its database/Django setup; retain the two already executed domains as the current evidence baseline.
