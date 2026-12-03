# Phase 1 feasibility and benchmark record

Tasks: `RES-001`, `POC-002`. Date: 2026-12-03 (Asia/Calcutta). All inputs and implementations are synthetic, trusted, and public safe. Results below are observations on this Windows session, not target Mac results or product benchmarks.

## Reproducible commands

From the repository root with Python 3.11.8:

```sh
python -B -m unittest discover -s experiments -p 'test_*.py' -v
python -B experiments/phase1_contract_probe.py
python -B experiments/phase1_cross_domain_probe.py
python -B experiments/phase1_benchmark.py
```

For the optional comparison, create an ignored `.venv`, install `hypothesis==6.170.27`, then run `.venv/Scripts/python -B experiments/phase1_hypothesis_comparison.py` on Windows (or `.venv/bin/python` on macOS). This optional package is not needed for the four commands above.

## Observations

| Check | Actual result | Limit |
| --- | --- | --- |
| Unittest | Five tests passed after adding the unrelated leave fixture | These tests cover the probes, not a product |
| Existing discount/refund probe | 11 hand-authored cases; zero discrepancies for correct controls; three for seeded defects | Fixtures do not implement the developer's later discount/refund integrity examples |
| Cross-domain reuse | Same evaluator ran a five-case synthetic HR leave rule without domain-specific evaluator changes; zero correct-control discrepancies and one seeded over-balance discrepancy | One unrelated fixture is weak evidence for broad portability |
| Hypothesis comparison | Found 10,000-cent discount threshold counterexample; expected 10, observed 0 | One simple property, no quality or speed ranking |
| Microbenchmark | Two local runs of 1,000 iterations and 22,000 case evaluations took 0.786 and 0.936 seconds; each counted 3,000 seeded discrepancies | Python `tracemalloc` peaks were 10,888 and 10,904 bytes for traced allocations only; not process RSS, Mac memory, or realistic workload |
| Runtime inventory | Python 3.11.8 and Node 24.12.0 were available; no product model required | Docker daemon was unavailable; no target Apple Silicon measurement |

## Second Windows checkout reproduction

Reran the documented suite from commit `febd95a` on Windows with Python 3.11.9 in `.venv`. The comparison used `hypothesis==6.170.27` with `sortedcontainers==2.4.0`. `pip check` reported no broken requirements.

- All five unit tests passed. Across 16 synthetic cases, the correct controls produced zero discrepancies and the seeded variants produced four.
- Hypothesis reproduced the 10,000-cent discount threshold counterexample, with expected output `10` and observed output `0`.
- The microbenchmark ran 22,000 case evaluations in 1.525 seconds and counted 3,000 seeded discrepancies. Peak traced Python allocations were 10,904 bytes.

This run verifies the research suite on the second Windows checkout. Product validation and the 16 GB Apple Silicon run remain Phase 2 release gates.

## Security and portability decision for research

The probes execute only statically named, trusted in-repository functions. JSON is read as data through a fixed predicate allowlist. They do not safely execute unknown code. Docker's [security documentation](SOURCE_REGISTER.md) warns that default mounts and capabilities may give incomplete isolation [S-009]. The proposed first release therefore limits execution to code the local user explicitly trusts. Unknown repositories, uploaded code, untrusted plug-ins, or remote jobs require an isolation design and platform checks before support. The target Mac check is a Phase 2 release gate, not a completed Phase 1 result. Python's macOS documentation [S-018] supports the portability hypothesis but does not validate this repository on that machine.

## Cost and schedule

Current research runtime requires Python's standard library. The optional Hypothesis comparison used an ignored local virtual environment and no paid service. No cloud inference, model weights, API keys, Docker image, or external dataset was required. Future development and release cost remain estimates until implementation. As of 2026-12-03, 22 calendar dates remain through the 2026-12-24 product target inclusive, then December 25–26 for final review and a 2026-12-27 hard internal submission date. The organizer cutoff time/zone remain `UNKNOWN`.
