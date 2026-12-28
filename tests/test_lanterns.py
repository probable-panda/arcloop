"""Replay two real captures from the same assisted test on macOS."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(sys.platform == "darwin" and shutil.which("swiftc"),
                     "The capture check needs Swift and AppKit")
class LanternsTest(unittest.TestCase):
    def test_assisted_last_target(self):
        with tempfile.TemporaryDirectory() as scratch:
            check = Path(scratch) / "lanterns"
            subprocess.run(["swiftc", "-module-cache-path", Path(scratch) / "cache",
                            ROOT / "evals/breakout/lanterns.swift", "-o", check], check=True)
            for name, status, count in [("early", 1, 24), ("settled", 0, 1)]:
                with self.subTest(name=name):
                    image = ROOT / "journal/assets" / f"lanternfall-{name}.png"
                    result = subprocess.run([check, image], text=True, capture_output=True)
                    self.assertEqual(result.returncode, status, result.stderr)
                    self.assertTrue(result.stdout.startswith(f"{count} lit."), result.stdout)
                    if status == 0:
                        self.assertTrue(result.stdout.strip().endswith("[5]"))
            for args in [[], [Path(__file__)], [Path(scratch) / "missing.png"]]:
                with self.subTest(args=args):
                    result = subprocess.run([check, *args], capture_output=True)
                    self.assertEqual(result.returncode, 2, result.stderr)
