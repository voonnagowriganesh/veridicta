# Submission readiness — 2026-12-16

Status: `IN_PROGRESS`; the [public rc2 release and fresh download](PUBLIC_RELEASE_2026-12-16.md) have completed, but no competition form submission has occurred. The developer directs submission on **December 25, 2026**, using **23:00 Asia/Calcutta as the working cutoff**. The exact organizer cutoff time and zone remain unverified; this replaces the former December 27 internal plan. The separate [organizer matrix](../../competition/COMPLIANCE_MATRIX.md) still derives its 18 mandatory and four encouraged criteria from the developer-supplied form text.

## Verified current evidence

- Corrected public working-branch source: `66b4baeb8dce086294d02cdbd1a64a30bc6ebee9` on `docs/project-foundation`. [Hosted Windows run 49855862000](https://github.com/voonnagowriganesh/veridicta/actions/runs/49855862000) completed successfully; the public job API reports success for product tests, research tests, local documentation links, Windows bundle build and extracted standalone smoke.
- Local final checks after the [AI review corrections](PHASE2_AI_REVIEW_2026-12-16.md): 68/68 product tests, 9/9 research tests, 78 Markdown files with zero missing local targets, and seeded replay/fix exits 1/0. Two AI role reviews found and helped correct four issues. They do not substitute for independent human acceptance.
- Three local `0.1.0rc2` ZIP builds and a fresh unauthenticated public download matched SHA-256 `954a6454d0c3da3e3a1e9c66f18faaa9075eec53fcc0c3784315d88c49f4565b`. The focused release test checked bundled file hashes, clean extraction, version, recorded review and seeded discrepancy; a separate extracted smoke and hosted CI also checked the dashboard command. The published ZIP has a no-pip Python 3.11+ Windows quickstart and Apache-2.0 license. [Release and fresh-download record](PUBLIC_RELEASE_2026-12-16.md).
- The repository is publicly visible. Its default `master` and working `docs/project-foundation` branches both pointed to release commit `9fc7220` at the public check. The public `v0.1.0rc2` release targets that commit. The older `v0.1.0rc1` remains available as history.
- A bounded staged-diff scan before the corrected source commit found zero private-key headers, GitHub/OpenAI token patterns and local Windows user paths. This is a targeted check, not proof that every sensitive value is absent.

## Remaining gates before submitting

1. Record a real human review disposition or explicitly revise the internal Phase 2 acceptance gate. The developer said the earlier walkthrough looked okay, but did not establish an independent reviewer role or detailed criteria. AI feedback remains labeled as AI.
2. Complete final public source/evidence/privacy/license and form-field review. Enter personal/account information directly in the private form. Confirm cutoff details if the invite provides them, submit before the working cutoff, and record an actual receipt only after observing it.

The product target remains December 24, leaving December 25 for submission. The successful release does not imply independent human acceptance or competition submission.
