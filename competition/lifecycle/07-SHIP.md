# 07 — Ship

Stage status: `IN_PROGRESS`. No product release, deployment, or submission exists.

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
