"""Portable CLI checks. Only Apple's command line tools are simulated."""

import contextlib
import io
import plistlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evals.macos import check


BUILD = """Load command 9
      cmd LC_BUILD_VERSION
  cmdsize 32
 platform MACOS
    minos 13.10
      sdk 26.0
   ntools 1
     tool LD
  version 1115.2
"""
LEGACY = """Load command 2
      cmd LC_VERSION_MIN_MACOSX
  cmdsize 16
  version 10.9
      sdk 15.0
"""


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.app = Path(directory.name).absolute() / "Space Game.app"
        self.binary = self.app / "Contents" / "MacOS" / "Actual Program"
        self.binary.parent.mkdir(parents=True)
        self.binary.write_bytes(b"inert fixture")
        self.plist = self.app / "Contents" / "Info.plist"
        self.info = {"CFBundleExecutable": self.binary.name, "LSMinimumSystemVersion": "13.2"}
        self.save()
        self.arches = "arm64"
        self.reports = {"arm64": BUILD, "x86_64": LEGACY}

    def save(self):
        self.plist.write_bytes(plistlib.dumps(self.info, fmt=plistlib.FMT_BINARY))

    def simulate(self, args, **options):
        self.assertFalse(options.get("shell"))
        if args[0] == "/usr/bin/lipo":
            self.assertEqual(args, ["/usr/bin/lipo", "-archs", str(self.binary)])
            report = self.arches
        else:
            arch = args[2]
            self.assertEqual(args, ["/usr/bin/vtool", "-arch", arch, "-show-build", str(self.binary)])
            report = f"{self.binary} (architecture {arch}):\n" + self.reports[arch]
        return subprocess.CompletedProcess(args, 0, report, "")

    def invoke(self, expected, action=None):
        output = io.StringIO()
        with patch.object(subprocess, "run", side_effect=action or self.simulate):
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                code = check.main([str(self.app)])
        text = output.getvalue()
        self.assertEqual(code, expected, text)
        if expected == 2:
            self.assertIn("unverified", text)
        return text

    def test_universal_comparison_and_recovery(self):
        self.arches = "x86_64 arm64\n"
        result = self.invoke(1)
        self.assertIn("x86_64  declared 13.2  macOS target 10.9  consistent", result)
        self.assertIn("arm64  declared 13.2  macOS target 13.10  contradiction", result)
        self.info["LSMinimumSystemVersionByArchitecture"] = {"arm64": "13.10.0"}
        self.save()
        result = self.invoke(0)
        self.assertIn("LSMinimumSystemVersionByArchitecture", result)
        self.assertIn("arm64  declared 13.10.0", result)
        self.assertIn("x86_64  declared 13.2", result)

    def test_patch_and_older_target(self):
        self.info["LSMinimumSystemVersion"] = "13.10"
        self.save()
        self.reports["arm64"] = BUILD.replace("13.10", "13.10.1")
        self.invoke(1)
        self.reports["arm64"] = BUILD.replace("13.10", "13.9")
        self.invoke(0)

    def test_bad_info_or_missing_binary(self):
        for key, value in [
            ("LSMinimumSystemVersion", "13.x"), ("LSMinimumSystemVersion", 14),
            ("LSMinimumSystemVersionByArchitecture", []),
            ("LSMinimumSystemVersionByArchitecture", {"arm64": "13."}),
            ("CFBundleExecutable", "../outside"), ("CFBundleExecutable", "Missing"),
        ]:
            with self.subTest(key=key, value=value):
                with patch.dict(self.info, {key: value}):
                    self.save()
                    self.invoke(2)
        del self.info["LSMinimumSystemVersion"]
        self.save()
        self.assertIn("LSMinimumSystemVersion", self.invoke(2))
        self.plist.write_bytes(b"not a plist")
        self.invoke(2)
        self.plist.write_bytes(b"<plist><dict><key>a</key><date>bad</date></dict></plist>")
        self.invoke(2)
        self.plist.unlink()
        self.invoke(2)

    def test_unrecognized_or_partial_results(self):
        for archs in ("", "arm64 arm64", "arm64 unknown"):
            self.arches = archs
            self.invoke(2)
        self.arches = "arm64"
        self.info["LSMinimumSystemVersion"] = "14"
        self.save()
        for report in (
            "", "minos 13.10", BUILD + LEGACY, BUILD.replace("MACOS", "IOS"),
            BUILD.replace("13.10", "??"), BUILD.replace("cmdsize 32", "cmdsize 0"),
            BUILD.replace("ntools 1", "ntools 2"), LEGACY.replace("MACOSX", "IPHONEOS"),
        ):
            with self.subTest(report=report):
                self.reports["arm64"] = report
                self.invoke(2)

    def test_incomplete_check_retains_known_contradiction(self):
        self.arches = "x86_64 arm64"
        self.reports["x86_64"] = ""
        result = self.invoke(2)
        self.assertIn("x86_64", result)
        self.assertIn("contradiction", result)

    def test_tool_failure(self):
        self.invoke(2, FileNotFoundError("missing lipo"))
        result = self.invoke(2, [subprocess.CompletedProcess([], 0, "arm64", ""),
                                 subprocess.CompletedProcess([], 1, "", "bad binary")])
        self.assertIn("bad binary", result)
