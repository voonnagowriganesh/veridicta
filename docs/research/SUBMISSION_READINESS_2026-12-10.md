# Competition submission readiness — 2026-12-10

## Source and scope

The 22-row [compliance matrix](../../competition/COMPLIANCE_MATRIX.md) remains grounded in the form text supplied by the developer; the live form and any separate full rulebook have not been independently reviewed. The official [GeeksforGeeks Build with Codex page](https://www.geeksforgeeks.org/build-with-codex) confirms the invite-only live build/contest context and says invitees receive session dates and that submissions remain open for a short time afterward. It does not publish the exact cutoff for this workshop. `GOV-005` remains unresolved; the developer should check the private invite/starter-kit/submission email or ask the organizer.

The organizer's **estimated date** from the supplied form and developer-confirmed 2026-11-28 attendance is 2026-12-28; its exact cutoff time/zone remain `UNKNOWN`. The internal deadline is 2026-12-27 and product target 2026-12-24. The repository does not assume the unrelated July OpenAI Build Week rules apply.

## Current evidence counts

Status counts are computed from the 22 current matrix rows as present in the local working tree:

| Class | Completed | In progress | Not started | Deferred |
| --- | ---: | ---: | ---: | ---: |
| Mandatory (18) | 3 | 14 | 1 | 0 |
| Encouraged (4) | 1 | 0 | 0 | 3 |

The mandatory completions are `CMP-009` (tests, for pushed `f74e553`), `CMP-014` (an existing runnable public Windows prerelease), and `CMP-015` (setup instructions for that release). This does **not** mean the latest source is in the release: public `v0.1.0rc1` targets `f91702a`, while source/evidence base `f74e553` is newer. A current-source local Windows bundle was reproduced and smoke-tested, but its internal version label is still `0.1.0rc1` and it must not be uploaded under the existing tag.

`CMP-019`–`CMP-021` are encouraged items currently deferred. `CMP-022` (GitHub Actions) has a real hosted run. Matrix completion status is project evidence only; it is not organizer acceptance or proof that the form has been submitted.

## Current source and validation

- Public working branch `docs/project-foundation` is pushed through `f74e553`; hosted Windows run [48601017553](https://github.com/voonnagowriganesh/veridicta/actions/runs/48601017553) passed product tests, research tests, Markdown links, bundle build and extracted standalone smoke.
- Since that CI run, a one-command synthetic [`workflow_demo`](../../examples/workflow_demo.py), focused automated test and documentation updates were added locally. Local validation passed **68/68** product tests, **9/9** research tests, **74** Markdown files with **0** missing links, and static HTML parsing. These later changes are not yet on the remote or covered by hosted CI.
- The demo yields one clean case, one existing violation, one approved fixture change, one new regression, and one missing observation. It uses synthetic recorded inputs and a synthetic fixture approval/mapping; it does not execute source or establish stakeholder intent. See [reproduction and output](END_TO_END_WORKFLOW_DEMO_2026-12-10.md).
- The local package candidate hash is `26319d2c9c644b3ce89abaedcf1e401aaaa2c22cbbeb97bd42d8d3dfb11a575a`. Its build, clean extraction, CLI exits, internal hashes, license and bounded path/credential scan are in the [candidate record](WINDOWS_RELEASE_CANDIDATE_2026-12-10.md). No new release was published or freshly downloaded from GitHub.

## Remaining gates

1. Independently review the current local demo/code/docs diff and obtain a hosted run for its exact commit after publication is authorized.
2. Choose a new release version; update all versioned artifact names, quickstart, notes and workflow smoke commands; rebuild twice and validate that exact version. Do not reuse the existing `v0.1.0rc1` tag for newer source.
3. Complete final public source/dependency/license/privacy review and verify public branch/default-branch expectations and evidence-pack links. Existing bounded scans are not a complete DLP or transitive-license certification.
4. Ask the developer to check the private invite/submission instructions for the actual cutoff and enter private form fields directly in the form. Keep private identity fields out of Git.
5. Obtain explicit approval before creating/publishing a new release or submitting the competition form; record a receipt only after observing submission.

Estimated focused work to close the project/release critical path is **8–14 hours**, excluding organizer response time and human review delays. Further Option B improvements (AI holdouts/resource isolation, broader real-policy mapping, a third-party MCP client and a larger adversarial holdout suite) could add **10–18 hours** and should not displace release/submission gates. These are planning estimates, not measured durations. At 8–12 hours/week, approximately 16–24 focused hours remain to Dec 24 from Dec 10.

## Non-claims

No form submission, fresh public download of a new candidate, new release, authenticated reviewer identity, public-policy clause-to-code proof, historical upstream defect reproduction, concurrency validation, or hosted run for the new local demo increment is claimed. Model identifier and effective reasoning setting are `UNKNOWN`; no local drafting model was invoked for this audit.
