# 07 — Ship

Stage status: `IN_PROGRESS`. No product release, deployment, or submission exists.

The Phase 0 governance commit `07b46d3` was pushed to a documentation branch. That publication does not satisfy the product Ship stage or `CMP-014`.

Organizer mapping: `CMP-004`, `CMP-005`, `CMP-010`, `CMP-014`, `CMP-015`. The form accepts a live URL **or** runnable release; prioritize a reproducible runnable release. The hard internal submission date is 2026-12-27; official cutoff time/zone remain unknown.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; output artifacts and version; release or deployment commands; actual validation and rollback check; findings and limitations; associated Git commit; PR reference; evidence links; human approval status. Verify official competition submission requirements before shipping.

## OPS-001 local release-candidate smoke test

Built a standalone Python zipapp and verified contract validation, a recorded discrepancy and replay, a successful trusted run, and rejection without trust. The checked-in [build instructions](../../README.md#build-and-check-a-release-candidate) reproduce the artifact. Windows is the first release target. The candidate passed the documented Windows checks; stakeholder review and versioned publication remain pending.

## RES-004 — external evidence is not a release

The [real-world Passports](../evidence-pack/real-world/) and [execution record](../../docs/research/REAL_WORLD_EXECUTION_2026-12-05.md) are local public-safe artifacts. They have not been committed, pushed, versioned or submitted. They do not satisfy the runnable-release requirement by themselves. Product zipapp publication and final stakeholder review remain open. Commit/PR: none; developer explicitly withheld commit/push authorization.

## 2026-12-06 Windows candidate smoke

Rebuilt ignored `dist/veridicta.pyz` (24,708 bytes; SHA-256 `f445c56321d6be1ce99a1f7693a080d98a0db57392090735b31769a5377e5f86`). The zipapp's external Beancount pristine import exited 0; synthetic trace defect exited 1 with first failing prefix at position 3; clean trace exited 0. This is an unversioned local candidate, not a published release. The developer authorized Git publication of this checkpoint on December 6. Human review, versioning and final setup validation for the runnable release remain.
