"""Build a byte-reproducible standalone Veridicta zipapp."""

from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
STAMP = (1980, 1, 1, 0, 0, 0)


def entry(archive, name, data):
    info = ZipInfo(name, STAMP)
    info.compress_type = ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    archive.writestr(info, data)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix != ".pyz" or output.exists():
        parser.error("choose a new output file ending in .pyz")

    package = ROOT / "veridicta"
    output.parent.mkdir(parents=True, exist_ok=True)
    entrypoint = (package / "__main__.py").read_text(encoding="utf-8")
    entrypoint = entrypoint.replace("from .cli", "from veridicta.cli")
    with ZipFile(output, "w") as archive:
        entry(archive, "__main__.py", entrypoint.encode("utf-8"))
        entry(archive, "LICENSE", (ROOT / "LICENSE").read_bytes())
        for path in sorted(package.rglob("*.py")):
            entry(archive, path.relative_to(ROOT).as_posix(), path.read_bytes())


if __name__ == "__main__":
    main()
