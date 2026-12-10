# End-to-end source-to-Passport demonstration — 2026-12-10

## Purpose and status

Added `examples.workflow_demo` as a single-command walkthrough of the generalized product workflow. It composes the existing synthetic leave-change fixture with deterministic requirement intake, an existing approved synthetic contract, a local fixture mapping, Git-scoped paired recorded assessment, a JSON Software Change Passport, and offline HTML. It creates only a fresh directory under `dist/` and refuses to overwrite an existing destination.

This is a **synthetic recorded-observation demonstration**. The fixture's contract approval/reviewer and source mapping are fabricated test data, not human business approval or public-policy authority. The script creates synthetic Git revisions and stored observations but does not execute generated target source. It does not establish authenticated provenance, broad language support, or concurrency safety. The source mapping covers one clause; three clauses remain unmapped and are shown in the report.

## Reproduction

From repository root with Python 3.11+:

```powershell
python -B -m examples.workflow_demo --output dist/workflow-demo
```

Open `dist/workflow-demo/workflow-passport.html`; inspect `workflow-passport.json` beside it. The directory must not already exist. The command prints a portable JSON summary without embedding the machine-specific output path.

## Actual result

The run on Windows/Python 3.11 completed successfully and reported:

- Mode: `paired_git_recorded` / `paired_recorded_observations`.
- One clean case.
- One pre-existing violation.
- One approved change.
- One new regression.
- One unknown/missing observation.
- One locally attested source link; three contract clauses unmapped.
- Passport JSON: 9,169 bytes; HTML: 7,028 bytes.
- Standard-library `HTMLParser` accepted the HTML without parse errors.
- The Passport JSON did not contain the task-specific absolute local workspace path marker.
- Focused workflow suite: **4/4 passed**, including output generation and classification checks.

Full current local product suite: **68/68 passed in 65.968 seconds**; research suite: **9/9 passed in 0.911 seconds**. The focused workflow module is **4/4**. The link checker reported 73 files with zero missing targets at the time of the demo test; after adding the readiness/evidence updates, the final check reported 74 Markdown files with zero missing targets. The demo-specific HTML parse passed. These working-tree changes do not have a hosted CI run yet.

## Competition use

This is a repeatable reviewer path for the implemented integration, not a replacement for the public-upstream Beancount/PROMO evidence or the older public Windows prerelease. It makes the product's central story inspectable quickly: contract-based expected behavior, baseline/candidate comparison, regression versus pre-existing issue classification, missing evidence visibility, and a portable Passport. The submitted narrative must call this demo synthetic and recorded-only. The public `v0.1.0rc1` archive does not include this new demonstration; current source is on `docs/project-foundation` at `f74e553`.

Model identifier and effective reasoning setting were not exposed (`UNKNOWN`).
