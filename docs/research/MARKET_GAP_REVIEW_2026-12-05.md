# Market gap and feature review — 2026-12-05

Task: `RES-003` / first `DEV-003` integration slice. This is a narrow comparison of current primary product documentation, not a market-wide survey or proof of superiority. The target is a useful local release by December 24, with internal submission December 27; the official cutoff time/zone remain unknown.

| Existing approach | Documented strength | Opportunity to test for Veridicta |
| --- | --- | --- |
| [GitHub Copilot code review](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/code-review) | Pull-request feedback, context from repository skills/MCP, and suggested fixes; GitHub says feedback can be wrong and needs human validation. | Treat review comments as suggestions; independently check a business-approved outcome on matched recordings and expose unknowns. |
| [CodeRabbit review](https://www.coderabbit.ai/review) | Context-aware PR/CLI review, correctness, test and policy checks, and suggested fixes. | A local, versioned business-intent oracle and reviewable change evidence rather than competing on generic line comments. This is a positioning hypothesis. |
| [Schemathesis](https://schemathesis.readthedocs.io/en/stable/) | Schema-derived property and stateful API tests with minimal reproducers. | Connect approved business clauses, baseline/candidate change classification and fix evidence even when no API service is available. Avoid duplicating generic API fuzzing. |
| [Diffy](https://github.com/twitter-archive/diffy/blob/master/README.md) | Live differential service comparison with noise estimation. The original repository is archived. | Judge baseline and candidate independently against approved intent, so a pre-existing violation is visible and an intended behavior change can be authorized. Recorded mode has weaker provenance than controlled live execution. |

The differentiator to validate is a **traceable decision**, not a claim of better bug detection: source clause → human-approved contract and expected change → Git-scoped matched workload → independent baseline/candidate verdict → replay/fix record → Software Change Passport. The pilot and first product slice cover only parts of this chain. A reviewer study and comparable benchmark are needed before claiming market advantage.

## Feature decisions for this checkpoint

| Candidate | Decision | Reason / evidence gate |
| --- | --- | --- |
| Explicit expected-change attestation and unapproved-change verdict | Build now | A paired comparison otherwise calls any changed approved contract an intended change. Require case, both expected values, reviewer and reason; label local attestation limits. |
| Unknown and untested states | Build now | Missing or changed inputs must not count as passes. Untested requirement denominator stays `UNKNOWN` until requirements map to cases. |
| Raw artifact hashes and Git revision identity | Build now | Fix replay needs a stable identity; hashes detect mismatch to trusted references but do not prove origin. |
| Escaped offline Passport | Build now | The reviewer can inspect source, scope, outcomes and limits without an online service. Validate HTML escaping and two-domain navigation. |
| Local model-assisted intake | Continue bounded evaluation | Qwen3 4B missed two ambiguities in 12 clauses. Require human review and a held-out corpus before promoting drafts. |
| MCP adapter | Integrate after core | Four-tool stdio pilot passed; product adapter must reuse validation and retain no execution tool. |
| General test generation, mutation, multi-agent review, API fuzzing, or cloud dashboard | Defer feature selection, not approved P0 scope | Existing tools cover much of this space, while the evidence chain still has gaps. Add only after a measurable corpus/reviewer benefit and developer review. |

## Loopholes to close before a release claim

1. A self-written reviewer name is not authentication. Record it as a local attestation and require a human release decision outside the checker.
2. A raw observation can be stale or fabricated. Pin file hashes and declare its producer; distinguish recorded from executed evidence. A Git commit alone does not prove the observation came from that commit.
3. A policy version change must carry case-specific expected-change approval. Wrong or missing approval is a finding.
4. File mappings can be partial. Suggestions and unmapped changes remain visible, and requirement coverage cannot be inferred from path names alone.
5. A fixed failing case can hide a nearby regression. Preserve the original report and rerun a related corpus before calling a fix verified.
6. The trusted Python adapter has host permissions. It must stay separate from recorded, model, HTML and MCP paths; no unknown-code support is claimed.

Next measurement: run a public-safe two-domain controlled corpus and ask the reviewer to make a release decision from the Passport. Record errors, time, false positives, omissions, and what a manual Git plus tests workflow reveals on the same corpus.
