"""Build a standalone Veridicta zipapp using the standard library."""

from argparse import ArgumentParser
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import zipapp


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix != ".pyz" or output.exists():
        parser.error("choose a new output file ending in .pyz")

    package = Path(__file__).resolve().parents[1] / "veridicta"
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as temporary:
        staging = Path(temporary)
        shutil.copytree(package, staging / package.name,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copyfile(package.parent / "LICENSE", staging / "LICENSE")
        shutil.copyfile(package / "__main__.py", staging / "__main__.py")
        entry = staging / "__main__.py"
        entry.write_text(
            entry.read_text(encoding="utf-8").replace("from .cli", "from veridicta.cli"),
            encoding="utf-8",
        )
        zipapp.create_archive(staging, output, compressed=True)


if __name__ == "__main__":
    main()
