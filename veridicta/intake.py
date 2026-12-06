"""Offline, source-preserving requirement intake for human contract drafting."""

import hashlib
import re


MAX_SOURCE_BYTES = 256 * 1024
AMBIGUITY_MARKERS = {
    "may": r"\bmay\b",
    "should": r"\bshould\b",
    "usually": r"\busually\b",
    "normally": r"\bnormally\b",
    "reasonable": r"\breasonable\b",
    "as appropriate": r"\bas appropriate\b",
    "etc.": r"\betc\."
}


def intake_requirements(raw, locator):
    """Extract line-bounded source blocks; never infer executable business semantics."""
    if not isinstance(locator, str) or not locator.strip():
        raise ValueError("source locator must be nonempty")
    if not isinstance(raw, bytes) or not raw or len(raw) > MAX_SOURCE_BYTES:
        raise ValueError("source must be 1–262144 UTF-8 bytes")
    try:
        source = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("source must be UTF-8 text") from exc
    if any(ord(char) < 32 and char not in "\r\n\t" for char in source):
        raise ValueError("source contains control characters")
    blocks = []
    current = []
    start = None
    for number, line in enumerate(source.splitlines(), 1):
        if line.strip():
            if start is None:
                start = number
            current.append(line)
        elif current:
            blocks.append((start, number - 1, "\n".join(current)))
            current, start = [], None
    if current:
        blocks.append((start, len(source.splitlines()), "\n".join(current)))
    if not blocks:
        raise ValueError("source contains no nonempty clauses")
    candidates = []
    for start, end, text in blocks:
        markers = [name for name, pattern in AMBIGUITY_MARKERS.items()
                   if re.search(pattern, text, flags=re.IGNORECASE)]
        candidates.append({"id": f"span-{start}", "start_line": start, "end_line": end,
                           "text": text, "ambiguity_markers": markers,
                           "review_status": "human_review_required"})
    return {"schema_version": 1, "kind": "requirement_source_draft",
            "source_locator": locator.strip(),
            "source_sha256": hashlib.sha256(raw).hexdigest(),
            "status": "unapproved_nonexecutable_draft",
            "extraction_method": "deterministic_blank_line_blocks",
            "candidates": candidates,
            "limitations": ["Blank-line blocks are source spans, not verified business clauses.",
                            "Ambiguity markers are heuristic and may miss or overflag uncertainty.",
                            "A human must draft and approve an executable contract separately."]}
