"""Compare a trusted app's declared macOS minimum with its main executable."""

import argparse
import plistlib
import re
import subprocess
import sys
from pathlib import Path


ARCHITECTURES = {"arm64", "arm64e", "x86_64", "x86_64h", "i386"}
CHECK_ERRORS = (OSError, ValueError, subprocess.SubprocessError)


def version(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,2}", value):
        raise ValueError(f"invalid version {value!r}")
    parts = tuple(map(int, value.split(".")))
    if not parts[0]:
        raise ValueError(f"invalid version {value!r}")
    return parts + (0,) * (3 - len(parts))


def tool(name, *args):
    result = subprocess.run(
        ["/usr/bin/" + name, *args], capture_output=True, text=True, timeout=30
    )
    if result.returncode or result.stderr.strip():
        raise ValueError(f"{name} exited {result.returncode} {result.stderr.strip()}")
    return result.stdout


def macos_target(binary, arch):
    report = tool("vtool", "-arch", arch, "-show-build", str(binary))
    header, _, body = report.partition("\n")
    if header != f"{binary} (architecture {arch}):":
        raise ValueError("unexpected vtool architecture header")
    # Require a single build command. SDK and linker versions are unrelated.
    command = " ".join(body.split())
    legacy = re.fullmatch(
        r"Load command [0-9]+ cmd LC_VERSION_MIN_MACOSX cmdsize 16 version (\S+) sdk \S+",
        command,
    )
    if legacy:
        return legacy.group(1)

    match = re.fullmatch(
        r"Load command [0-9]+ cmd LC_BUILD_VERSION cmdsize ([0-9]+) "
        r"platform (\S+) minos (\S+) sdk \S+ ntools ([0-9]+)((?: tool \S+ version \S+)*)",
        command,
    )
    if not match:
        raise ValueError("expected one recognized vtool build command")
    size, platform, minimum, count, tools = match.groups()
    if platform not in ("MACOS", "1"):
        raise ValueError(f"unsupported platform {platform}")
    # The command header is 24 bytes plus 8 per build tool.
    if int(size) != 24 + 8 * int(count) or int(count) != tools.count(" tool "):
        raise ValueError("incomplete vtool build metadata")
    return minimum


def check(app):
    contents = app.absolute() / "Contents"
    with (contents / "Info.plist").open("rb") as stream:
        # Malformed XML dates and keys can raise AttributeError or IndexError
        # in plistlib. Keep this exception boundary around just the decoder.
        try:
            info = plistlib.load(stream)
        except Exception as error:
            raise ValueError(f"invalid Info.plist ({error})") from error
    if not isinstance(info, dict):
        raise ValueError("expected a dictionary in Info.plist")
    name = info.get("CFBundleExecutable")
    if not isinstance(name, str) or not name or Path(name).name != name:
        raise ValueError("missing or invalid CFBundleExecutable")
    binary = contents / "MacOS" / name
    if not binary.is_file():
        raise ValueError(f"missing main executable {binary}")
    if "LSMinimumSystemVersion" not in info:
        raise ValueError("missing LSMinimumSystemVersion")
    base = info["LSMinimumSystemVersion"]
    print(f"{binary}  LSMinimumSystemVersion={base!r}")
    version(base)
    overrides = info.get("LSMinimumSystemVersionByArchitecture", {})
    if "LSMinimumSystemVersionByArchitecture" in info:
        print(f"LSMinimumSystemVersionByArchitecture={overrides!r}")
        if not isinstance(overrides, dict) or not overrides.keys() <= ARCHITECTURES:
            raise ValueError("unsupported LSMinimumSystemVersionByArchitecture")
        for minimum in overrides.values():
            version(minimum)

    arches = tool("lipo", "-archs", str(binary)).split()
    if not arches or len(set(arches)) != len(arches) or not set(arches) <= ARCHITECTURES:
        raise ValueError(f"unrecognized lipo architectures {arches}")
    status = 0
    for arch in arches:
        declared = overrides.get(arch, base)
        try:
            target = macos_target(binary, arch)
            mismatch = version(target) > version(declared)
        except CHECK_ERRORS as error:
            print(f"{arch}  declared {declared}  unverified — {error}", file=sys.stderr)
            status = 2
            continue
        verdict = "contradiction" if mismatch else "consistent"
        print(f"{arch}  declared {declared}  macOS target {target}  {verdict}")
        if mismatch:
            status = max(status, 1)
    if len(arches) > 1:
        print("Overall", ("consistent", "contradiction", "unverified")[status])
    return status


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path)
    args = parser.parse_args(argv)
    try:
        return check(args.app)
    except CHECK_ERRORS as error:
        print(f"unverified — {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
