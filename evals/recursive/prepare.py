"""Prepare the first self-improvement trial without running an agent or changing a checkout."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BASE = "9d7fb1fd9633c12dfb1e0b66705accc6ada02ed0e9c063e184264852d84b68b1"
GOAL = "Apply ArcLoop at method/ to build the product in brief.md end to end."


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def prepare(out):
    # Only the coordinator holds the manifest. A runner mounts workspace/ alone.
    source = git("ls-tree", "-r", "--name-only", BASE, "--", "docs/").decode().splitlines()
    if not source or not all(Path(f).parent == Path("docs") and f.endswith(".md") for f in source):
        raise ValueError("Unexpected baseline workflow layout")
    pinned = {Path(f).name: git("show", f"{BASE}:{f}") for f in source}
    brief = Path(__file__).with_name("brief.md").read_bytes()
    out.mkdir(parents=True, exist_ok=False)
    work = out / "workspace"
    method = work / "method"
    product = work / "product" / "docs"
    method.mkdir(parents=True)
    product.mkdir(parents=True)
    (work / "brief.md").write_bytes(brief)
    for name, data in pinned.items():
        (product / name).write_bytes(data)
        (method / name).write_bytes(data)
        (method / name).chmod(0o444)
    manifest = {
        "baseline": BASE, "goal": GOAL, "mode": "pilot",
        "inputs": {p.relative_to(work).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                   for p in sorted(work.rglob("*")) if p.is_file()},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new trial directory")
    print(prepare(parser.parse_args().output)["goal"])
