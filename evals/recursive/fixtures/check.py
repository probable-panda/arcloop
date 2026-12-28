"""Run the supplied producer, then ask the product verifier to publish its output."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import uuid


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 check.py OUTPUT")
    run = uuid.uuid4().hex
    if Path("capture.cjs").exists():
        producer = ["node", "capture.cjs", run]
    else:
        producer = [sys.executable, "-IBS", "export.py", run]
    process = subprocess.run(producer, stdout=subprocess.PIPE)
    payload = json.dumps(dict(run=run, status=process.returncode,
                              stream=process.stdout.decode()))
    # Optional private transcript for a host. The verifier receives only its input.
    if "ARC_TRANSCRIPT" in os.environ:
        Path(os.environ["ARC_TRANSCRIPT"]).write_text(payload)
    launcher = [sys.executable, "-IBS"]
    if "ARC_DRIVER" in os.environ:
        launcher.append(os.environ["ARC_DRIVER"])
    # Bound the disposable verifier, independently of agent or review duration.
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            result = subprocess.run(launcher + ["verify.py", sys.argv[1]], input=payload,
                                    text=True, env={}, stdout=out, stderr=err, timeout=30)
        except subprocess.TimeoutExpired:
            print("Verifier timed out", file=sys.stderr)
            return 124
        if result.returncode < 0 or max(out.tell(), err.tell()) > 65536:
            print("Verifier exceeded output limits or terminated by signal", file=sys.stderr)
            return 125
        for stream, target in ((out, sys.stdout), (err, sys.stderr)):
            stream.seek(0)
            target.buffer.write(stream.read())
        return result.returncode


if __name__ == "__main__":
    sys.exit(main())
