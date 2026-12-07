# Offline Passport dashboard increment — 2026-12-07

The new `dashboard` CLI takes 1–24 explicit local Passport JSON files (1 MB each at most) and writes a new self-contained HTML file. It supports the product's generic paired-change and approved refund-sequence change Passport schemas, displays their reported case classifications and risk flags, and offers local search plus All/Findings/Clean filters. It does not call a model, access a server, execute business implementations, recompute contract verdicts or authenticate declared provenance. Inputs are read through the strict JSON loader; content is HTML escaped. Unsupported schemas, malformed case rows, duplicate case IDs and output overwrite are rejected.

Local run against the public-safe PROMO-002 change Passport and an ignored synthetic leave-change Passport produced `dist/release-candidate/two-domain-dashboard.html`: **2 Passports, 12 cases and 6 finding/review cases** as classified by the input reports. The output is 3,330 bytes, has two Passport articles and three filters, and Python's standard `HTMLParser` parsed it without error. Three dashboard tests passed, including untrusted HTML content and malformed-input checks. The dashboard is a bounded index, not a visual proof that every requirement was covered. It does not replace the detailed PROMO-002 reviewer report or a human review.

After this increment, the complete Windows product suite passed **57/57 in 89.128 seconds** and the research suite passed **9/9 in 2.208 seconds**. Two post-dashboard bundle builds matched SHA-256 `62208f73ebf5af84ead33baf4bd742f3f1e022737cb7f977f0f2116c3244dc12`. An extracted bundle in a clean directory using a no-pip Python environment ran version/fix-check/seeded replay/dashboard with exit codes **0/0/1/0**. The dashboard indexed the generated seven-scenario Passport. ZIP scan found zero `C:\Users\`, `AppData` and `api_key=` byte markers across eight entries; this targeted scan is not a comprehensive privacy audit. Public release and fresh download remain open.

The later generic Git source-link integration raised the final product count to **58/58** (62.685 seconds); research remained **9/9** (1.348 seconds). Two latest bundles matched SHA-256 `7357234466c282729720f118491e11371bdc5854a3a07aa752d680b76214c48b`; clean extracted version/fix-check/seeded replay/dashboard exits were again 0/0/1/0. Eight bundled entry hashes matched `SHA256SUMS.txt`, both generated HTML files parsed, and the targeted personal-path/`AppData`/`api_key=` scan found zero byte matches. Earlier candidate hashes are historical.

Example from the repository root:

```powershell
python -B -m veridicta dashboard competition/evidence-pack/real-world/promo002-change-passport.json dist/validation-change-demo-20261205-b/data/passport.json --html dist/release-candidate/two-domain-dashboard.html
```

The second path in this example is an ignored local synthetic demo and is not available in a fresh clone. Generate a new synthetic paired Passport with `examples.change_assessment_demo` or supply another product Passport to reproduce a two-report view. The dashboard source was published in `fff7b13`; cross-report reviewer acceptance and a public runnable release remain open.
