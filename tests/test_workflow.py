"""The guided source-to-verdict handoff binds approved clauses to existing verifier modes."""

import json
from pathlib import Path
import shutil
import tempfile
import subprocess
import unittest

from examples.change_assessment_demo import main as build_demo
from examples.workflow_demo import main as build_workflow_demo
from veridicta.intake import intake_requirements
from veridicta.workflow import run_workflow


ROOT = Path(__file__).resolve().parent.parent


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


class WorkflowTest(unittest.TestCase):
    def test_judge_workflow_demo_emits_recorded_passport_and_html(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "workflow-demo"
            report = build_workflow_demo(output)
            self.assertEqual(report["workflow"]["mode"], "paired_git_recorded")
            self.assertEqual(report["counts"]["new_regression"], 1)
            self.assertEqual(report["counts"]["unknown_missing_observation"], 1)
            self.assertFalse(report["git"]["dirty"])
            self.assertTrue((output / "workflow-passport.json").is_file())
            self.assertTrue((output / "workflow-passport.html").is_file())
            self.assertIn(b"Deny requests at or above the available balance.",
                          (output / "repo/policy.md").read_bytes())
            html = (output / "workflow-passport.html").read_text(encoding="utf-8")
            self.assertIn('href="fix-check.json"', html)
            self.assertIn('--case new-regression', html)

    def test_refund_workflow_joins_source_contract_and_recorded_fix(self):
        with tempfile.TemporaryDirectory() as folder:
            workspace = Path(folder)
            source = b"Refunds allocate discounts per item.\n\nRefund reads the original order trace.\n"
            (workspace / "source.md").write_bytes(source)
            contract = json.loads((ROOT / "experiments/real_world/promotion_refund_sequence_contract_v2.json").read_text())
            write(workspace / "contract.json", contract)
            write(workspace / "draft.json", intake_requirements(source, "synthetic public policy source"))
            write(workspace / "mappings.json", [
                {"clause_id": "PROMO2-REFUND-FORMULA", "span_id": "span-1",
                 "reviewer": "Fixture reviewer", "reason": "Related context only."},
                {"clause_id": "PROMO2-REFUND-FORMULA", "span_id": "span-3",
                 "reviewer": "Fixture reviewer", "reason": "Related context only."}])
            for name in ("baseline", "seeded", "fixed"):
                shutil.copyfile(ROOT / f"competition/evidence-pack/real-world/promo002-{name}-observations.json",
                                workspace / f"{name}.json")
            write(workspace / "workflow.json", {"schema_version": 1,
                "kind": "approved_requirement_workflow", "mode": "refund_sequence_recorded",
                "source": "source.md", "draft": "draft.json", "contract": "contract.json",
                "mappings": "mappings.json", "verification": {
                    "baseline": "baseline.json", "candidate": "seeded.json", "fixed": "fixed.json"}})
            report = run_workflow(workspace / "workflow.json", workspace)
            self.assertEqual(report["fix_check"], "passed_recorded_controls")
            self.assertEqual(len(report["comparisons"]), 7)
            self.assertEqual(len(report["source_link"]["links"]), 2)
            self.assertEqual(len(report["source_link"]["unmapped_clause_ids"]), 5)
            self.assertEqual(report["workflow"]["mode"], "refund_sequence_recorded")
            self.assertEqual(report["mode"], "recorded_three_way_comparison")

    def test_paired_git_workflow_joins_source_to_approved_candidate(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "demo"
            build_demo(output)
            repo, data = output / "repo", output / "data"
            source = b"Deny requests that exceed the available balance.\n"
            (repo / "policy.md").write_bytes(source)
            contract = json.loads((data / "candidate-contract.json").read_text(encoding="utf-8"))
            draft = intake_requirements(source, "synthetic leave policy")
            # Bind intake directly to the byte-exact candidate contract consumed
            # by the Git change manifest, not a reserialized equivalent.
            write(repo / "draft.json", draft)
            write(repo / "mappings.json", [{"clause_id": "L-OVER-BALANCE", "span_id": "span-1",
                "reviewer": "Fixture reviewer", "reason": "Fixture mapping."}])
            change = json.loads((data / "original-manifest.json").read_text(encoding="utf-8"))
            for side in ("baseline", "candidate"):
                change[side]["contract"] = "../data/" + change[side]["contract"]
                change[side]["observations"] = "../data/" + change[side]["observations"]
            # The product manifest resolves evidence from its own directory and rejects parent paths.
            # Copy its four bounded JSON artifacts beside the selected workspace instead.
            for name in ("baseline-contract.json", "candidate-contract.json",
                         "baseline-observations.json", "candidate-observations.json"):
                shutil.copyfile(data / name, repo / name)
            for side in ("baseline", "candidate"):
                change[side]["contract"] = change[side]["contract"].replace("../data/", "")
                change[side]["observations"] = change[side]["observations"].replace("../data/", "")
            write(repo / "change.json", change)
            write(repo / "workflow.json", {"schema_version": 1,
                "kind": "approved_requirement_workflow", "mode": "paired_git_recorded",
                "source": "policy.md", "draft": "draft.json", "contract": "candidate-contract.json",
                "mappings": "mappings.json", "verification": {"change_manifest": "change.json"}})
            subprocess.run(["git", "-C", str(repo), "add", "--", "policy.md",
                            "draft.json", "mappings.json", "change.json", "workflow.json",
                            "baseline-contract.json", "candidate-contract.json",
                            "baseline-observations.json", "candidate-observations.json"],
                           check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=Workflow Test", "-c",
                            "user.email=workflow@example.invalid", "commit", "-qm", "workflow artifacts"],
                           check=True, capture_output=True)
            # change.json must describe candidate contract version 2 as its mapped approved contract.
            report = run_workflow(repo / "workflow.json", repo)
            self.assertEqual(report["kind"], "software_change_passport")
            self.assertEqual(report["workflow"]["mode"], "paired_git_recorded")
            self.assertEqual(report["candidate"]["contract_sha256"],
                             report["workflow"]["contract_sha256"])
            self.assertEqual(len(report["source_link"]["links"]), 1)
            self.assertEqual(report["counts"]["new_regression"], 1)

    def test_rejects_paths_outside_the_selected_workspace(self):
        with tempfile.TemporaryDirectory() as folder:
            workspace = Path(folder)
            manifest = {"schema_version": 1, "kind": "approved_requirement_workflow",
                        "mode": "refund_sequence_recorded", "source": "../outside.md"}
            write(workspace / "workflow.json", manifest)
            with self.assertRaisesRegex(ValueError, "missing source"):
                run_workflow(workspace / "workflow.json", workspace)


if __name__ == "__main__":
    unittest.main()
