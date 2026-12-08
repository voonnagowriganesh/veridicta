"""Ensure altered upstream execution evidence cannot silently normalize."""

from pathlib import Path
import hashlib
import json
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from experiments.real_world import check_promo002_replays, normalize_promo002, run_promo002
from veridicta.refund_evidence import attach_refund_git_scope


ROOT = Path(__file__).resolve().parent.parent


class Promo002EvidenceTest(unittest.TestCase):
    def test_git_binding_requires_exact_executed_bytes_and_clean_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            source = repo / "promotion_engine/refund.py"
            source.parent.mkdir()
            subprocess.run(["git", "init", "-q", str(repo)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "config", "core.autocrlf", "false"], check=True)
            commits = []
            hashes = []
            original = (b"def calculate_refund(\r\n"
                        b"    remaining = total_paid - refunded_total\r\n"
                        b"    if refund_amount > remaining:\r\n"
                        b"        pass\r\n"
                        b'    "refunded_total": str((refunded_total + refund_amount).quantize\r\n')
            seeded = original.replace(b"if refund_amount > remaining:",
                                      b"if refund_amount > total_paid:")
            for content in (original, seeded, original):
                source.write_bytes(content)
                hashes.append(hashlib.sha256(content).hexdigest())
                subprocess.run(["git", "-C", str(repo), "add", "promotion_engine/refund.py"], check=True)
                subprocess.run(["git", "-C", str(repo), "-c", "user.name=Test", "-c",
                                "user.email=test@example.invalid", "commit", "-qm", "source"], check=True)
                commits.append(subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                                              check=True, capture_output=True, text=True).stdout.strip())
            refs = dict(zip(("baseline", "candidate", "fixed"), commits))
            report = {"execution_evidence_mode": "restricted_docker_run_raw_mapping_checked",
                      "execution_provenance": {side: {"source_sha256": digest} for side, digest in
                                               zip(refs, hashes)}}
            bound = attach_refund_git_scope(report, repo, refs, "promotion_engine/refund.py")
            self.assertTrue(bound["git_source_scope"]["executed_source_hashes_match_git_blobs"])
            self.assertEqual(bound["git_source_scope"]["commits"], refs)
            report["execution_provenance"]["candidate"]["source_sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "candidate Git blob"):
                attach_refund_git_scope(report, repo, refs, "promotion_engine/refund.py")
            with self.assertRaisesRegex(ValueError, "relative POSIX"):
                attach_refund_git_scope(report, repo, refs, "../refund.py")
            (repo / "untracked.txt").write_text("dirty")
            with self.assertRaisesRegex(ValueError, "clean"):
                attach_refund_git_scope(report, repo, refs, "promotion_engine/refund.py")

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
