# 08 — Automate

2026-12-25 `OPS-002`: The deterministic [MCP bundle builder](../../scripts/build_mcp_bundle.py) and [integrity test](../../tests/test_mcp_bundle.py) passed with two byte-identical builds and per-member SHA-256 verification. [Public release and external client result](../../docs/research/MCP_RELEASE_2026-12-25.md). The optional SDK is installed separately; the existing Windows CI does not install it or run Inspector.

2026-12-10 hosted CI follow-up: run [48599398074](https://github.com/voonnagowriganesh/veridicta/actions/runs/48599398074) failed because two tests required ignored `dist/`. The fixtures now use OS temporary directories. Commit `f74e553` was pushed; hosted run [48601017553](https://github.com/voonnagowriganesh/veridicta/actions/runs/48601017553) passed all workflow steps, including product/research tests, link check, bundle build and extracted standalone smoke. Details: [CI follow-up](../../docs/research/WINDOWS_CI_2026-12-10.md).

The December 10 local 67/9 suites and two reproducible Windows bundle builds passed after workflow edits. The successful hosted run closes automation validation for commit `f74e553`; future commits still require their own observed workflow result.

Stage status: `IN_PROGRESS`. The standard-library [build script](../../scripts/build_release.py) automates packaging. Product CLI integration tests automate clean and faulty controls, trust and approval checks, and replay. The build and tests ran locally on Windows.

The 2026-12-08 [wire smoke](../../experiments/product_mcp_wire_smoke.py) automates a separate-process stdio handshake, tool inventory, recorded verification and denied traversal/execution-tool checks without using an MCP client SDK. It ran locally with exit 0; this optional experiment is not yet in hosted CI. [Result](../../docs/research/MCP_WIRE_CLIENT_2026-12-08.md).

The local [Playwright Edge smoke](../../experiments/dashboard_browser_smoke.py) now automates case-level dashboard behavior, responsive layout, malformed-input rejection and browser HTML-escaping checks. It ran with pinned optional test dependencies outside the product package and exited 0. [Measured result](../../docs/research/DASHBOARD_CASE_REVIEW_2026-12-08.md). It is not in the published Windows CI workflow yet.

2026-12-08 `DEV-010`: The [source-only history builder](../../experiments/real_world/build_promo002_git_scope.py) and [public-safe summary exporter](../../experiments/real_world/publish_promo002_source_scope.py) reproduce local byte binding and bounded evidence publication without code execution. Product tests cover exact blob match, altered candidate hash, path traversal and dirty Git rejection; 59/59 product and 9/9 research tests passed. The prior hosted Windows CI applies to the published commit, not this uncommitted increment. [Evidence](../../docs/research/PROMO002_SOURCE_GIT_BINDING_2026-12-08.md).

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
