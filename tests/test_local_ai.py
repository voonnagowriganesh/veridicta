"""Local AI suggestions preserve source identity and cannot approve contracts."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from veridicta.intake import intake_requirements
from veridicta.local_ai import parse_proposals, prepare, suggest


ROOT = Path(__file__).resolve().parent.parent


class LocalAiTest(unittest.TestCase):
    def setUp(self):
        self.source = b"Refund must not exceed paid total.\n\nRefund promptly after review.\n"
        self.draft = intake_requirements(self.source, "public synthetic policy")
        self.ids = [row["id"] for row in self.draft["candidates"]]

    def test_exact_source_and_bounded_selection(self):
        selected, prompt, schema = prepare(self.source, self.draft, self.ids)
        self.assertEqual([row["id"] for row in selected], self.ids)
        self.assertIn("never approve", prompt.lower())
        self.assertEqual(schema["items"]["properties"]["span_id"]["enum"], self.ids)
        for raw, ids in ((b"changed", self.ids), (self.source, self.ids * 2),
                         (self.source, ["unknown"])):
            with self.assertRaises(ValueError):
                prepare(raw, self.draft, ids)

    def test_response_identity_and_malformed_result(self):
        proposals = [{"span_id": self.ids[0], "classification": "rule",
                      "draft_clause": "Refund at most paid.", "question": ""},
                     {"span_id": self.ids[1], "classification": "ambiguous",
                      "draft_clause": "", "question": "How soon?"}]
        self.assertEqual(parse_proposals("prefix\n" + json.dumps(proposals), self.ids), proposals)
        self.assertIsNone(parse_proposals(json.dumps(proposals[:1]), self.ids))
        self.assertIsNone(parse_proposals(json.dumps([proposals[0]] * 2), self.ids))
        malformed = [{**proposals[0], "classification": {"unexpected": True}}, proposals[1]]
        self.assertIsNone(parse_proposals(json.dumps(malformed), self.ids))
        self.assertIsNone(parse_proposals("not JSON", self.ids))

    def test_runtime_requires_explicit_flag_and_returns_unapproved_only(self):
        with tempfile.TemporaryDirectory() as folder:
            runtime, model = Path(folder) / "reviewed.exe", Path(folder) / "model.gguf"
            runtime.write_bytes(b"test executable identity")
            model.write_bytes(b"test model identity")
            with self.assertRaisesRegex(ValueError, "trust-local-model-runtime"):
                suggest(self.source, self.draft, self.ids, runtime, model)
            output = json.dumps([{"span_id": span, "classification": "rule",
                                  "draft_clause": "review this", "question": ""} for span in self.ids]).encode()
            completed = subprocess.CompletedProcess([], 0, output, b"")
            with patch("veridicta.local_ai.subprocess.run", return_value=completed) as run:
                report = suggest(self.source, self.draft, self.ids, runtime, model, True)
            self.assertEqual(report["status"], "unapproved_nonexecutable_model_suggestions")
            self.assertEqual(len(report["proposals"]), 2)
            self.assertNotIn("approval", report)
            self.assertNotIn("OPENAI_API_KEY", run.call_args.kwargs["env"])
            with patch("veridicta.local_ai.subprocess.run",
                       return_value=subprocess.CompletedProcess([], 0, b"garbled", b"")):
                self.assertEqual(suggest(self.source, self.draft, self.ids, runtime, model, True)["status"],
                                 "unknown_model_result")

    def test_cli_rejects_missing_execution_flag(self):
        result = subprocess.run([sys.executable, "-B", "-m", "veridicta", "draft-requirements",
                                 "source.txt", "draft.json", "--span", "span-1",
                                 "--runtime", "runtime.exe", "--model", "model.gguf",
                                 "--json", "output.json"], cwd=ROOT, capture_output=True)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
