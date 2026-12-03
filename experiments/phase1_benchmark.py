"""Local-only microbenchmark for the trusted synthetic probe."""

import time
import tracemalloc

from phase1_contract_probe import IMPLEMENTATIONS, load_contract, run_probe


def main():
    contracts = {name: load_contract(name) for name in IMPLEMENTATIONS}
    iterations = 1000
    observed_failures = 0
    tracemalloc.start()
    started = time.perf_counter()
    for _ in range(iterations):
        for name, (correct, defect) in IMPLEMENTATIONS.items():
            observed_failures += len(run_probe(contracts[name], correct)["failures"])
            observed_failures += len(run_probe(contracts[name], defect)["failures"])
    elapsed = time.perf_counter() - started
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"iterations: {iterations}")
    print(f"case evaluations: {iterations * 2 * sum(len(c['cases']) for c in contracts.values())}")
    print(f"seeded discrepancies: {observed_failures}")
    print(f"elapsed seconds: {elapsed:.3f}")
    print(f"peak traced Python allocations bytes: {peak}")


if __name__ == "__main__":
    main()
