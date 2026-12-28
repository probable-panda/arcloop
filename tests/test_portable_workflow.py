"""Check the handoff a coordinator can give a fresh agent."""

import re
import shutil
import tempfile
import unittest
from pathlib import Path


class PortableWorkflowTests(unittest.TestCase):
    def test_workflow_can_be_read_from_an_isolated_copy(self):
        source = Path(__file__).resolve().parents[1] / "docs"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve() / "workflow"
            shutil.copytree(source, root, symlinks=True)
            pending = [root / "WORKFLOW.md"]
            visited = set()
            while pending:
                page = pending.pop()
                if page in visited:
                    continue
                visited.add(page)
                self.assertTrue(page.is_file(), f"Missing page {page.name}")
                self.assertFalse(page.is_symlink(), f"Linked page {page.name}")
                for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                    if link.startswith(("https://", "http://", "#")):
                        continue
                    path = page.parent / link.partition("#")[0]
                    self.assertIn(root, path.resolve().parents, f"External dependency in {page.name}: {link}")
                    self.assertTrue(path.is_file(), f"Broken link in {page.name}: {link}")
                    if path.suffix == ".md":
                        pending.append(path)
            self.assertEqual(visited, set(root.rglob("*.md")))
