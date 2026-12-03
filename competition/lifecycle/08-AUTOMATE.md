# 08 — Automate

Stage status: `IN_PROGRESS`. The standard-library [build script](../../scripts/build_release.py) automates packaging. Product CLI integration tests automate clean and faulty controls, trust and approval checks, and replay. The build and tests ran locally on Windows.

Organizer mapping: `CMP-010` requires actual Automate-stage evidence. `CMP-020`–`CMP-022` are encouraged examples, not mandatory individual features. Choose useful automation that supports product tests or release evidence.

Future entry template: task ID; objective; Codex capabilities actually used; input artifacts; workflow definition and output artifacts; actual run IDs and validation results; failures and limitations; associated Git commit; PR reference; evidence links; human approval status. Automate only when it reduces recurring work and does not leak secrets or private evidence.
