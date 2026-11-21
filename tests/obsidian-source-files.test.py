import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[1] / "plugins/ew-obsidian-knowledge-forge"
SCRIPTS = PLUGIN / "skills/obsidian-knowledge-forge/scripts"


class SourceFilePackagingTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.staging = self.work / "staging"
        self.output = self.work / "test.zip"
        self.original = "90-Originals/DOC-001/設備巡檢.md"
        self.notes = ["90-Sources/DOC-001/巡檢一.md", "90-Sources/DOC-001/巡檢二.md"]
        self.raw = "第一節\r\n第二節\r\n附錄中的既有文法 [[external-note]]\r\n".encode()
        self.write(self.original, self.raw)
        for index, note in enumerate(self.notes, start=1):
            self.write(note, f"# 第 {index} 節\n\n記錄巡檢結果。\n\n[[{self.original}|原件]]\n".encode())
        self.entries = [{
            "source_id": "DOC-001",
            "original": self.original,
            "sha256": hashlib.sha256(self.raw).hexdigest(),
            "full_text_notes": self.notes,
        }]
        self.manifest("Source Files.json", self.entries)

    def write(self, relpath, data):
        path = self.staging / relpath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def manifest(self, name, entries):
        self.write(f"00-Home/{name}", json.dumps(entries, ensure_ascii=False).encode())

    def build(self, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "build_vault_zip.py"), str(self.staging),
             str(self.output), "--vault-name", "巡檢 Vault", *args],
            capture_output=True, text=True,
        )

    def test_original_bytes_and_full_text_parts(self):
        graph = subprocess.run(
            [sys.executable, str(SCRIPTS / "validate_graph.py"), str(self.staging)],
            capture_output=True, text=True,
        )
        self.assertEqual(graph.returncode, 0, graph.stdout)
        result = self.build()
        self.assertEqual(result.returncode, 0, result.stderr)
        with zipfile.ZipFile(self.output) as package:
            self.assertIsNone(package.testzip())
            self.assertEqual(package.read(f"巡檢 Vault/{self.original}"), self.raw)
            for note in self.notes:
                self.assertIn(self.original.encode(), package.read(f"巡檢 Vault/{note}"))

    def test_missing_original_preserves_previous_zip(self):
        self.assertEqual(self.build().returncode, 0)
        previous = self.output.read_bytes()
        (self.staging / self.original).unlink()
        self.assertIn("Missing original file", self.build().stderr)
        self.assertEqual(self.output.read_bytes(), previous)

    def test_reject_changed_original(self):
        self.write(self.original, b"modified")
        self.assertIn("SHA-256 mismatch", self.build().stderr)
        self.assertFalse(self.output.exists())

    def test_reject_missing_full_text_or_link(self):
        (self.staging / self.notes[1]).unlink()
        self.assertIn("Missing full-text Markdown", self.build().stderr)
        self.write(self.notes[1], b"full text with no original reference")
        self.assertIn("must link to its original", self.build().stderr)

    def test_reject_unregistered_source_file(self):
        self.manifest("Source Files.json", [])
        self.assertIn("Unregistered originals", self.build().stderr)

    def test_project_volume_uses_unique_manifest_name(self):
        (self.staging / "00-Home/Source Files.json").unlink()
        self.manifest("Source Files-Part01.json", self.entries)
        self.assertNotEqual(self.build().returncode, 0)
        result = self.build("--part", "01")
        self.assertEqual(result.returncode, 0, result.stderr)
        with zipfile.ZipFile(self.output) as package:
            self.assertIn("巡檢 Vault/00-Home/Source Files-Part01.json", package.namelist())


if __name__ == "__main__":
    unittest.main()
