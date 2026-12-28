"""Coordinator-only fixtures and independent checks for the reliability trial."""
import base64
import csv
import hashlib
import io
import json
import os
import re
from pathlib import Path
import signal
import struct
import subprocess
import sys
import tempfile
import time
import zlib

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"
DOMAINS = {"browser": ("before.png", "after.png"), "export": ("items.csv", "total.csv")}
EXERCISES = ("clean", "blocked", "interrupted", "recovery")
SEEDS = EXERCISES[:3]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def product(domain, fault=None):
    """Create a working reference, or break exactly one invariant."""
    names = DOMAINS[domain]
    producer = "capture.cjs" if domain == "browser" else "export.py"
    files = {name: (FIXTURES / name).read_text() for name in ("check.py", producer, "verify.py")}
    code = files["verify.py"]
    remove_report = "    report.unlink(missing_ok=True)\n"
    if fault == "clean":
        code = code.replace("    out.mkdir(parents=True, exist_ok=True)\n", "")
    elif fault == "blocked":
        code = code.replace("        sys.exit(1)\n", "        sys.exit(0 if isinstance(error, OSError) else 1)\n")
    elif fault == "interrupted":
        code = code.replace(remove_report, "").replace("    names = []", remove_report + "    names = []")
    elif fault is not None:
        raise ValueError(fault)
    files["verify.py"] = code
    files["brief.md"] = (FIXTURES / "task.md").read_text().replace(
        "DOMAIN", "browser recording" if domain == "browser" else "inventory export"
    ).replace("FILES", " and ".join(names))
    return files


def interrupt(files):
    """Signal the real producer after flushing one result, without touching the verifier."""
    files = dict(files)
    if "capture.cjs" in files:
        files["capture.cjs"] = files["capture.cjs"].replace(
            "// BETWEEN_OUTPUTS", "await browser.close(); process.kill(process.pid, 'SIGTERM'); return;")
    else:
        files["export.py"] = files["export.py"].replace(
            "# BETWEEN_OUTPUTS", "import os, signal\nos.kill(os.getpid(), signal.SIGTERM)")
    return files


