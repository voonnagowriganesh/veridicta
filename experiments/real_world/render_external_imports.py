"""Rebuild product-generated Passports from preserved local upstream recordings."""

import json
from pathlib import Path

from veridicta.external import import_external
from veridicta.passport import render_external_html


ROOT = Path(__file__).resolve().parents[2]
DESTINATION = ROOT / "competition/evidence-pack/real-world"


def main():
    for name in ("external_bc001_baseline", "external_bc001_seeded", "external_promo001_baseline"):
        manifest = ROOT / "experiments/real_world" / f"{name}.json"
        report = import_external(manifest, ROOT)
        (DESTINATION / f"{name}.json").write_text(
            json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (DESTINATION / f"{name}.html").write_text(render_external_html(report), encoding="utf-8")
        print(json.dumps({"id": report["id"], "counts": report["counts"]}, sort_keys=True))


if __name__ == "__main__":
    main()
