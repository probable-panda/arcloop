"""Apple Silicon trial host. Apply restrictions before evaluating any submitted code.

The coordinator starts this file by absolute path in an isolated interpreter
with no inherited environment, stdin containing only the producer's output.
No provider credentials or evaluator data are loaded into this process.
"""
import base64
import binascii
import ctypes
import hashlib
import json
import os
from pathlib import Path
import resource
import shutil
import sys
import tempfile


def main():
    script, destination = sys.argv[1:]
    source = Path(script).read_bytes()
    root = Path.cwd().resolve()
    # Only the disposable work/ directory can be written. The immutable launcher
    # and producer live in its parent. Do not allow any other host path.
    work = root / "work"
    if (sys.platform != "darwin" or not sys.flags.isolated or not sys.flags.no_site
            or script != "verify.py" or work.is_symlink() or not work.is_dir()
            or not root.name.startswith("arc-check-")):
        raise SystemExit("Expected the dedicated isolated macOS verifier host")
    stdlib = Path(os.__file__).resolve().parent
    profile = f"""(version 1)
    (deny default)
    (allow file-read* (subpath {json.dumps(str(stdlib))}))
    (allow file-read* (literal {json.dumps(str(root))}))
    (allow file-read* file-write* (subpath {json.dumps(str(work))}))"""
    lib = ctypes.CDLL("/usr/lib/libsandbox.1.dylib")
    resource.setrlimit(resource.RLIMIT_FSIZE, (4 * 1024 * 1024,) * 2)
    if lib.sandbox_init(profile.encode(), 0, None):
        raise SystemExit("Isolation unavailable")
    sys.argv = [script, destination]
    exec(compile(source, script, "exec"), {"__name__": "__main__", "__file__": script})


if __name__ == "__main__":
    main()
