# PROMO-002 source review proposal — 2026-12-08

Status: **approved for limited context links** by the developer on 2026-12-08. This approval does not create a new rule or claim that the README independently states the PROMO-002 formula. The [executed handoff record](PROMO002_SOURCE_GIT_BINDING_2026-12-08.md) and [mapping data](../../experiments/real_world/promo002_readme_context_mappings.json) record the result.

The pinned public [README](https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/README.en.md) is Apache-2.0 and was locally extracted with SHA-256 `4181dcd8e47ee792fdddc2715811cab707c3510844c693c6f3910476c0ff9a46`. The [approved v2 contract](../../experiments/real_world/promotion_refund_sequence_contract_v2.json) already distinguishes public documentation, implementation docstring, upstream test and the developer's explicit interpretation. The deterministic intake draft is generated locally as `dist/real-world/promo002-readme-intake-draft.json` from the original ignored source checkout.

| Candidate span | README location | What it supports | What it does not establish |
| --- | --- | --- | --- |
| `span-70` | Lines 70–77, Refund-ready feature | Per-SKU discount allocation and named refund strategies are public product behavior. | Exact sequential remaining-balance formula, cumulative state update, cent arithmetic or all six contract invariants. |
| `span-141` | Line 141, original-order FAQ | Refund calculation reads the original per-SKU trace. | The exact cap and state behavior after multiple refund calls. |

The [upstream test](https://github.com/faqtong39/mypromotion-engine-core/blob/e7f3c077371a9b9ecea53ca171a607765b322215/tests/test_refund.py#L87-L107) supplements the cap case; the source docstring explains input/output state. The developer's December 6 approval supplies the normative PROMO-002 v2 semantics. The README spans should be linked only as **related public context**, with all six precise clauses marked as not independently established by the README. A genuine `link-requirements` report requires a named human reviewer and reason per pair. No reviewer identity is invented here.

The developer selected “Approve these limited context links” in the review request. The two spans were linked to `PROMO2-REFUND-FORMULA` as related context, preserving `developer_approved_interpretation` as its authority and leaving the other five clauses unmapped to this README.
