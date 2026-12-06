"""Build a deterministic Windows review bundle around the Veridicta zipapp."""

from argparse import ArgumentParser
import hashlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0rc1"
STAMP = (1980, 1, 1, 0, 0, 0)
SOURCES = {
    "LICENSE": ROOT / "LICENSE",
    "QUICKSTART.md": ROOT / "docs/RELEASE_QUICKSTART.md",
    "examples/promo002-contract.json": ROOT / "experiments/real_world/promotion_refund_sequence_contract_v2.json",
    "examples/promo002-baseline.json": ROOT / "competition/evidence-pack/real-world/promo002-baseline-observations.json",
    "examples/promo002-candidate.json": ROOT / "competition/evidence-pack/real-world/promo002-seeded-observations.json",
    "examples/promo002-fixed.json": ROOT / "competition/evidence-pack/real-world/promo002-fixed-observations.json",
}


def _entry(archive, name, payload):
    info = ZipInfo(name, STAMP)
    info.compress_type = ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    archive.writestr(info, payload)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix != ".zip" or output.exists() or output.name != f"veridicta-{VERSION}-windows.zip":
        parser.error(f"choose a new path named veridicta-{VERSION}-windows.zip")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as folder:
        pyz = Path(folder) / f"veridicta-{VERSION}.pyz"
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/build_release.py"), str(pyz)],
                       cwd=ROOT, check=True, capture_output=True)
        payloads = {name: path.read_bytes() for name, path in SOURCES.items()}
        payloads[pyz.name] = pyz.read_bytes()
        digest_lines = [f"{hashlib.sha256(data).hexdigest()}  {name}" for name, data in
                        sorted(payloads.items())]
        payloads["SHA256SUMS.txt"] = ("\n".join(digest_lines) + "\n").encode("ascii")
        with ZipFile(output, "w") as archive:
            for name, data in sorted(payloads.items()):
                _entry(archive, name, data)
    print(f"{hashlib.sha256(output.read_bytes()).hexdigest()}  {output.name}")


if __name__ == "__main__":
    main()
