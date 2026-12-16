# Phase 2 independent reviewer packet — 2026-12-15

## Purpose

An independent product owner, business analyst, domain specialist, engineer, or QA reviewer should check whether the bounded Windows workflow is understandable and whether its evidence supports the stated conclusions. This packet is for feedback; it does not grant contract approval, authenticate a reviewer, or claim acceptance.

## Reproduce the synthetic workflow

From the repository root with Python 3.11 or newer, run:

```powershell
python -B -m examples.workflow_demo --output dist/phase2-review
```

Use a fresh output directory. Read `dist/phase2-review/repo/policy.md` (one source clause), `dist/phase2-review/repo/draft.json` (deterministic intake spans and ambiguity flags), `dist/phase2-review/repo/candidate-contract.json` (synthetic approved fixture), and `dist/phase2-review/repo/mappings.json` (one fixture mapping). Open `dist/phase2-review/workflow-passport.html`, with `workflow-passport.json` and `fix-check.json` beside it. The HTML links these artifacts and gives recorded replay and fix-check commands. The [walkthrough record](END_TO_END_WORKFLOW_DEMO_2026-12-10.md) describes expected classifications and limitations.

The policy, approval and reviewer names in this fixture are synthetic. The command compares recorded observations; it does not execute generated source or establish that a real stakeholder approved the contract. One clause is mapped and three remain unmapped. The separate [PROMO-002 reviewer report](../../competition/evidence-pack/real-world/promo002-review.html) uses a narrow developer-approved public rule and recorded upstream observations; it detects two scenarios caused by one seeded defect.

## Feedback requested

1. Reviewer role and whether they are independent of the implementation work. A name is optional; do not include private contact details in Git.
2. Could the reviewer find the source clause, contract approval/limits, new regression, pre-existing violation, approved change, missing observation, and unmapped clauses? List anything unclear or misleading.
3. Did the report distinguish recorded evidence from executed source and show a usable replay/fix explanation?
4. Does the workflow meet the reviewer's needs for this bounded scope? State accepted, accepted with corrections, or not accepted, with reasons and any blocking corrections.

Record the response verbatim only with the reviewer's permission. Summarize findings publicly without private identity data, then fix any blocking issue and rerun the relevant checks. This human review is a Phase 2 gate under [REQ-001–006](../requirements/MVP_SCOPE.md); passing product tests cannot substitute for it.
