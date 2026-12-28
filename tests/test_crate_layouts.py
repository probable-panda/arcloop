"""Replay the evaluator's witness paths against the original boards in the brief."""
from pathlib import Path
import re
import unittest


EVALS = Path(__file__).resolve().parents[1] / 'evals'
DIRECTIONS = {'u': (0, -1), 'd': (0, 1), 'l': (-1, 0), 'r': (1, 0)}


class CrateLayoutTests(unittest.TestCase):
    def test_solutions(self):
        brief = (EVALS / 'suite/games/04-sokoban.md').read_text(encoding='utf-8')
        checks = (EVALS / 'sokoban/README.md').read_text(encoding='utf-8')
        boards = re.findall(r'```text\n([#@$.-]+(?:\n[#@$.-]+)*)\n```', brief)
        traces = re.findall(r'\| `([udlrUDLR]+)` \| (\d+) \| (\d+) \|', checks)
        self.assertEqual((len(boards), len(traces)), (3, 3))
        for number, (board, trace) in enumerate(zip(boards, traces), 1):
            with self.subTest(puzzle=number):
                rows = board.splitlines()
                self.assertTrue(all(len(row) == len(rows[0]) for row in rows))
                self.assertTrue(all(row[0] == row[-1] == '#' for row in rows))
                self.assertEqual(set(rows[0] + rows[-1]), {'#'})
                cells = {(x, y): c for y, row in enumerate(rows)
                         for x, c in enumerate(row) if c != '#'}
                player, = [p for p, c in cells.items() if c == '@']
                crates = {p for p, c in cells.items() if c == '$'}
                targets = {p for p, c in cells.items() if c == '.'}
                self.assertEqual((len(crates), len(targets)), (number, number))
                path, steps, pushes = trace
                self.assertEqual(len(path), int(steps))
                self.assertEqual(sum(c.isupper() for c in path), int(pushes))
                for action in path:
                    self.assertNotEqual(crates, targets)
                    dx, dy = DIRECTIONS[action.lower()]
                    player = player[0] + dx, player[1] + dy
                    self.assertIn(player, cells)
                    self.assertEqual(player in crates, action.isupper())
                    if player in crates:
                        beyond = player[0] + dx, player[1] + dy
                        self.assertIn(beyond, cells)
                        self.assertNotIn(beyond, crates)
                        crates.remove(player)
                        crates.add(beyond)
                self.assertEqual(crates, targets)
