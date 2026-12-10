# Windows release candidate check — 2026-12-10

## Scope

This is a local packaging and clean-extraction check for source commit `f74e553cf81dae31c8e655f826ea73806b9e9119`. It does not create or publish a GitHub release. The bundle builder currently labels the app and ZIP `0.1.0rc1`; the already-public tag of that name points to older commit `f91702a0240c4414d5002bcb2e3391cdd5269f4d`. Do not upload this newer-source bundle under the existing public tag. A new version and separate release approval are required before publication.

## Deterministic builds

Two clean builds with `python -B scripts/build_release_bundle.py` produced identical 64,448-byte archives:

- `dist/submission-candidate-a/veridicta-0.1.0rc1-windows.zip`
- `dist/submission-candidate-b/veridicta-0.1.0rc1-windows.zip`
- SHA-256 for each: `26319d2c9c644b3ce89abaedcf1e401aaaa2c22cbbeb97bd42d8d3dfb11a575a`

Both paths are ignored local outputs. The archive contained eight expected files: license, quickstart, SHA-256 manifest, approved PROMO-002 contract, three observation sets, and standalone `.pyz`. All entries in the internal hash manifest matched their contents.

## Clean extraction and CLI results

Expanded the first ZIP into a fresh directory and ran with `python -I -B`, without package installation or network access:

| Command | Result |
| --- | --- |
| `veridicta-0.1.0rc1.pyz --version` | Exit 0; `veridicta 0.1.0rc1` |
| `veridicta-0.1.0rc1.pyz --help` | Exit 0; help lists intake, draft, workflow, link, verification, trusted execution, trace/refund and dashboard commands |
| `assess-refund-sequence-fix ... --html review.html --json passport.json` | Exit 0; recorded baseline/seeded/restored comparison generated |
| `verify-refund-sequence ... --case one_cent_cap --html counterexample.html` | Exit 1 as expected for the recorded seeded violation |
| `dashboard passport.json --html dashboard.html` | Exit 0; local HTML generated |

The generated `review.html`, `counterexample.html` and `dashboard.html` were present and nonempty. This package workflow verifies recorded observations; it does not execute upstream refund code, authenticate the producer, or provide a sandbox for explicitly trusted local code.

## Bounded public-artifact scan

All archive bytes were scanned for a task-specific absolute local profile path marker, common GitHub token patterns, AWS access-key pattern, private-key header and bearer-token pattern. No matches were found. This is a targeted scan, not proof that all confidential material is absent. License entry is Apache-2.0. No third-party dependency installation was needed.

## Reproduction

From repository root on Windows with Python 3.11+:

```powershell
python -B scripts/build_release_bundle.py dist/submission-candidate-a/veridicta-0.1.0rc1-windows.zip
python -B scripts/build_release_bundle.py dist/submission-candidate-b/veridicta-0.1.0rc1-windows.zip
```

Compare the printed SHA-256 values. Extract one output to a new directory, change to that directory, and run the CLI commands shown in [the Windows quickstart](../RELEASE_QUICKSTART.md). The CI workflow also rebuilt and smoke-tested the bundle on hosted Windows in [run 48601017553](https://github.com/voonnagowriganesh/veridicta/actions/runs/48601017553).

## Remaining release work

- Choose a new version because `0.1.0rc1` has already been published for older source.
- Update version references and release notes consistently; rebuild twice and validate the exact new artifact.
- Finish current source/privacy/license/dependency and public-link review.
- Get explicit approval before publishing a new tag/release.
- Download the published artifact independently and record fresh-download hash and smoke results.

Model identifier and effective reasoning setting were not exposed (`UNKNOWN`).
