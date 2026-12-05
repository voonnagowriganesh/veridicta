"""Check relative Markdown link targets in public repository documents."""

from pathlib import Path
import re
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", ".private", ".venv", "dist", "node_modules"}
links = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
bad = []
files = [path for path in ROOT.rglob("*.md") if not any(part in SKIP for part in path.relative_to(ROOT).parts)]
for path in files:
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        for match in links.finditer(line):
            destination = match.group(1).strip("<>")
            if destination.startswith(("http://", "https://", "mailto:", "#")):
                continue
            local = unquote(destination.split("#", 1)[0])
            if not local or not (path.parent / local).exists():
                bad.append(f"{path.relative_to(ROOT)}:{line_number}: {destination}")
print(f"{len(files)} Markdown files; {len(bad)} missing local targets")
for problem in bad:
    print(problem)
raise SystemExit(bool(bad))
