"""Re-score a public trial without access to any agent or the host's private ledger."""
import json
from pathlib import Path
import sys

from . import exercises, trial


def blocks(plan, outputs):
    lines = []
    for i, case in enumerate(plan["cases"]):
        for arm in ("baseline", "proposal"):
            response = outputs[f"sample-{i}-{arm}"]
            topic, seed = case["topic"], case["seed"]
            if not exercises.score(topic, seed, response)["valid"]:
                raise ValueError("Invalid check set")
            fields = " / ".join(" ".join(row).replace(",", ", ") for row in response["checks"])
            lines.append(f"`{topic} {seed} {arm} / {fields}`")
    return lines


def score(article):
    parts = article.split("\n\n## Replay the scores\n\n")
    if len(parts) != 2:
        raise ValueError("Missing replay section")
    blocks = parts[1].strip().split("\n\n")
    if len(blocks) % 5:
        raise ValueError("Expected groups of four sets of checks")
    result = _rescore(blocks[1:5])
    result["earlier"] = []
    for i in range(5, len(blocks), 5):
        result["earlier"].append(dict(header=blocks[i], **_rescore(blocks[i+1:i+5])))
    return result


def _rescore(lines):
    if len(lines) != 4:
        raise ValueError("Expected four checks")
    rows, cases = [], []
    for i, line in enumerate(lines):
        header, *checks = line.strip("`").split(" / ")
        topic, seed, arm = header.split()
        if topic not in exercises.TOPICS or not 0 <= int(seed) <= 2**32:
            raise ValueError("Unknown exercise")
        if i % 2 == 0:
            cases.append((topic, int(seed)))
        if cases[-1] != (topic, int(seed)):
            raise ValueError("Unmatched seeds")
        output = {"checks": [c.replace(", ", ",").split() for c in checks]}
        rows.append(dict(topic=topic, method=arm, **exercises.score(topic, int(seed), output)))
    if cases[0][0] == cases[1][0]:
        raise ValueError("Need distinct products")
    return {"experiment": trial.judge(rows), "scores": rows}


if __name__ == "__main__":
    print(json.dumps(score(Path(sys.argv[1]).read_text(encoding="utf8")), indent=2))