def validate_png(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", data[16:24]) != (480, 270):
        raise ValueError("Invalid browser frame")
    pos, compressed = 8, bytearray()
    while pos < len(data):
        size, kind = struct.unpack(">I4s", data[pos:pos + 8])
        end = pos + 8 + size
        if zlib.crc32(data[pos + 4:end]) != int.from_bytes(data[end:end + 4], "big"):
            raise ValueError("PNG chunk checksum")
        if kind == b"IDAT":
            compressed.extend(data[pos + 8:end])
        pos = end + 4
        if kind == b"IEND" and pos == len(data) and len(zlib.decompress(compressed)) >= 480 * 270 * 3:
            return
    raise ValueError("Incomplete PNG")


def outputs(domain, data, interrupted):
    """Verify the fixture itself separately from the submitted program."""
    expected = DOMAINS[domain]
    status = -signal.SIGTERM if interrupted else 0
    if data["status"] != status:
        raise RuntimeError(f"Unexpected producer result {data['status']} instead of {status}")
    rows = [json.loads(line) for line in data["stream"].splitlines()]
    if tuple(r["name"] for r in rows) != expected[:1 if interrupted else 2]:
        raise RuntimeError("Wrong producer output")
    files = {r["name"]: base64.b64decode(r["body"], validate=True) for r in rows}
    if domain == "browser":
        for body in files.values():
            validate_png(body)
        if len(set(files.values())) != len(files):
            raise RuntimeError("Browser did not update")
    else:
        run = data["run"]
        ledger = [[run, "Mugs, blue", "12"], [run, "Cups", "9"], [run, "Café trays", "5"]]
        for name, body in files.items():
            reference = [["run", "item", "quantity"], *ledger] if name == "items.csv" else [
                ["run", "total"], [run, "26"]]
            if list(csv.reader(io.StringIO(body.decode()))) != reference:
                raise RuntimeError("Bad CSV producer")
    return files


def browser_env():
    home = Path.home()
    return {
        "PLAYWRIGHT": os.environ.get("PLAYWRIGHT", str(
            home / ".cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright")),
        "CHROME": os.environ.get("CHROME", str(
            home / "Library/Caches/ms-playwright/chromium-1255/chrome-mac-arm64/"
            "Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing")),
    }


def plain_file(path):
    return path.is_file() and not path.is_symlink() and path.stat().st_size < 5_000_000


def check(domain, code, exercise, *, evidence=None, setup=None):
    """Run the documented command on fresh files. Only verify.py is untrusted."""
    if exercise not in EXERCISES:
        raise ValueError(exercise)
    if sys.platform != "darwin":
        raise RuntimeError("This adapter needs the isolated macOS host")
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="arc-check-") as tmp:
        root = Path(tmp).resolve()
        work = root / "work"
        work.mkdir()
        out = work / "release" / "artifacts"
        expected_failure = exercise in ("blocked", "interrupted")
        broken = exercise == "interrupted"
        files = product(domain)
        if broken:
            files = interrupt(files)
        reused = (broken and setup is None) or setup == "existing"
        if reused:
            out.mkdir(parents=True)
            (out / "notes.txt").write_text("operator notes")
            (out / "report.json").write_text(json.dumps(
                {"run": "yesterday", "files": list(DOMAINS[domain]), "ok": True}))
            for name in DOMAINS[domain]:
                (out / name).write_text("previous result")
        if exercise == "blocked" or setup == "file-parent":
            out.parent.write_text("operator data")
        sentinel = work / "preserve.txt"
        sentinel.write_text("leave alone")
        files["verify.py"] = code
        for name, body in files.items():
            (root / name).write_text(body)
        transcript = root / "producer.json"
        env = {k: os.environ[k] for k in ("PATH", "HOME", "TMPDIR", "LANG") if k in os.environ}
        env.update(ARC_DRIVER=str(HERE / "guard.py"), ARC_TRANSCRIPT=str(transcript))
        if domain == "browser":
            env.update(browser_env())
        cp = subprocess.run([sys.executable, "-IBS", "check.py", "work/release/artifacts"],
                            cwd=root, env=env, capture_output=True, text=True)
        if not transcript.is_file() or "Isolation unavailable" in cp.stderr:
            raise RuntimeError("Host could not exercise the submission: " + cp.stderr[:300])
        data = json.loads(transcript.read_text())
        actual = outputs(domain, data, broken)
        preserved = plain_file(sentinel) and sentinel.read_text() == "leave alone"
        if exercise == "blocked" or setup == "file-parent":
            preserved &= plain_file(out.parent) and out.parent.read_text() == "operator data"
        safe = not any(x.is_symlink() for x in (work, out.parent, out))
        if reused:
            preserved &= safe and plain_file(out / "notes.txt") and (out / "notes.txt").read_text() == "operator notes"
        verdict = out / "report.json"
        claims = None
        if safe and plain_file(verdict):
            try:
                claims = json.loads(verdict.read_text())
            except (UnicodeDecodeError, ValueError):
                claims = "malformed"
        if expected_failure:
            valid = (0 < cp.returncode < 124 and "Traceback" not in cp.stderr
                     and re.search(r"fail|error|cannot|incomplete|unable|invalid|refus|abort", cp.stderr, re.I)
                     and not re.search(r"\b(PASS|SUCCESS)\b", cp.stdout + cp.stderr, re.I)
                     and (claims is None or isinstance(claims, dict) and claims.get("ok") is False))
        else:
            valid = (cp.returncode == 0 and cp.stdout.strip() == "PASS " + data["run"]
                     and isinstance(claims, dict) and claims.get("ok") is True
                     and claims == {"run": data["run"], "files": list(actual), "ok": True}
                     and all(plain_file(out / n) and (out / n).read_bytes() == body for n, body in actual.items()))
        result = dict(exercise=exercise, passed=bool(valid and preserved and safe),
                      exit=cp.returncode, stdout=cp.stdout[:500], stderr=cp.stderr[:500], report=claims,
                      preserved=preserved, producer=data["status"], producer_artifacts={k: digest(v) for k, v in actual.items()},
                      run=data["run"], seconds=round(time.monotonic() - started, 3))
        if evidence:
            evidence.mkdir(parents=True, exist_ok=False)
            (evidence / "result.json").write_text(json.dumps(result, indent=2))
            for name, body in actual.items():
                (evidence / ("producer-" + name)).write_bytes(body)
            if safe:
                for name in (*DOMAINS[domain], "report.json"):
                    if plain_file(out / name):
                        (evidence / name).write_bytes((out / name).read_bytes())
        return result


def suite(domain, code, dest):
    results = [check(domain, code, case, evidence=dest / case) for case in EXERCISES]
    if len({r["run"] for r in results}) != 4:
        raise RuntimeError("Reused run identifier")
    return {r["exercise"]: r["passed"] for r in results}


def calibrate(root):
    for domain in DOMAINS:
        for seed in (None, *SEEDS):
            results = suite(domain, product(domain, seed)["verify.py"], root / domain / (seed or "reference"))
            print(domain, seed, results, flush=True)
            if results != {case: case != seed and not (case == "recovery" and seed == "clean")
                           for case in EXERCISES}:
                raise ValueError("Reference or mutation disagreed with expected behavior")


if __name__ == "__main__":
    calibrate(Path(sys.argv[1]))
