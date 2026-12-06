# PROMO-002 reviewer approval and bounded corrections — 2026-12-06

Task `DEV-007` / `RES-004` / `TST-001` / `OPS-001`. The developer reviewed the controlled-execution HTML and approved its **current supported scope**, subject to seven minor corrections. This is approval of report clarity, not approval to publish a release, commit, push, extend the contract, or claim an upstream historical defect. The [approved v2 business contract](../../experiments/real_world/promotion_refund_sequence_contract_v2.json) remains unchanged.

## Corrected interpretation

- The [public-safe reviewer snapshot](../../competition/evidence-pack/real-world/promo002-review.html) verifies recorded observations. The ignored local `dist/real-world/promo002-reviewer-approved.html` additionally links raw outputs from actual restricted Docker runs after product-level hash and value mapping. Neither mode authenticates the producer or execution metadata. The product verifier consumes evidence; the separate reviewed runner launches Docker.
- `partial_then_cap` and `one_cent_cap` are **two scenario detections of one seeded source defect**: the local derivative bypasses the remaining-balance cap. Do not count them as two distinct bugs. This is not a historical upstream defect.
- Baseline and corrected runs execute the same upstream commit `e7f3c077371a9b9ecea53ca171a607765b322215` and identical `refund.py` SHA-256 `d561b2fa088b00cdce2ae78a4b1c55bb12a1f9c545655590b1e539c276a19b92`. “Corrected” means **restoration of the original upstream implementation**, not an independently engineered fix.
- For a failed sequence, `last_compliant_total_cents` identifies the last verified cumulative state and `expected_total_at_first_violation_cents` identifies the independently calculated value at the failing operation. `final_expected_total_cents` is `null` for a failed, unknown or unsupported sequence because subsequent state is not independently established. For `partial_then_cap`, these values are 14,000 and 18,000 cents; for `one_cent_cap`, 99 and 100 cents. Both failed cases have `final_expected_total_cents: null`.

## Actual re-execution

The reviewed source is the public Apache-2.0 project `https://github.com/faqtong39/mypromotion-engine-core` at the pinned commit above. Its `pyproject.toml` declares no runtime dependencies; the broader repository `requirements.txt` contains optional demo/test dependencies that were not installed for this experiment. The reviewed `refund.py` was mounted read-only into a pinned Python container. The restricted runner uses no network, read-only source/fixtures/root, nonroot UID, dropped capabilities, no-new-privileges, CPU/memory/PID limits and timeouts. Docker reduces risk but is not a proof of perfect isolation.

Fresh execution used the tag `reviewer-approved` from the repository root. All three full Docker runs exited 0: seven scenarios and ten upstream calls each. Their raw SHA-256 hashes were baseline `0d1c9843f8a3cd4f1b4c4f84b2e574e1b2dcde32f00e2017dac193f164a99cf5`, seeded derivative `6a356abf1331fe1c216571dfd4d0804795af989c46aa39aaeb7c9764dd63ca26`, and restored original `8c167f8189e3f51893cc96fd634d19d03e36faa02dc2505eae554fa5ebb8e411`. The normalizer reproduced the same observation hashes as the earlier full run. The product reported seven scenarios, four clean controls, two seeded regression scenarios, two corrected compliant observations, one invalid initial-state control, **162 clause evaluations and six violated clause evaluations** in the seeded candidate. These are clause checks, not 162 distinct requirements or six distinct defects.

The runner then re-executed each of the two failing scenarios against baseline, seed and restored source: six restricted Docker runs exited 0. The [replay checker](../../experiments/real_world/check_promo002_replays.py) compared decisions and returned state against the fresh full runs, excluding runtime timing: **6/6 matched**. The resulting local report is `dist/real-world/promo002-replay-check-reviewer-approved.json`. A Docker process exit 0 means execution completed; it does not mean the seeded candidate complied with the business contract.

From the repository root, with the pinned source at `.private/mypromotion-engine-core/promotion_engine/refund.py` and the reviewed image available in Docker, rerun with a **new unused tag** (the runner refuses to overwrite evidence):

```powershell
python -B experiments/real_world/run_promo002.py baseline --tag replay-next
python -B experiments/real_world/run_promo002.py seeded --tag replay-next
python -B experiments/real_world/run_promo002.py fixed --tag replay-next
python -B experiments/real_world/normalize_promo002.py baseline --tag replay-next
python -B experiments/real_world/normalize_promo002.py seeded --tag replay-next
python -B experiments/real_world/normalize_promo002.py fixed --tag replay-next
python -B experiments/real_world/run_promo002.py baseline partial_then_cap --tag replay-next
python -B experiments/real_world/run_promo002.py seeded partial_then_cap --tag replay-next
python -B experiments/real_world/run_promo002.py fixed partial_then_cap --tag replay-next
python -B experiments/real_world/run_promo002.py baseline one_cent_cap --tag replay-next
python -B experiments/real_world/run_promo002.py seeded one_cent_cap --tag replay-next
python -B experiments/real_world/run_promo002.py fixed one_cent_cap --tag replay-next
python -B experiments/real_world/check_promo002_replays.py replay-next
```

All runner and normalizer commands should exit 0; the checker should print `{"attempted": 6, "matched": 6}` and exit 0. These commands **re-execute the implementation**. The separately documented `verify-refund-sequence ... --case one_cent_cap` command only **rechecks recorded observations** and intentionally exits 1 for the seeded candidate. The HTML shows both types separately and gives their requirements.

## Release and security checks

- Full product suite: **47/47 passed** in 88.539 seconds. Research suite: **9/9 passed** in 1.701 seconds. These include malformed observations, invalid initial state, source/raw tampering, HTML escaping, trust gate and run-tag path-rejection checks.
- After the bounded requirement-intake increment, the current standalone `.pyz` SHA-256 is `4e573a5f9c1f552bc4544e0400a702ca5c29ebf666da91aeb172d94bce52d488`. Two independently built Windows ZIPs matched SHA-256 `30a54df939dfce9eb5ff379c59628dcb0b74187c5752b2a36ddbbccbde76463b`, 50,116 bytes. The ZIP has eight entries: Apache-2.0 `LICENSE`, quickstart, hashes, approved contract, three public-safe observation files and `.pyz`.
- A fresh ZIP extraction plus a no-pip Python 3.11 virtual environment ran `--version` (exit 0), the three-way review (exit 0) and one-cent recorded replay (expected exit 1). The virtual environment verifies dependency-light setup; it is **not** an execution sandbox.
- A scan of all ZIP entry bytes found no personal absolute filesystem prefix, AppData path, private-key marker or credential marker. The public HTML similarly contains no personal absolute path. Full local Docker commands do contain local source paths and remain in ignored `dist/real-world/`, outside the release ZIP. Static scans cannot prove absence of every secret; final public artifact review remains a release gate.
- Veridicta and the tested promotion core each declare Apache-2.0. The release ZIP includes Veridicta's license and **does not redistribute** upstream executable source or third-party packages. The recorded walkthrough uses only Python standard-library modules. Optional Docker validation requires separately reviewed public source and the pinned container image.

## Remaining boundary and next integration

The exact-cent contract covers distinct single-quantity sequential refunds only. It does not verify duplicate requests, repeated quantities, concurrency, persistence, broader promotions or authenticated execution. The [conditional Option B status review](OPTION_B_STATUS_2026-12-06.md) lists remaining product features and effort. The mandatory competition release gate still requires a publicly accessible runnable artifact and a fresh download/setup check after publication approval. No release, submission, commit or push is claimed here.
