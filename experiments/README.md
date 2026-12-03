# Phase 1 synthetic contract probe (`POC-001`)

This is a bounded research experiment, not the Veridicta product or an approved stack. All rules, cases, and implementations are synthetic and trusted. The script uses only Python's standard library and never imports candidate modules, reads external code, starts a subprocess, or contacts a service.

Run from the repository root with Python 3.11 or later:

```sh
python -B experiments/phase1_contract_probe.py
python -B -m unittest discover -s experiments -p 'test_*.py' -v
```

The two contracts declare ordered rules for a discount and refund decision. The first matching rule provides the expected outcome and its ID. Cases exercise thresholds, priority, and invalid values. The trusted correct controls should produce no discrepancies; the trusted seeded defects should produce discrepancies containing a case ID, input, expected and observed values, and rule ID. Repeated runs should produce identical output. `None` outcomes and malformed field types are rejected.

The same evaluator is also exercised against a synthetic HR leave rule, and an optional Hypothesis comparison and microbenchmark are available:

```sh
python -B experiments/phase1_cross_domain_probe.py
python -B experiments/phase1_benchmark.py
```

`phase1_hypothesis_comparison.py` needs the optional `hypothesis==6.170.27` installed in an ignored local virtual environment. See the [feasibility record](../docs/research/PHASE1_FEASIBILITY.md) for commands and observed results.

These experiments do not generate cases in Veridicta, minimize failures, confirm a human contract, execute arbitrary implementations, establish a safe sandbox, or measure target hardware. See the [initial result and threat boundary](../docs/research/PHASE1_POC_RESULT.md) and [Phase 1 gate](../docs/research/PHASE1_GATE.md).
