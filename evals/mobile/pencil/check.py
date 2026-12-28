"""Compile reviewed iOS contact dispatch on a Mac, without sending OS events."""
from pathlib import Path
import hashlib, subprocess, sys, tempfile

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 check.py PATH_TO_REVIEWED_SOURCE_DIRECTORY")
here = Path(__file__).resolve().parent
root = Path(sys.argv[1]).resolve(strict=True)
pins = {
    "Input.swift": "7920cd6b11be961bf423d9100b0436be66157c4a4788b1b2a2d6908544ae3994",
    "Studio.swift": "600978141be569dc50d87bc1c09589154c80ff504602cc97f24c1a218e1fa219",
    "Book.swift": "882a3988551807278e945675a57cf34d2765d1088f0444e26537726036df72a8",
}
sources = {}
for name, expected in pins.items():
    path = root / name
    data = path.read_bytes()
    if path.is_symlink() or hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit(f"Unreviewed revision of {name}. Inspect the changed source before repinning.")
    sources[name] = data

# Preserve the import, camera, representable and all four event methods byte for byte.
common, ios = sources.pop("Input.swift").split(b"#if os(iOS)\n", 1)
dispatch, _ = ios.split(b"#else\n", 1)
print("iOS branch SHA-256", hashlib.sha256(dispatch).hexdigest(), flush=True)
if dispatch.count(b".pencil") != 1:
    raise SystemExit("Recheck the negative control against this revision.")

with tempfile.TemporaryDirectory(prefix="contact-") as tmp:
    work = Path(tmp)
    for name, data in sources.items():
        (work/name).write_bytes(data)
    def build_and_run(body, label):
        (work/"Dispatch.swift").write_bytes(common + body)
        (work/label).mkdir()
        subprocess.run(["swiftc","-module-cache-path",work/"modules",work/"Dispatch.swift",
                        work/"Studio.swift",work/"Book.swift",here/"Contacts.swift",
                        "-o",work/"check"],check=True,cwd=work)
        return subprocess.run([work/"check",work/label],capture_output=True,text=True,cwd=work)
    result = build_and_run(dispatch, "original")
    print(result.stdout,end="")
    if result.returncode:
        raise SystemExit(result.stderr or "Original branch failed.")
    broken = build_and_run(dispatch.replace(b".pencil", b".direct"), "mutant")
    if broken.returncode != 1 or "FAIL single direct contact" not in broken.stdout:
        raise SystemExit("Negative control did not fail at the expected assertion.")
    print("PASS negative control rejected a temporary copy routing direct touch to ink")
