# Veridicta 0.1.0rc1 — Windows quickstart

This local release candidate runs on Windows with Python 3.11 or newer. The bundle contains a standalone `.pyz`, the Apache-2.0 license and a public-safe approved PROMO-002 example. It needs no `pip` install, Docker, model or network connection for this recorded-observation walkthrough.

1. Extract the ZIP into a new directory. In PowerShell:

   ```powershell
   Expand-Archive .\veridicta-0.1.0rc1-windows.zip .\veridicta-0.1.0rc1
   Set-Location .\veridicta-0.1.0rc1
   python .\veridicta-0.1.0rc1.pyz --version
   ```

2. Produce the reviewer report and full JSON Passport:

   ```powershell
   python .\veridicta-0.1.0rc1.pyz assess-refund-sequence-fix .\examples\promo002-contract.json .\examples\promo002-baseline.json .\examples\promo002-candidate.json .\examples\promo002-fixed.json --html .\review.html --json .\passport.json
   ```

   The command exits 0 when the recorded controls and fix check pass. Open `review.html` locally to inspect two scenarios affected by one seeded cap-bypass edit, the invalid initial-state case, clause checks, approval and replay instructions. The corrected observations come from restoration of the original upstream implementation. JSON stdout also contains the full report.

3. Replay one seeded violation:

   ```powershell
   python .\veridicta-0.1.0rc1.pyz verify-refund-sequence .\examples\promo002-contract.json .\examples\promo002-candidate.json --case one_cent_cap --html .\one-cent-review.html
   ```

   Exit code 1 is expected because that recorded candidate violates the approved contract. Exit code 2 means invalid input or a command error.

`SHA256SUMS.txt` lists the expected hash of each bundled file. The example observations came from controlled local runs of pinned public upstream refund code and a clearly labeled local seeded defect. This walkthrough verifies recorded evidence; it does not execute upstream code or authenticate the producer. `--trust-local-code` is a separate explicit execution mode with current-user permissions, not a sandbox. See the repository [execution record](https://github.com/voonnagowriganesh/veridicta/blob/db5341e931e58027d285a3ecb7f2d983c27a8510/docs/research/PROMO002_PRODUCT_VALIDATION_2026-12-06.md) for original Docker commands, source identity and limitations.

For a local searchable index of the generated Passport, run `python .\veridicta-0.1.0rc1.pyz dashboard .\passport.json --html .\dashboard.html`. Open `dashboard.html` locally. This view displays the Passport's recorded classifications; it does not rerun the implementation or verify business rules again.
