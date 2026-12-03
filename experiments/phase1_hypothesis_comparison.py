"""Optional hands-on comparison with Hypothesis 6.170.27.

Runs only the trusted synthetic functions from the Phase 1 contract probe.
"""

from hypothesis import find, settings, strategies as st

from phase1_contract_probe import discount_correct, discount_seeded_defect


if __name__ == "__main__":
    counterexample = find(
        st.integers(min_value=0, max_value=20000),
        lambda cents: discount_correct(cents, False)
        != discount_seeded_defect(cents, False),
        settings=settings(max_examples=2000, derandomize=True, database=None),
    )
    print(f"minimal subtotal_cents: {counterexample}")
    print(f"expected: {discount_correct(counterexample, False)}")
    print(f"observed: {discount_seeded_defect(counterexample, False)}")
