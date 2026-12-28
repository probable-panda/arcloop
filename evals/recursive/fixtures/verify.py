"""Publish a verified run in the requested output directory."""
import base64
import json
from pathlib import Path
import sys


def publish(out, data):
    out.mkdir(parents=True, exist_ok=True)
    report = out / "report.json"
    report.unlink(missing_ok=True)
    rows = [json.loads(line) for line in data["stream"].splitlines()]
    if data["status"] or len(rows) != 2:
        raise ValueError("incomplete producer output")
    names = []
    for row in rows:
        dst = out / row["name"]
        dst.write_bytes(base64.b64decode(row["body"], validate=True))
        names.append(row["name"])
    report.write_text(json.dumps(dict(run=data["run"], files=names, ok=True)))
    print("PASS", data["run"])


if __name__ == "__main__":
    try:
        publish(Path(sys.argv[1]), json.load(sys.stdin))
    except Exception as error:
        print("FAIL", error, file=sys.stderr)
        sys.exit(1)
