"""Bind reviewed source spans to approved clauses without inferring policy semantics."""

import hashlib

from .contracts import require_keys, require_text, validate_contract
from .intake import intake_requirements
from .refund_sequence import validate_refund_contract


def link_requirements(raw_source, draft, contract, mappings):
    """Check exact source and clause identities; mappings remain local attestations."""
    if not isinstance(draft, dict) or draft.get("kind") != "requirement_source_draft":
        raise ValueError("expected a requirement source draft")
    canonical = intake_requirements(raw_source, draft.get("source_locator"))
    if draft != canonical:
        raise ValueError("source draft differs from deterministic extraction or source bytes")
    if not isinstance(contract, dict):
        raise ValueError("contract must be a JSON object")
    if contract.get("kind") == "sequential_refund":
        validate_refund_contract(contract)
        clauses = contract["clauses"]
    else:
        validate_contract(contract)
        clauses = contract["rules"]
    if not isinstance(mappings, list):
        raise ValueError("mappings must be a list")
    spans = {row["id"]: row for row in canonical["candidates"]}
    clause_ids = {row["id"] for row in clauses}
    seen = set()
    links = []
    for row in mappings:
        require_keys(row, ("clause_id", "span_id", "reviewer", "reason"), "source mapping")
        for key in row:
            require_text(row[key], key)
        pair = (row["clause_id"], row["span_id"])
        if row["clause_id"] not in clause_ids or row["span_id"] not in spans or pair in seen:
            raise ValueError("source mapping has unknown or repeated clause/span identity")
        seen.add(pair)
        span = spans[row["span_id"]]
        links.append({**row, "start_line": span["start_line"],
                      "end_line": span["end_line"], "source_text": span["text"]})
    return {
        "schema_version": 1, "kind": "requirement_to_contract_link",
        "status": "locally_reviewer_attested" if links else "unmapped",
        "contract_id": contract["id"], "contract_version": contract["version"],
        "contract_approval": contract["approval"],
        "source_locator": canonical["source_locator"],
        "source_sha256": hashlib.sha256(raw_source).hexdigest(),
        "links": links,
        "unmapped_clause_ids": sorted(clause_ids - {row["clause_id"] for row in links}),
        "limitations": ["A named reviewer locally attested each mapping; identity is not authenticated.",
                        "A source-span link does not prove that the clause faithfully represents the policy.",
                        "Unmapped clauses remain visible and must not be counted as source-covered."],
    }
