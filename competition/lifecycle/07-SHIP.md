# 07 — Ship

Stage status: `IN_PROGRESS`. No product release, deployment, or submission exists.

The Phase 0 governance commit `07b46d3` was pushed to a documentation branch. That publication does not satisfy the product Ship stage or `CMP-014`.

Organizer mapping: `CMP-004`, `CMP-005`, `CMP-010`, `CMP-014`, `CMP-015`. The form accepts a live URL **or** runnable release; prioritize a reproducible runnable release. The hard internal submission date is 2026-12-27; official cutoff time/zone remain unknown.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; output artifacts and version; release or deployment commands; actual validation and rollback check; findings and limitations; associated Git commit; PR reference; evidence links; human approval status. Verify official competition submission requirements before shipping.

## OPS-001 local release-candidate smoke test

Built a standalone Python zipapp and verified contract validation, a recorded discrepancy and replay, a successful trusted run, and rejection without trust. The checked-in [build instructions](../../README.md#build-and-check-a-release-candidate) reproduce the artifact. Windows is the first release target. The candidate passed the documented Windows checks; stakeholder review and versioned publication remain pending.
