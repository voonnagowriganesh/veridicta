# Phase 1: domain-independent assurance research

Task: `RES-001`. Date: 2026-12-03 (Asia/Calcutta). This is an underlying Phase 1 research record; the [gate](PHASE1_GATE.md) has the final disposition. Inputs: the developer's public-safe illustrative discount and refund scenarios, the [initial discovery](PHASE1_DISCOVERY.md), [bounded probe](PHASE1_POC_RESULT.md), and sources S-001 through S-014 in the [register](SOURCE_REGISTER.md). These examples are research inputs, not approved business policies or final product requirements.

## Intended workflow and authority

| Step | Human authority and required record | Candidate automation to investigate |
| --- | --- | --- |
| 1. Capture intent | Product Owner or Business Analyst supplies a versioned rule and its business context; Finance or Domain Specialist reviews financial meaning | Split natural-language statements into candidate clauses with source spans |
| 2. Resolve ambiguity | Reviewer answers or explicitly leaves open questions; open questions cannot become expected outcomes | Detect missing units, boundaries, actor/operation identity, rounding, precedence, and conflicts |
| 3. Approve contract | Named authorized stakeholder approves a particular contract version and examples | Produce an executable candidate contract and readable comparison to source text; never self-approve |
| 4. Verify implementation | Engineer identifies trusted target and environment; QA checks scenarios and expected results | Derive boundary, state transition, retry, invalid-input, and concurrency scenarios where supported |
| 5. Review evidence and fix | QA and Engineering Lead inspect reproducible input/history, contract clause, expected/actual behavior, and any uncertainty | Re-run the same counterexample and compare the fix against the same approved contract version |

This workflow is a research hypothesis. The [nl2spec paper abstract](SOURCE_REGISTER.md) describes interactive natural-language formalization with a mapping back to source phrases [S-012], supporting investigation of a human-editable proposal. It does not establish that an LLM can reliably infer these business policies. Controlled-natural-language research also reports limited tool support and adoption evidence [S-013]. Manual contract authoring remains the deterministic fallback under study.

## Reusable verification concepts

The engine hypothesis is a small set of domain-independent concepts: typed inputs and units; rule priority; pure decisions; state variables and transition guards; invariants; operation and actor identity; scenario sequences; concurrent call/return histories; and evidence tied to an approved clause. E-commerce, inventory, multi-tenant SaaS, authentication, HR, scheduling, background jobs, subscriptions, API integrations, and AI-generated implementations could map to subsets of these concepts. That is a portability hypothesis, not a claim that all domains are supported or safe in one release.

| Example | Reusable concept | Candidate invariant or check | Present evidence |
| --- | --- | --- | --- |
| Discount eligibility | Typed money and thresholds | Eligible subtotal excludes tax and shipping; discount is bounded by the approved cap; at most one promotion; payable is nonnegative | The existing [probe](PHASE1_POC_RESULT.md) checks only integer thresholds and rule priority, not this full policy |
| Refund integrity | State, idempotency, authorization, concurrency | Cumulative successful refunds do not exceed amount paid; one operation ID has at most one financial effect; unauthorized requests cannot create a refund | No refund state machine or concurrent target has been tested |
| Other domains | Same concepts with domain-specific vocabulary | Example: inventory never negative after concurrent reservations; tenant A cannot affect tenant B | Hypotheses only; no examples run |

Stateful testing is already available in Hypothesis and fast-check [S-001, S-003]. Concurrent-history checking is already available in Porcupine, which compares histories against a sequential specification [S-014]. Veridicta's potential value therefore depends on the approval and traceability workflow, scenario selection, and usable evidence; these are still unvalidated. Do not claim generic testing, model-based testing, or linearizability checking as inventions.

## Ambiguities to flag before executable expectations

| Scenario phrase | Missing decision | Who should clarify | Safe current action |
| --- | --- | --- | --- |
| “Eligible subtotal” | Treatment of returns, item-level discounts, currencies, exchange rates, and order changes | Product Owner with Finance | Flag; do not invent the formula |
| “10% discount” and “maximum ₹1,000” | Rounding mode and stage, minor currency units, cap before or after rounding | Finance | Flag; use integers only in illustrative cases with explicit assumptions |
| “Only one promotional discount” | Whether promo replacement, coupons, loyalty credits, and automatic promotions count | Product Owner | Flag; no stacking expectation until defined |
| “Final payable amount” | Whether tax/shipping may make payable negative, and ordering of credits/refunds | Finance | Flag; bound check alone does not define calculation |
| “Amount actually paid” | Capture status, partial capture, chargebacks, prior refunds, fees and currency | Finance | Flag; do not infer ledger semantics |
| “Duplicate request” / “same operation” | Idempotency key scope and lifetime, retry after timeout, provider reconciliation | Product Owner and Engineering Lead | Flag; no exact-once guarantee from a single API response |
| “Unauthorized” | Actor roles, delegated authority, tenant boundary and audit requirements | Product Owner and Security reviewer | Flag; do not infer policy from role names |
| “Concurrent refunds” | What counts as success, ordering, pending operations, failure/timeout behavior and observation point | Finance and Engineering Lead | Flag; require an observable state and history |

The illustrative ₹1,000 paid / two ₹700 concurrent refund requests should never yield cumulative successful refunds above ₹1,000. This safety invariant is clear at a high level, but expected individual responses and timeout behavior remain unresolved. A verifier cannot label a particular request's result wrong until the contract defines those semantics. A concurrent history checker may help once a sequential model and reliable operation history exist [S-014].

## Feasibility priority and proposed narrow validation slice

1. Validate the approval loop using the supplied synthetic rules: show source clause, candidate contract, unresolved fields, explicit human approval, and a failing case. The current probe lacks approval records and case derivation.
2. Implement a domain-neutral core probe for typed rules, invariants, scenario histories, and evidence. Use discount and refund as test fixtures, with an unrelated fixture later to check that the core is not e-commerce-specific.
3. Separate deterministic decision checks from stateful and concurrent checks. A concurrent refund check needs operation IDs, state observations, and scheduling or trace capture; the current Python probe does not supply these.
4. Evaluate LLM-assisted extraction only after a manual baseline. Measure unsupported clauses, ambiguity detection, reviewer correction effort, and contract-to-source traceability on synthetic inputs. No mandatory model or paid service is assumed.
5. Establish a safe execution boundary before processing unknown code. The current trusted-only probe is insufficient; Docker defaults do not prove isolation [S-009].

This report did not itself select the architecture or MVP. The subsequent [Phase 1 gate](PHASE1_GATE.md) and [ADR-0001](../architecture/ADR-0001-first-release-boundary.md) select a bounded first-release workflow. The product target is 2026-12-24, with internal submission on 2026-12-27 and an `UNKNOWN` organizer cutoff. A release covering every listed domain, concurrency failure mode, and natural-language conversion is not supported by the current evidence or schedule.
