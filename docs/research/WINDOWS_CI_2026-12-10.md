# Windows CI follow-up — 2026-12-10

## Failure and root cause

GitHub Actions run [48599398074](https://github.com/voonnagowriganesh/veridicta/actions/runs/48599398074) failed in the product test step on commit `e8d99c581e343aa7d6608bc5395b767b4fcf6b36`. The run log showed two errors in `tests/test_workflow.py`: both fixtures passed `ROOT / "dist"` as the parent directory for `tempfile.TemporaryDirectory`. The repository ignores `dist/`, so a fresh checkout does not contain that directory. The tests therefore depended on generated local state and failed with `FileNotFoundError` on Windows. The product implementation itself was not implicated by these errors.

## Correction

Both affected tests now use `tempfile.TemporaryDirectory()` with the operating system's temporary directory. This removes the generated-output-directory assumption while preserving test cleanup and isolation. No product behavior or runtime trust boundary changed.

## Local verification

- Product suite: **67/67 passed** (`python -B -m unittest discover -s tests -v`).
- Research suite: **9/9 passed** (`python -B -m unittest discover -s experiments -p "test_*.py" -v`).
- Local Markdown links: **71 files checked, 0 missing targets** (`python -B scripts/check_local_links.py`, after adding this report and lifecycle record).
- `git diff --check`: passed; Git emitted only the expected LF-to-CRLF working-copy normalization warning for the edited test file.

## Publication and hosted result

The correction and public-safe evidence were committed as `f74e553cf81dae31c8e655f826ea73806b9e9119` (`fix: make workflow tests pass from clean checkout`) and pushed to `origin/docs/project-foundation`. The worktree is clean and `HEAD...origin/docs/project-foundation` is `0/0`.

Hosted run [48601017553](https://github.com/voonnagowriganesh/veridicta/actions/runs/48601017553) completed with conclusion `success` at 2026-12-10 17:15:36 UTC for the exact `f74e553` SHA. The Windows `test-and-build` job passed product tests, research tests, local documentation links, Windows review bundle build, and extracted standalone smoke. This closes the CI regression for that commit. The run does not validate a future commit or publish a new prerelease. Public `v0.1.0rc1` remains on older commit `f91702a0240c4414d5002bcb2e3391cdd5269f4d`; no new release or competition submission was performed.

## Reproduction

From a clean Windows checkout with Python 3.11:

```powershell
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s experiments -p "test_*.py" -v
python -B scripts/check_local_links.py
```

The specific workflow tests can also be run with:

```powershell
python -B -m unittest discover -s tests -p "test_workflow.py" -v
```

No external third-party implementation was executed for this CI correction. Model identifier and effective reasoning setting were not exposed (`UNKNOWN`).
