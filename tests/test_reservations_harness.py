import unittest
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import Mock

from evals.reservations.check import Trial, booking


class ReservationHarnessTests(unittest.TestCase):
    def setUp(self):
        self.trial = Trial(Path('.'), Path('.'), Path('.'))
        self.request = booking('request-a')
        self.row = dict(self.request, id='booking-1')

    def test_identity_and_retry_status(self):
        for expected in (200, 201):
            self.assertEqual(Trial.identifier((expected, self.row), expected), self.row['id'])
        for actual in ((200, self.row), (201, {'id': ''}), (201, {'id': 'a/b'})):
            with self.subTest(actual=actual), self.assertRaises(ValueError):
                Trial.identifier(actual)

    def test_no_lost_duplicate_or_changed_row(self):
        expected = {'booking-1': self.request}
        self.trial.request = Mock(return_value=(200, [self.row]))
        self.trial.listing(expected)
        for rows in ([], [self.row, self.row], [dict(self.row, id='booking-2')],
                     [dict(self.row, room='Changed')]):
            self.trial.request.return_value = (200, rows)
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                self.trial.listing(expected)

    def test_overlapping_winners_fail(self):
        self.trial.server = Mock(return_value=nullcontext())
        self.trial.request = Mock(side_effect=[(200, []), (400, 'invalid'), (400, 'invalid'), (200, [])])
        self.trial.race = Mock(return_value=[(201, self.row), (201, dict(self.row, id='second'))])
        with self.assertRaisesRegex(ValueError, 'one winner'):
            self.trial.check()
