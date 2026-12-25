# 07 — Ship

2026-12-25 `OPS-002` publication: [v0.1.0rc2-mcp1](https://github.com/voonnagowriganesh/veridicta/releases/tag/v0.1.0rc2-mcp1) was published from `ef3fc32` with one 60,802-byte ZIP. A fresh unauthenticated download matched the local SHA-256 and the extracted server passed an MCP Inspector recorded-verification call. [Evidence](../../docs/research/MCP_RELEASE_2026-12-25.md). Competition submission is separate and remains open.

2026-12-25 `OPS-002`: A reproducible optional MCP source ZIP has been built and checked from a fresh extraction using MCP Inspector CLI 2.5.0. Its public release is pending; the artifact and limits are in the [MCP record](../../docs/research/MCP_RELEASE_2026-12-25.md). The `v0.1.0rc2` Windows CLI release remains public. Competition form submission is still pending private fields and actual form access.

2026-12-16 public `OPS-001` result: After separate developer approval, default `master` and [v0.1.0rc2](https://github.com/voonnagowriganesh/veridicta/releases/tag/v0.1.0rc2) were published from `9fc7220`. An unauthenticated fresh ZIP download matched the reviewed SHA-256 and extracted version/review/expected discrepancy/dashboard exits were 0/0/1/0. [Release record](../../docs/research/PUBLIC_RELEASE_2026-12-16.md). This completes the current Windows release/fresh-download work, not the competition form submission or independent human review.

2026-12-16 deadline update: The developer directs December 25 submission by a 23:00 Asia/Calcutta working cutoff; the organizer's exact time/zone remain unverified. Corrected source `66b4bae` passed [hosted Windows run 49855862000](https://github.com/voonnagowriganesh/veridicta/actions/runs/49855862000). The [current readiness audit](../../docs/research/SUBMISSION_READINESS_2026-12-16.md) and [form draft](../SUBMISSION_DRAFT_2026-12-16.md) keep the public `rc1` and local `rc2` distinct. No new release or form submission has occurred.

2026-12-16 `OPS-001`: Source checkpoint `abcd58e` was pushed for hosted CI before AI reviewer corrections. After the corrections, a third local `0.1.0rc2` ZIP build matched the prior digest. The standalone ZIP contains the PROMO-002 recorded walkthrough; the synthetic `examples.workflow_demo` remains a repository-source walkthrough. Final exact-commit hosted CI, public `rc2` release, fresh unauthenticated download and competition submission remain open. [Candidate notes](../../docs/RELEASE_NOTES_0.1.0rc2.md).

2026-12-10 current-source package check: two 64,448-byte bundles matched SHA-256 `26319d2c9c644b3ce89abaedcf1e401aaaa2c22cbbeb97bd42d8d3dfb11a575a`; a clean isolated extraction passed version/help/review/expected seeded replay/dashboard with exits 0/0/0/1/0, member hashes matched, and bounded personal-path/credential patterns did not match. [Detailed record](../../docs/research/WINDOWS_RELEASE_CANDIDATE_2026-12-10.md). This is local only. It carries the old `0.1.0rc1` label but contains source newer than the existing tag `f91702a`; do not upload it under that tag. Choose a new version, finish review, and seek explicit publication approval. No release or submission occurred.

2026-12-15 `OPS-001`: A distinct local `0.1.0rc2` candidate is being prepared for the newer source. Its versioned code, bundle, quickstart, CI smoke commands, and generated replay launcher were aligned. The two-build/extracted bundle test passed locally. See [candidate notes](../../docs/RELEASE_NOTES_0.1.0rc2.md). Publication, fresh-download validation, and competition submission remain open and require separate observed evidence.

Stage status: `IN_PROGRESS`. A Windows prerelease exists; deployment and competition submission have not occurred.

The 2026-12-08 [submission draft](../SUBMISSION_DRAFT_2026-12-08.md) names the public repository/working branch, evidence pack and existing runnable Windows release. [Readiness audit](../../docs/research/SUBMISSION_READINESS_2026-12-08.md) confirmed two hosted CI successes and the preserved release hash; it did not submit the form or publish a new ZIP. The default-branch decision and private form fields remain for final human review.

2026-12-08: The source/Git binding increment is **local and uncommitted**. It does not alter the published `v0.1.0rc1` ZIP or the successful fresh-download result. A future updated release requires a separately reviewed build and developer publication approval. [Local validation](../../docs/research/PROMO002_SOURCE_GIT_BINDING_2026-12-08.md).

**2026-12-07 public prerelease:** After explicit developer approval, [v0.1.0rc1](https://github.com/voonnagowriganesh/veridicta/releases/tag/v0.1.0rc1) was published as a Windows prerelease. Its public ZIP digest matched the reviewed local build, and an unauthenticated fresh download passed clean no-pip version/review/expected violation/dashboard checks. [Exact release and reproduction evidence](../../docs/research/PUBLIC_RELEASE_2026-12-07.md). The stage remains in progress because competition submission and final review are still open.

On 2026-12-07, a fresh local Windows `0.1.0rc1` ZIP was built after the source-link increment. Its SHA-256 and clean no-pip recorded workflow result are in the [validation record](../../docs/research/SOURCE_LINK_INTEGRATION_2026-12-07.md). It is still an ignored local candidate; no versioned public release, fresh download or submission is claimed.

After the dashboard addition, two final local bundle builds matched SHA-256 `62208f73ebf5af84ead33baf4bd742f3f1e022737cb7f977f0f2116c3244dc12`. The clean extracted standalone ran the dashboard as well as the approved recorded walkthrough. [Local candidate record](../../docs/research/OFFLINE_DASHBOARD_2026-12-07.md). This remains a local candidate.

After the final generic source-link integration, the current local candidate is `dist/release-candidate/integrated-c-a/veridicta-0.1.0rc1-windows.zip`, SHA-256 `7357234466c282729720f118491e11371bdc5854a3a07aa752d680b76214c48b`; a second build matched. The archive and extracted HTML passed targeted integrity/privacy checks. Public publication and fresh-download testing are still pending approval.

Developer-approved commit `fff7b13` was pushed to `origin/docs/project-foundation`; the branch and remote-tracking ref matched afterward. A hosted Windows workflow passed. The ignored ZIP was not uploaded as a release asset and `CMP-014`/`CMP-015` remain open.

The Phase 0 governance commit `07b46d3` was pushed to a documentation branch. That publication does not satisfy the product Ship stage or `CMP-014`.

Organizer mapping: `CMP-004`, `CMP-005`, `CMP-010`, `CMP-014`, `CMP-015`. The form accepts a live URL **or** runnable release; prioritize a reproducible runnable release. The hard internal submission date is 2026-12-27; official cutoff time/zone remain unknown.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; output artifacts and version; release or deployment commands; actual validation and rollback check; findings and limitations; associated Git commit; PR reference; evidence links; human approval status. Verify official competition submission requirements before shipping.

## OPS-001 local release-candidate smoke test

Built a standalone Python zipapp and verified contract validation, a recorded discrepancy and replay, a successful trusted run, and rejection without trust. The checked-in [build instructions](../../README.md#build-and-check-a-release-candidate) reproduce the artifact. Windows is the first release target. The candidate passed the documented Windows checks; stakeholder review and versioned publication remain pending.

## RES-004 — external evidence is not a release

As of the December 5 execution, the [real-world Passports](../evidence-pack/real-world/) and [execution record](../../docs/research/REAL_WORLD_EXECUTION_2026-12-05.md) were local public-safe artifacts awaiting Git authorization. They did not satisfy the runnable-release requirement by themselves. Product zipapp publication and final stakeholder review remained open. Commit/PR for that execution: none; developer had explicitly withheld commit/push authorization until the later December 6 request.

## 2026-12-06 Windows candidate smoke

Rebuilt ignored `dist/veridicta.pyz` (24,708 bytes; SHA-256 `f445c56321d6be1ce99a1f7693a080d98a0db57392090735b31769a5377e5f86`). The zipapp's external Beancount pristine import exited 0; synthetic trace defect exited 1 with first failing prefix at position 3; clean trace exited 0. This is an unversioned local candidate, not a published release. The developer authorized Git publication of this checkpoint on December 6. Human review, versioning and final setup validation for the runnable release remain.

The source and evidence checkpoint was pushed as `1d01650` to `docs/project-foundation` after publication review. The ignored zipapp itself was not uploaded as a release artifact. `CMP-014` remains open until a versioned runnable release or live URL is available.

## 2026-12-06 PROMO-002 local release candidate

Two ignored `0.1.0rc1` zipapp builds matched SHA-256 `55cdbf4cf81a287b5ff35c7be521302269404e283b87ded3363c1e4a8932f006`; the approved PROMO-002 three-way comparison ran from a clean directory. This verifies a local candidate only. A versioned public release, final setup review and publication approval remain; no commit or push was made for this continuation.

The developer later authorized source/evidence publication. Commit `69e1035` was pushed to `origin/docs/project-foundation` and refs matched. The zipapp remains an ignored local candidate; a versioned public runnable release and fresh-download setup check are still open under `CMP-014–015`.

## Reviewer-response candidate, 2026-12-06

Two refreshed Windows ZIP builds were byte-identical (SHA-256 `ea7ec51d39a4e06728a9681fa982f56d41cbbf97c13f31c7b550a1c246639717`, 47,695 bytes). A fresh extraction ran the PROMO-002 three-way review with exit 0 and one-cent replay with expected exit 1. The [release readiness record](../../docs/research/RELEASE_READINESS_2026-12-06.md) gives commands and limits. This is a local candidate, not a published release or submission. Developer review of the revised HTML and publication approval remain pending.

After conditional reviewer approval, the current local ZIP was rebuilt twice with matching SHA-256 `a872f9bcacce7abb08b8c8bad132a647240c4b18fcbe135c1b69d2528d7da334` (48,758 bytes). A fresh extraction and no-pip Python environment ran its standalone `.pyz` and recorded three-way review (exit 0); the one-cent replay returned the expected exit 1. A byte scan of ZIP entries found no personal absolute filesystem prefix or private-key marker. The [release record](../../docs/research/RELEASE_READINESS_2026-12-06.md) and [security review](../../docs/research/PROMO002_REVIEWER_APPROVAL_2026-12-06.md) give limits. The artifact is still local; `CMP-014` and final fresh-download validation remain open. Commit/push/publication require separate approval.

The later bounded intake increment produced the current matching Windows ZIPs (SHA-256 `30a54df939dfce9eb5ff379c59628dcb0b74187c5752b2a36ddbbccbde76463b`, 50,116 bytes). A fresh no-pip extraction ran the three-way recorded review (exit 0), seeded replay (expected exit 1) and the unapproved requirement-intake draft command (exit 0). This supersedes the earlier local ZIP hash above. The developer authorized publishing source/evidence to the working Git branch; no public runnable release or submission is claimed.

The source/evidence checkpoint was then pushed as `a8cef7c` to `origin/docs/project-foundation`; local HEAD and remote-tracking ref matched with zero divergence and a clean worktree. The ZIP itself remains ignored local evidence, so `CMP-014` and fresh-download setup validation are still open. No release, deployment or form submission occurred.
