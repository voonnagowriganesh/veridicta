"""Ensure altered upstream execution evidence cannot silently normalize."""

from pathlib import Path
import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch

from experiments.real_world import check_promo002_replays, normalize_promo002, run_promo002


ROOT = Path(__file__).resolve().parent.parent


class Promo002EvidenceTest(unittest.TestCase):
    def test_run_tags_reject_path_escape(self):
        for action in (lambda: run_promo002.main("baseline", tag="../escape"),
                       lambda: normalize_promo002.main("baseline", tag="../escape"),
                       lambda: check_promo002_replays.main("../escape")):
            with self.assertRaisesRegex(ValueError, "tag"):
                action()

    def test_raw_output_modification_detected(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder)
            fixture = ROOT / "experiments/real_world/promotion_refund_sequence_cases_v2.json"
            (target / "promo002-baseline-run.json").write_text(json.dumps({
                "raw_sha256": hashlib.sha256(b"original").hexdigest(),
                "cases_sha256": hashlib.sha256(fixture.read_bytes()).hexdigest()}), encoding="utf-8")
            (target / "promo002-baseline-raw.json").write_bytes(b"modified")
            with patch.object(normalize_promo002, "OUT", target):
                with self.assertRaisesRegex(ValueError, "hash mismatch"):
                    normalize_promo002.main("baseline")


if __name__ == "__main__":
    unittest.main()
