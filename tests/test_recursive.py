"""The two workflow trees are reproducible and can diverge without sharing files."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from evals.recursive.prepare import BASE, prepare


class RecursivePreparationTests(unittest.TestCase):
    def test_prepare(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            trial = root / 'first'
            manifest = prepare(trial)
            self.assertEqual(json.loads((trial / 'manifest.json').read_text()), manifest)
            self.assertEqual(manifest, prepare(root / 'second'))
            self.assertEqual(manifest['baseline'], BASE)
            self.assertEqual(manifest['mode'], 'pilot')
            with self.assertRaises(FileExistsError):
                prepare(trial)
            work = trial / 'workspace'
            self.assertEqual({p.name for p in work.iterdir()}, {'brief.md', 'method', 'product'})
            self.assertFalse(any(p.is_symlink() for p in work.rglob('*')))
            self.assertEqual(
                {p.relative_to(work).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in work.rglob('*') if p.is_file()}, manifest['inputs'])
            self.assertEqual(len(list((work / 'method').glob('*.md'))), 9)
            method = work / 'method' / 'WORKFLOW.md'
            product = work / 'product' / 'docs' / 'WORKFLOW.md'
            self.assertEqual(method.read_bytes(), product.read_bytes())
            product.write_text("Change only the product.", encoding='utf-8')
            self.assertNotEqual(method.read_bytes(), product.read_bytes())
            self.assertEqual(hashlib.sha256(method.read_bytes()).hexdigest(),
                             manifest['inputs']['method/WORKFLOW.md'])
