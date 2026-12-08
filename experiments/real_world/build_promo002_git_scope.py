"""Create an isolated local Git history for already executed PROMO-002 source bytes."""

import hashlib
import json
import os
from pathlib import Path
import subprocess

from .run_promo002 import NEEDLE, PRISTINE, PRISTINE_SHA, REPLACEMENT, ROOT


UPSTREAM = ROOT / ".private/mypromotion-engine-core"
DESTINATION = ROOT / "dist/real-world/promo002-git-scope-v3"
PIN = "e7f3c077371a9b9ecea53ca171a607765b322215"
SOURCE = "promotion_engine/refund.py"


def git(*args, cwd=None, env=None):
    result = subprocess.run(["git", *map(str, args)], cwd=cwd, env=env,
                            capture_output=True, text=True, timeout=30)
    if result.returncode:
        raise RuntimeError(f"Git command failed: {args[0]}: {result.stderr.strip()}")
    return result.stdout.strip()


def main():
    if DESTINATION.exists():
        raise ValueError("isolated destination already exists; preserve the existing evidence")
    if git("rev-parse", "HEAD", cwd=UPSTREAM) != PIN or \
            git("status", "--porcelain", cwd=UPSTREAM):
        raise ValueError("upstream checkout is not the clean pinned revision")
    pristine = PRISTINE.read_bytes()
    if hashlib.sha256(pristine).hexdigest() != PRISTINE_SHA or pristine.count(NEEDLE) != 1:
        raise ValueError("pinned source identity or seed location changed")
    DESTINATION.mkdir(parents=True)
    git("init", "--quiet", DESTINATION, cwd=ROOT)
    target = DESTINATION / SOURCE
    target.parent.mkdir(parents=True)
    target.write_bytes(pristine)
    # This source-only history preserves exact executed checkout bytes. The
    # original upstream commit remains separately identified in run metadata.
    git("config", "core.autocrlf", "false", cwd=DESTINATION)
    env = {**os.environ, "GIT_AUTHOR_NAME": "Veridicta seeded validation",
           "GIT_AUTHOR_EMAIL": "seeded-validation@example.invalid",
           "GIT_COMMITTER_NAME": "Veridicta seeded validation",
           "GIT_COMMITTER_EMAIL": "seeded-validation@example.invalid",
           "GIT_AUTHOR_DATE": "2026-12-08T00:00:00+00:00",
           "GIT_COMMITTER_DATE": "2026-12-08T00:00:00+00:00"}
    target.write_bytes(pristine)
    git("add", "--", SOURCE, cwd=DESTINATION, env=env)
    git("commit", "--quiet", "-m", "Record exact Windows checkout source bytes", cwd=DESTINATION, env=env)
    baseline = git("rev-parse", "HEAD", cwd=DESTINATION)
    target.write_bytes(pristine.replace(NEEDLE, REPLACEMENT))
    git("add", "--", SOURCE, cwd=DESTINATION, env=env)
    git("commit", "--quiet", "-m", "Seeded remaining-balance cap bypass", cwd=DESTINATION, env=env)
    seeded = git("rev-parse", "HEAD", cwd=DESTINATION)
    target.write_bytes(pristine)
    git("add", "--", SOURCE, cwd=DESTINATION, env=env)
    git("commit", "--quiet", "-m", "Restore original upstream refund source", cwd=DESTINATION, env=env)
    fixed = git("rev-parse", "HEAD", cwd=DESTINATION)
    if git("status", "--porcelain", cwd=DESTINATION):
        raise ValueError("isolated source repository is dirty")
    result = {"repository": str(DESTINATION), "upstream_source_commit": PIN,
              "baseline": baseline, "candidate": seeded,
              "fixed": fixed, "source_path": SOURCE,
              "provenance_limit": "Git commits were made after Docker execution; source hashes bind bytes, not execution to a Git checkout."}
    (DESTINATION.parent / "promo002-git-scope-v3-refs.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
