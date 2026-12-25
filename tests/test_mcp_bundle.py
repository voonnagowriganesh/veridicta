"""Check the optional MCP source bundle without installing its SDK."""

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
NAME = "veridicta-0.1.0rc2-mcp1-windows.zip"


class McpBundleTest(unittest.TestCase):
    def test_reproducible_archive_and_member_hashes(self):
        with tempfile.TemporaryDirectory() as folder:
            archives = []
            for label in ("a", "b"):
                output = Path(folder) / label / NAME
                subprocess.run([sys.executable, "-B", str(ROOT / "scripts/build_mcp_bundle.py"),
                                str(output)], cwd=ROOT, check=True, capture_output=True)
                archives.append(output)
            self.assertEqual(archives[0].read_bytes(), archives[1].read_bytes())

            with ZipFile(archives[0]) as archive:
                names = set(archive.namelist())
                self.assertIn("veridicta/mcp_server.py", names)
                self.assertIn("README-MCP.md", names)
                self.assertEqual(archive.read("requirements-mcp.txt"), b"mcp==2.3.0\n")
                lines = archive.read("SHA256SUMS.txt").decode("ascii").splitlines()
                self.assertEqual(len(lines), len(names) - 1)
                for line in lines:
                    digest, name = line.split("  ", 1)
                    self.assertIn(name, names)
                    self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(), digest)


if __name__ == "__main__":
    unittest.main()
