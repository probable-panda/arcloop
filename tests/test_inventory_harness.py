import sys
import tempfile
import unittest
from pathlib import Path

from evals.inventory.check import Case, check_response, exercise


class InventoryHarnessTests(unittest.TestCase):
    case = Case('fixture', 'event_id,sku,delta\na,A,1\nb,B,2\n', {'A': 1, 'B': 2})

    def test_sorted_integer_object(self):
        check_response(self.case, 0, b'{"A":1,"B":2}\n', b'')
        for raw in (b'{"A":1,"B":3}', b'{"B":2,"A":1}', b'{"A":0,"A":1,"B":2}',
                    b'{"A":true,"B":2}', b'{"A":1.0,"B":2}', b'[["A",1],["B",2]]',
                    b'{"A":1,"B":2}\nrecord 3', b'invalid'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                check_response(self.case, 0, raw, b'')

    def test_row_failure_needs_record_number_and_status(self):
        case = Case('errors', '', {}, (2, 3))
        check_response(case, 1, b'{}', b'2 missing sku\n3 invalid delta')
        for status, message in ((0, b'2, 3'), (1, b'12 invalid\n3 invalid'), (1, b'')):
            with self.subTest(status=status, message=message), self.assertRaises(ValueError):
                check_response(case, status, b'{}', message)

    def test_fatal_header(self):
        case = Case('fatal', '', None)
        check_response(case, 2, b'', b'header missing')
        for status, out in ((0, b''), (-9, b''), (2, b'{}')):
            with self.subTest(status=status), self.assertRaises(ValueError):
                check_response(case, status, out, b'')

    def test_modification_and_inconsistent_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            for name, operation in (
                ('modified', 'p.write_bytes(b"")'),
                ('changed', 'flag=p.with_suffix(".flag")\nprint(flag.exists(), file=sys.stderr)\nflag.touch()'),
            ):
                script = ('import sys,pathlib\np=pathlib.Path(sys.argv[1])\n'
                          'print(\'{"A":1,"B":2}\')\n' + operation)
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                    exercise(self.case, [sys.executable, '-c', script], Path(directory) / name, False)
