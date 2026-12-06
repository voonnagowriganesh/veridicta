# 08 — Automate

Stage status: `IN_PROGRESS`. The standard-library [build script](../../scripts/build_release.py) automates packaging. Product CLI integration tests automate clean and faulty controls, trust and approval checks, and replay. The build and tests ran locally on Windows.

Organizer mapping: `CMP-010` requires actual Automate-stage evidence. `CMP-020`–`CMP-022` are encouraged examples, not mandatory individual features. Choose useful automation that supports product tests or release evidence.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; workflow definition and output artifacts; actual run IDs and validation results; failures and limitations; associated Git commit; PR reference; evidence links; human approval status. Automate only when it reduces recurring work and does not leak secrets or private evidence.

## RES-004 — repeatable local normalization and Passport checks

The [Beancount normalizer](../../experiments/real_world/normalize_beancount.py) and [Passport builder](../../experiments/real_world/summarize_beancount.py) checked case identity, independent sums, hashes, upstream/Veridicta agreement, replay and fix results; the [promotion normalizer](../../experiments/real_world/normalize_promotion_refund.py) and [builder](../../experiments/real_world/summarize_promotion.py) checked six approved cases. Both builders ran locally and emitted [two Passports](../evidence-pack/real-world/). This is repeatable local automation, not scheduled execution or CI. Commit/PR: none; no publication approval.

## DEV-007 repeatable local sequence workflow

The [restricted runner](../../experiments/real_world/run_promo002.py), [normalizer](../../experiments/real_world/normalize_promo002.py), [public-safe evidence builder](../../experiments/real_world/build_promo002_evidence.py) and [replay checker](../../experiments/real_world/check_promo002_replays.py) ran locally. They pin source/fixture hashes and preserve raw runs; six targeted replays matched. This is local automation, not GitHub Actions or scheduled unattended execution. Commit/PR: none.
