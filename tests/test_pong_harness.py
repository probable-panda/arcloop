import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('check', Path(__file__).parents[1] / 'evals/pong/check.py')
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class HarnessTests(unittest.TestCase):
    def test_missing_adapter_records_every_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'evidence'
            self.assertFalse(check.run([str(Path(directory) / 'missing')], output))
            results = json.loads((output / 'results.json').read_text())
            self.assertEqual(len(results), 5)
            self.assertTrue(all(not r['passed'] and 'FileNotFoundError' in r['error']
                                for r in results))

    def failure(self, program, expected):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'evidence'
            self.assertFalse(check.run([sys.executable, '-u', '-c', program], output, timeout=0.1))
            results = json.loads((output / 'results.json').read_text())
            self.assertEqual(len(results), 5)
            self.assertTrue(all(not r['passed'] and expected in r['error'] for r in results))
            self.assertEqual(len(list(output.glob('*.jsonl'))), 5)

    def test_malformed(self):
        self.failure("import sys\nfor line in sys.stdin: print('bad', flush=True)", 'JSONDecodeError')

    def test_partial_line_times_out(self):
        self.failure("import sys,time\nsys.stdout.write('{'); sys.stdout.flush(); time.sleep(5)", 'TimeoutError')

    def test_exit(self):
        self.failure('pass', 'EOFError')

    def test_false_snapshot_fails(self):
        self.failure("import sys\nfor line in sys.stdin: print('{}', flush=True)", 'KeyError')

    def test_initial_oracle(self):
        good = check.state(phase='title')
        check.initial(good)
        for change in [dict(scores=[1, 0]), dict(left=50), dict(winner='left')]:
            with self.assertRaises(AssertionError):
                check.initial(dict(good, **change))


if __name__ == '__main__':
    unittest.main()
