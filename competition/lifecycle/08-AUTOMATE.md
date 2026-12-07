# 08 — Automate

Stage status: `IN_PROGRESS`. The standard-library [build script](../../scripts/build_release.py) automates packaging. Product CLI integration tests automate clean and faulty controls, trust and approval checks, and replay. The build and tests ran locally on Windows.

Organizer mapping: `CMP-010` requires actual Automate-stage evidence. `CMP-020`–`CMP-022` are encouraged examples, not mandatory individual features. Choose useful automation that supports product tests or release evidence.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; workflow definition and output artifacts; actual run IDs and validation results; failures and limitations; associated Git commit; PR reference; evidence links; human approval status. Automate only when it reduces recurring work and does not leak secrets or private evidence.

## RES-004 — repeatable local normalization and Passport checks

The [Beancount normalizer](../../experiments/real_world/normalize_beancount.py) and [Passport builder](../../experiments/real_world/summarize_beancount.py) checked case identity, independent sums, hashes, upstream/Veridicta agreement, replay and fix results; the [promotion normalizer](../../experiments/real_world/normalize_promotion_refund.py) and [builder](../../experiments/real_world/summarize_promotion.py) checked six approved cases. Both builders ran locally and emitted [two Passports](../evidence-pack/real-world/). This is repeatable local automation, not scheduled execution or CI. Commit/PR: none; no publication approval.

## DEV-007 repeatable local sequence workflow

The [restricted runner](../../experiments/real_world/run_promo002.py), [normalizer](../../experiments/real_world/normalize_promo002.py), [public-safe evidence builder](../../experiments/real_world/build_promo002_evidence.py) and [replay checker](../../experiments/real_world/check_promo002_replays.py) ran locally. They pin source/fixture hashes and preserve raw runs; six targeted replays matched. This is local automation, not GitHub Actions or scheduled unattended execution. Commit/PR: none.

Reviewer-response automation added bounded unique run tags to the restricted runner, normalizer and replay checker, preserving prior evidence while allowing clean repeat runs. The `reviewer-approved` run tag produced three full Docker executions and six targeted re-executions; the checker returned `{"attempted": 6, "matched": 6}`. The [reproducible commands](../../docs/research/PROMO002_REVIEWER_APPROVAL_2026-12-06.md) and [bundle builder](../../scripts/build_release_bundle.py) were exercised locally. No hosted GitHub Actions or scheduled task exists, so no remote automation claim is made.

The deterministic `intake-requirements` CLI now automates bounded source-span capture without a model. It ran on the pinned public promotion README and in a clean standalone `.pyz`; [three tests](../../tests/test_intake.py) cover hashes, line ranges, heuristic flags and rejection cases. This is local automation only. GitHub Actions remains unimplemented and no hosted run is claimed.

The 2026-12-07 `link-requirements` command adds repeatable exact-source and clause-ID checks to the manual handoff. Four local tests passed as part of a 54-test product suite. This does not automate semantic approval or authenticate reviewer identity. See the [run record](../../docs/research/SOURCE_LINK_INTEGRATION_2026-12-07.md); no hosted GitHub Actions run exists.

A narrow [Windows GitHub Actions workflow](../../.github/workflows/windows-checks.yml) was prepared for test, link check, deterministic bundle build and standalone smoke. Actions are pinned to full release commits, permissions are read-only, and checkout does not retain credentials. [Local equivalents passed](../../docs/research/WINDOWS_CI_2026-12-07.md) before the hosted run recorded below.

After the developer-approved push of `fff7b13`, [hosted run 47747429146](https://github.com/voonnagowriganesh/veridicta/actions/runs/47747429146) completed successfully. GitHub reported each intended test, link, build and extracted smoke step successful. See the [API observation and timestamps](../../docs/research/WINDOWS_CI_2026-12-07.md). This completes the bounded `AUT-001` workflow check; release publication remains separate.
