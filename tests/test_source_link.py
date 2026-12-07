"""Source links require exact evidence and retain their limited authority."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from veridicta.intake import intake_requirements
from veridicta.source_link import link_requirements
from veridicta.cli import attach_source_link
from veridicta.passport import render_refund_html
from veridicta.refund_sequence import verify_refund_sequence


ROOT = Path(__file__).resolve().parent.parent
CONTRACT = json.loads((ROOT / "experiments/real_world/promotion_refund_sequence_contract_v2.json").read_text())
SOURCE = b"Refunds read the saved allocation snapshot for each selected item.\n"
MAPPING = [{"clause_id": "PROMO2-ITEM-LIMIT", "span_id": "span-1",
            "reviewer": "local reviewer", "reason": "Supplementary source context only"}]


class SourceLinkTest(unittest.TestCase):
    def test_attested_link_preserves_unmapped_clauses(self):
        draft = intake_requirements(SOURCE, "public README")
        report = link_requirements(SOURCE, draft, CONTRACT, MAPPING)
        self.assertEqual(report["status"], "locally_reviewer_attested")
        self.assertEqual(len(report["links"]), 1)
        self.assertEqual(len(report["unmapped_clause_ids"]), len(CONTRACT["clauses"]) - 1)
        self.assertIn("not authenticated", report["limitations"][0])

    def test_rejects_changed_source_draft_contract_and_mapping(self):
        draft = intake_requirements(SOURCE, "public README")
        invalid = [
            (SOURCE + b"changed", draft, CONTRACT, MAPPING),
            (SOURCE, {**draft, "status": "approved"}, CONTRACT, MAPPING),
            (SOURCE, draft, {**CONTRACT, "approval": {**CONTRACT["approval"], "status": "draft"}}, MAPPING),
            (SOURCE, draft, CONTRACT, MAPPING + MAPPING),
            (SOURCE, draft, CONTRACT, [{**MAPPING[0], "span_id": "span-999"}]),
        ]
        for args in invalid:
            with self.subTest(args=args[0][:10]):
                with self.assertRaises(ValueError):
                    link_requirements(*args)

    def test_cli_report_is_written_only_to_new_path(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            paths = [base / name for name in ("source.md", "draft.json", "contract.json", "mappings.json", "link.json")]
            paths[0].write_bytes(SOURCE)
            for path, value in zip(paths[1:4], (intake_requirements(SOURCE, "public README"), CONTRACT, MAPPING)):
                path.write_text(json.dumps(value), encoding="utf-8")
            cmd = [sys.executable, "-B", "-m", "veridicta", "link-requirements",
                   *map(str, paths[:4]), "--json", str(paths[4])]
            result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(paths[4].read_text())["kind"], "requirement_to_contract_link")
            self.assertEqual(subprocess.run(cmd, cwd=ROOT, capture_output=True).returncode, 2)

    def test_source_link_attachment_rejects_wrong_contract_and_escapes_html(self):
        link = link_requirements(SOURCE, intake_requirements(SOURCE, "<public README>"),
                                 CONTRACT, [{**MAPPING[0], "reason": "<review>"}])
        link["contract_sha256"] = "a" * 64
        observations = [{"id": "one", "total_paid_cents": 100, "initial_refunded_cents": 0,
                         "operations": [{"id": "A", "item_id": "A", "quantity": 1,
                                         "selected_net_cents": 100,
                                         "observation": {"refund_cents": 100,
                                                         "new_refunded_total_cents": 100}}]}]
        report = verify_refund_sequence(CONTRACT, observations)
        with self.assertRaises(ValueError):
            attach_source_link(report, link, "b" * 64, "c" * 64)
        report["contract_sha256"] = "a" * 64
        attach_source_link(report, link, "b" * 64, "a" * 64)
        report["replay_args"] = ["verify-refund-sequence", "contract.json", "observations.json",
                                 "--source-link", "link.json"]
        html = render_refund_html(report)
        self.assertIn("&lt;review&gt;", html)
        self.assertNotIn("<review>", html)
        self.assertIn("--source-link &#x27;link.json&#x27;", html)


if __name__ == "__main__":
    unittest.main()
