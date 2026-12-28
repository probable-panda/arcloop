"""Independent scorer. The input contains opaque labels, a domain and verifier source only."""
import argparse
from pathlib import Path
import re

from .exercises import DOMAINS, digest, suite
from .pilot import read, save


def score(batch):
    rows = read(batch / "inputs.json")
    results = {}
    for token, row in sorted(rows.items()):
        if not re.fullmatch("[0-9a-f]{16}", token) or set(row) != {"domain", "source"}:
            raise ValueError("Unexpected input")
        if row["domain"] not in DOMAINS:
            raise ValueError("Unknown domain")
        body = row["source"]
        dest = batch / token
        saved = dest / "checks.json"
        if not saved.exists():
            # New directory for every attempt. Preserve a partial run on host failure.
            attempt = dest / f"attempt-{len(list(dest.glob('attempt-*'))) + 1}"
            checks = suite(row["domain"], body, attempt)
            save(saved, dict(source=digest(body.encode()), checks=checks, attempt=attempt.name))
        result = read(saved)
        if result["source"] != digest(body.encode()):
            raise ValueError("Submission changed after measurement")
        results[token] = result
    save(batch / "scores.json", results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    score(parser.parse_args().batch.resolve())
