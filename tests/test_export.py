import re
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from scripts.export_project import ROOT, export, sanitize


class ReviewTests(unittest.TestCase):
    def test_redaction(self):
        sample = b"- Actual race result: private\n- Training cycle: private\n"
        clean = sanitize("docs/BRIEF.md", sample)
        self.assertNotIn(b"private", clean)
        self.assertEqual(clean.count(b"\n"), 2)

    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ["scripts/phase0.sha256"] + [
                row.split("  ")[1] for row in (ROOT / "scripts/phase0.sha256").read_text().splitlines()
            ]:
                dest = root / name
                dest.parent.mkdir(exist_ok=True, parents=True)
                dest.write_bytes((ROOT / name).read_bytes())
            for name in [".env", "other.zip", "user.db", "notes.md", "token.txt",
                         ".git/config", "node_modules/a.py", "__pycache__/b.py"]:
                file = root / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(root.name + "-marker")
            target = export(root)
            original = target.read_bytes()
            with ZipFile(target) as archive:
                for name in archive.namelist():
                    self.assertNotIn((root.name + "-marker").encode(), archive.read(name))
                for name in ["docs/BRIEF.md", "docs/HISTORICAL_BACKTESTING.md"]:
                    self.assertEqual(archive.read(name).decode().count("[đã ẩn]"), 6)
                archive.extractall(root / "clean")
            self.assertEqual(original, export(root / "clean").read_bytes())
            (root / "README.md").write_text("unexpected edit")
            with self.assertRaises(ValueError):
                export(root)
            self.assertEqual(original, target.read_bytes())

    def test_mapping(self):
        lines = (ROOT / "docs/BRIEF.md").read_text(encoding="utf-8-sig").splitlines()
        expected = [i for i, s in enumerate(lines, 1) if s.strip()
                    and not s.startswith(("#", "---", "|---", "| Input scenario"))]
        matrix = (ROOT / "docs/REQUIREMENT_TRACEABILITY.md").read_text(encoding="utf-8-sig")
        self.assertEqual(expected, list(map(int, re.findall(r"^\|L(\d+) ·", matrix, re.M))))
        for row in matrix.splitlines():
            if row.startswith("|L"):
                self.assertEqual(row.count("|"), 8)
        for path in set(re.findall(r"\]\(([^)]+\.md)\)", matrix)):
            self.assertTrue((ROOT / "docs" / path).is_file(), path)

