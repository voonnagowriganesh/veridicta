# Public Windows prerelease v0.1.0rc2 — 2026-12-16

Status: `PUBLISHED_AND_FRESH_DOWNLOAD_CHECKED` for the bounded Windows recorded-observation release. This is not a competition form submission or independent human acceptance.

The developer separately approved publication of `v0.1.0rc2` and fast-forwarding the default `master` branch. Both now target `9fc722055888b36494aba01b712b10c72d565ca2`; public API checks confirmed repository visibility `public`, default branch `master`, release `draft=false`, `prerelease=true`, and one ZIP asset. [Hosted Windows run 49858401473](https://github.com/voonnagowriganesh/veridicta/actions/runs/49858401473) succeeded for this exact commit with product tests, research tests, documentation links, bundle build and extracted smoke.

| Item | Observed value |
| --- | --- |
| Release | [v0.1.0rc2](https://github.com/voonnagowriganesh/veridicta/releases/tag/v0.1.0rc2) |
| Public Windows asset | [veridicta-0.1.0rc2-windows.zip](https://github.com/voonnagowriganesh/veridicta/releases/download/v0.1.0rc2/veridicta-0.1.0rc2-windows.zip) |
| Source commit / public `master` | `9fc722055888b36494aba01b712b10c72d565ca2` |
| ZIP size | 64,465 bytes |
| Local and fresh public download SHA-256 | `954a6454d0c3da3e3a1e9c66f18faaa9075eec53fcc0c3784315d88c49f4565b` |
| Archive | Eight members, seven per-file hashes, all matched in the local candidate |
| Fresh downloaded extraction | Version/review/expected seeded violation/dashboard exits `0/0/1/0`; `fix_check=passed_recorded_controls` |

The fresh ZIP was downloaded through the public GitHub release URL without an authorization header, then hashed and extracted into a new ignored local directory. The extracted `.pyz` reported `veridicta 0.1.0rc2`; the recorded PROMO-002 three-way review produced JSON and HTML, the one-cent seeded replay intentionally exited 1, and the dashboard produced HTML. The archive hash matched three local candidate builds. The release carries an Apache-2.0 license, quickstart, public-safe recorded example and standard-library standalone CLI. The source-only synthetic `examples.workflow_demo` is not inside the ZIP.

The first release-creation API attempt failed before creating a release because a PowerShell `Get-Content -Raw` string serialized with extra properties in JSON. A plain file-read string corrected the payload. A draft was then created, the asset uploaded with the reviewed name/size, and the release published. A public API query initially returned 404 during propagation; a later unauthenticated query confirmed the published tag and asset. The failed attempt did not leave a release. No token was printed or stored in tracked files.

**Limits:** This walkthrough verifies recorded observations and does not execute upstream code or authenticate their producer. The seeded defect is a local derivative, not a historical upstream bug. A third AI agent applied the human-review rubric and accepted the bounded synthetic workflow after running replay/fix checks; that is AI feedback, not an independent human review. The developer kept the independent human acceptance gate open. The organizer's exact submission cutoff time/zone remain unverified; the developer's working submission cutoff is December 25 at 23:00 Asia/Calcutta. No competition form was submitted.
