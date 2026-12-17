# Veridicta 0.1.0rc2 Windows candidate

Status: [public Windows prerelease](https://github.com/voonnagowriganesh/veridicta/releases/tag/v0.1.0rc2), with [fresh-download validation](research/PUBLIC_RELEASE_2026-12-16.md). The candidate preparation notes below preserve the prepublication checks.

Corrected source commit `66b4baeb8dce086294d02cdbd1a64a30bc6ebee9` passed [hosted Windows run 49855862000](https://github.com/voonnagowriganesh/veridicta/actions/runs/49855862000): product and research tests, local links, bundle build and extracted smoke all succeeded. The later release commit `9fc7220` passed [run 49858401473](https://github.com/voonnagowriganesh/veridicta/actions/runs/49858401473), then received separate publication approval and fresh-download validation.

2026-12-16 recheck: 68/68 product tests, 9/9 research tests and 77 Markdown files with zero missing local targets passed on the working tree. The two retained candidate ZIPs still have the digest below. The developer reported reviewing the synthetic walkthrough and finding it okay; an independent reviewer disposition is not yet established.

After [AI reviewer corrections](research/PHASE2_AI_REVIEW_2026-12-16.md), a fresh full run passed 68/68 product and 9/9 research tests; 78 Markdown files had zero missing local links. A third ZIP build retained the same digest. Source-only synthetic demo corrections do not change the standalone bundle. Hosted CI for the final source is pending.

Local validation on 2026-12-15: two builds at `dist/rc2-a/` and `dist/rc2-b/` produced identical ZIP SHA-256 `954a6454d0c3da3e3a1e9c66f18faaa9075eec53fcc0c3784315d88c49f4565b`. The focused release test passed 2/2, including bundled per-file hashes, clean extraction, the generated replay launcher and a seeded violation. A separate extracted run reported `veridicta 0.1.0rc2`; recorded review, expected violation and dashboard exited 0/1/0. The full product suite passed 68/68 on the settled tree in 130.529 seconds, the research suite passed 9/9, and the Markdown link check found 75 files with zero missing local targets. An earlier full run overlapped version edits and failed two release assertions; the settled-tree rerun passed.

The current source adds the recorded source-to-contract workflow, the one-command synthetic judge walkthrough, and the case-level offline dashboard after the earlier `0.1.0rc1` release. The standalone ZIP includes the CLI, dashboard command and approved PROMO-002 recorded example; the synthetic `examples.workflow_demo` is run from a repository checkout and is not bundled. See the [quickstart](RELEASE_QUICKSTART.md) and [workflow evidence](research/PRODUCT_WORKFLOW_2026-12-10.md).

The workflow consumes previously recorded observations and reviewer-attested source mappings. It does not execute target code or authenticate the observation producer. The separate trusted-code mode runs with current-user permissions. `0.1.0rc1` remains the existing public release for older source.

Publication checks and fresh unauthenticated download results are in the [release record](research/PUBLIC_RELEASE_2026-12-16.md). Independent human acceptance and competition submission remain separate open gates.
