"""Deliberately disable balance failures in an isolated Beancount image.

This creates a seeded defect. It is not an upstream or historical bug.
"""

import hashlib
from pathlib import Path


path = Path("/usr/local/lib/python3.11/site-packages/beancount/ops/balance.py")
original = path.read_bytes()
needle = b"if abs(diff_amount.number) > tolerance:"
replacement = b"if abs(diff_amount.number) > tolerance and False:  # SEEDED DEFECT"
if original.count(needle) != 1:
    raise SystemExit("upstream comparator identity changed; refusing seed")
modified = original.replace(needle, replacement)
path.write_bytes(modified)
print("seeded_balance_original_sha256=" + hashlib.sha256(original).hexdigest())
print("seeded_balance_modified_sha256=" + hashlib.sha256(modified).hexdigest())
