# Phase 1 contract probe result and execution boundary

Task: `POC-001`. Date: 2026-12-03 (Asia/Calcutta). Status: `COMPLETED` for the bounded trusted-code probe. This is a synthetic feasibility experiment, not a product test or claim of business correctness.

## Method and observed result

I used two small, explicitly ordered [contracts](../../experiments/README.md) and four trusted functions: a correct control and a seeded defect for each domain. The contract evaluator derives expected outcomes from the first matching rule, then emits a discrepancy with the rule ID and complete input when a function differs. The experiment uses the Python 3.11.8 standard library.

Commands from repository root:

```sh
python -B experiments/phase1_contract_probe.py
python -B -m unittest discover -s experiments -p 'test_*.py' -v
```

Observed on this Windows session: the discount contract had 5 cases and the refund contract had 6. Both correct controls had zero discrepancies. The discount seeded defect produced 2 discrepancies at exactly 10,000 cents; the refund seeded defect produced 1 discrepancy for a day-30 request without a receipt. The tests confirmed identical reports on repeated runs, replay of each failing input against the trusted function, and rejection of invalid case type, condition type, and unresolved outcome. Four unit tests passed. These counts are from a deliberately small synthetic corpus, not a detection-rate estimate.

The output proves that an approved rule ID can be carried to a reproducible discrepancy for these examples. It does not prove that a user can write the right contract, that the cases cover real defects, or that this is distinct enough from existing tools. The experiment currently enumerates cases by hand and does not minimize a failure beyond the given case.

## Threat boundary

The only executable functions are statically named in [the experiment](../../experiments/phase1_contract_probe.py). The JSON contracts contain data only; supported predicates are a fixed allowlist. There is no `eval`, dynamic import, subprocess, plugin loading, network call, or file path from a contract. A malformed contract can raise an exception and may consume resources if extremely large; this probe does not harden against hostile input. No untrusted implementation was run.

The prospective product's threat model is broader: candidate code may read local secrets, modify files, use the network, fork processes, or hang. A subprocess timeout alone does not isolate these effects. Docker's [security documentation](SOURCE_REGISTER.md) states that default container mounts and capabilities can provide incomplete isolation. The intended platform and trust level must be chosen before building a runner. A trusted-local-code-only release would need an explicit trust warning and should not claim safe adversarial execution.

## Open gates and next action

The developer supplied illustrative discount and refund rules, stakeholder roles, and a requirement to research a [domain-independent engine](DOMAIN_INDEPENDENT_ASSURANCE.md). This is research direction, not an approved business policy or adoption signal. Public WooCommerce [coupon rounding issue](SOURCE_REGISTER.md) and [coupon case issue](SOURCE_REGISTER.md) show that discount behavior can create real discrepancies; these do not validate the synthetic rules or a Veridicta product need. Next, review a proposed contract and its ambiguity list with a stakeholder, test case generation, compare the workflow hands-on with existing tools, and measure on target Apple Silicon. Execution isolation remains unresolved in this environment because the Docker daemon was unavailable. The live competition form also remained inaccessible through the web tool, so its cutoff and independent source check remain open.
