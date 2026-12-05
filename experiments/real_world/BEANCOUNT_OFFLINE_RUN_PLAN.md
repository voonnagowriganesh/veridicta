# Beancount restricted offline run and replay

**Status:** Actual upstream BC-001, exploratory, seeded, fix and replay runs completed after developer authorization. See [actual metrics and limits](../../docs/research/REAL_WORLD_EXECUTION_2026-12-05.md), the [approved BC-001 contract](beancount_balance_contract_proposal.json), [cases](beancount_cases_proposal.json), and [adapter](beancount_adapter_proposal.py).

The laptop has Docker Desktop 29.0.1 running. `python:3.11-slim` was downloaded with digest `sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34`. Beancount `3.2.3` and dependency wheels were downloaded to ignored `.private/wheelhouse-beancount-3.2.3/` and installed offline with the tracked [Dockerfile](Beancount.Dockerfile). Build used `docker build --network none` and `pip --no-index --no-deps`; the local image is `veridicta-beancount-validator:3.2.3`, image ID `sha256:b21a4ba0af6fba384c1b5711b9f20aa522669bfb92faa98a9104e0f9a31a1383`, Linux `amd64`, configured user `65534:65534`. The pinned source checkout is in ignored `.private/beancount-3.2.3/` at `eeda2aa2a3204ffb980dab11220b2abde5e80b38`. The Docker image and wheels are inputs, not behavioral validation evidence.

| Wheel | SHA-256 |
| --- | --- |
| `beancount-3.2.3-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl` | `94a7d1713191af4645c27431b190248cc6aa3bd7535926be479723e93604459e` |
| `click-8.5.1-py3-none-any.whl` | `8bb5376d2006950386f8c6427613334a2acadc5f559cb80e638d00b4df957e37` |
| `python_dateutil-4.0.0-py3-none-any.whl` | `a5e246f79eb80475e691bf93862cead98decd8a498cf53ba0516fcdc0f50dc1c` |
| `regex-2026.12.2-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` | `4e6e0a5898286d9ce750413eb4122276515d1fc5a449d4e14a4125c63546f59a` |
| `tzdata-2026.6-py2.py3-none-any.whl` | `0a10eec6e13ef16b627fabed9a5f2ba61a62b1c67f327305f4e7e412a70b4aec` |

The adapter sets `tolerance_multiplier` to `0` in each synthetic ledger. Static inspection of the tagged source found that the default `0.5` multiplier would allow a one-cent difference in a two-decimal balance assertion, so exact equality requires this explicit option. The adapter accepts only a balance failure for the target account and assertion date, and records the generated ledger hash and upstream error metadata. The actual ten-case upstream run exercised clean and mismatching assertions; invalid and other out-of-scope cases were run separately through the exploratory adapter.

The actual runs used the image IDs below with `--network none`, `--read-only`, `--cap-drop ALL`, `--security-opt no-new-privileges`, `--pids-limit 64`, `--memory 512m`, `--cpus 1`, `--tmpfs /tmp:rw,nosuid,noexec,size=64m`, `--user 65534:65534`, and `timeout 30s`. Only this public fixture directory was mounted read-only. The wheelhouse was already installed in the image; no home directory, `.private` root, credentials or network were mounted. The adapter's `expected` field was ignored when collecting observed outputs.

```powershell
$fixtureRoot = (Resolve-Path experiments/real_world).Path
docker build --network none -t veridicta-beancount-validator:3.2.3 -f experiments/real_world/Beancount.Dockerfile .private/wheelhouse-beancount-3.2.3
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 64 --memory 512m --cpus 1 --tmpfs /tmp:rw,nosuid,noexec,size=64m --mount "type=bind,source=$fixtureRoot,target=/fixtures,readonly" --user 65534:65534 sha256:b21a4ba0af6fba384c1b5711b9f20aa522669bfb92faa98a9104e0f9a31a1383 timeout 30s python /fixtures/beancount_adapter_proposal.py /fixtures/beancount_cases_proposal.json
```

The deliberately defective derived image was built from the pristine image using [SeededBeancount.Dockerfile](SeededBeancount.Dockerfile) and [the one-line seed script](seed_beancount_balance.py). Its ID is `sha256:4518eaf62c70b77f7bbc25e2518f2860476f44f180cdc0cda4c822f01c4c31f2`. The upstream installed `balance.py` changed from SHA-256 `1f59427c8b6782f013a30b956bbdf322fff1448f2b4e2a0dfd6a0dea5c5d8206` to `e040a01a055c0d98bd03d3446b36a8923380ac4bb2c22c8443d6509dbc08cd4d`. This bypass is **seeded in an isolated derivative**, not historical upstream behavior. Repeat the `docker run` command with that image ID for the candidate. For an individual counterexample, append `one_cent_mismatch`, `duplicate_posting_mismatch` or `cumulative_mismatch` after the case JSON. Repeat against the pristine image to verify the fix control.

The [normalizer](normalize_beancount.py) checked case identity, upstream inputs and independent integer-cent sums before creating Veridicta observations. The [Passport builder](summarize_beancount.py) checked all three run identities, case-set and ledger hashes, each Veridicta result, and all six individual replay outputs. It wrote [public-safe JSON](../../competition/evidence-pack/real-world/beancount-bc001-passport.json) and [HTML](../../competition/evidence-pack/real-world/beancount-bc001-passport.html). A clean upstream baseline and an artificial defect do not establish a real current upstream bug.
