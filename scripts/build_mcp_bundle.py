"""Build a deterministic source bundle for the optional local MCP server."""

from argparse import ArgumentParser
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
NAME = "veridicta-0.1.0rc2-mcp1-windows.zip"
STAMP = (1980, 1, 1, 0, 0, 0)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.name != NAME or output.exists():
        parser.error(f"choose a new path named {NAME}")

    payloads = {
        "LICENSE": (ROOT / "LICENSE").read_bytes(),
        "README-MCP.md": (ROOT / "docs/MCP_RELEASE_QUICKSTART.md").read_bytes(),
        "requirements-mcp.txt": b"mcp==2.3.0\n",
        "data/leave-contract.json": (ROOT / "examples/leave-contract.json").read_bytes(),
        "data/leave-observations.json": (ROOT / "examples/leave-observations.json").read_bytes(),
    }
    for path in sorted((ROOT / "veridicta").glob("*.py")):
        payloads[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    payloads["SHA256SUMS.txt"] = ("".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n"
        for name, data in sorted(payloads.items())
    )).encode("ascii")

    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "w") as archive:
        for name, data in sorted(payloads.items()):
            info = ZipInfo(name, STAMP)
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    print(f"{hashlib.sha256(output.read_bytes()).hexdigest()}  {output.name}")


if __name__ == "__main__":
    main()
