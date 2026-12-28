"""Render a bounded public record. No raw logs, prompts, paths or reviewer text."""
import json
import subprocess
import tempfile
import time
from pathlib import Path
from urllib import request, error
from xml.etree import ElementTree

from journal import build, start
from . import replay
from .exercises import TOPICS

LABELS = {"codex": "Codex (version unknown)", "claude": "Claude (version unknown)",
          "gemini": "Gemini 4 Neon High"}
TOPIC_NAMES = {"platformer": "Platformer", "publish": "Recording publisher",
               "inventory": "Inventory", "reservations": "Room reservations"}
STEPS = {"design": "brief refinement", "implementation": "implementation",
         "evidence": "evaluation"}
TITLES = {"adopt": "A practice earned its place", "defer": "We kept the current method",
          "reject": "The new advice missed a regression", "rollback": "We restored the prior method",
          "hold": "A promising result awaits adoption"}


def article(cycle, result, recent, plan, outputs):
    outcome = result["decision"]
    stamp = result["when"]
    suffix = "-restored" if outcome == "rollback" else ""
    slug = "loop-" + cycle["id"] + suffix
    names = [TOPIC_NAMES[t] for t in cycle["topics"]]
    title = TITLES[outcome] + " · " + " + ".join(names)
    step = STEPS[result["change"]["slot"]]
    a, b, x, y = result["rows"]
    if all(r["caught"] == r["faults"] and r["accepted"] == r["controls"] for r in result["rows"]):
        summary = (f"Both workflows caught all {a['faults'] + x['faults']} planted faults. "
                   f"The extra guidance on {step} had no room to improve the score.")
    elif outcome == "rollback":
        summary = "The proposal passed both exercises, but the public release failed verification."
    else:
        summary = (f"We tried a change to {step}. The original and proposed workflows caught "
                   f"{a['caught']} and {b['caught']} faults on {names[0]}, "
                   f"then {x['caught']} and {y['caught']} on {names[1]}.")
    meta = dict(title=title, summary=summary, project=["ArcLoop", "Workflow trials", *names],
                game=None, published=stamp, cover="loop.svg", alt="The ArcLoop mark",
                workflow=cycle["base"][:10], models=[LABELS[p] for p in result["providers"]])
    paragraphs = [json.dumps(meta, indent=2, ensure_ascii=False)]
    if outcome == "rollback":
        paragraphs.append("A release check failed after adoption. We restored the previous instructions "
                          "in a new commit and set the proposal aside. The earlier result remains in the record.")
    else:
        paragraphs += [f"Four fresh {LABELS[result['builder']]} sessions wrote checks for saved results. Each task ran "
                       "once with the existing workflow and once with this proposed practice.",
                       "> " + result["change"]["advice"]]
        if recent:
            counts = [sum(e["decision"] == d for e in recent) for d in ("defer", "reject", "veto")]
            paragraphs.append(f"Since the last dispatch we deferred {counts[0]} other changes, "
                              f"rejected {counts[1]} regressions and withheld {counts[2]} trials "
                              "that lacked sufficient evidence or approval.")
            for event in recent:
                if "delta" in event:
                    d, e = event["delta"]
                    paragraphs.append(f"Trial {event['id']} ({event['decision']}) changed the number "
                                      f"of faults caught by {d:+d} and {e:+d} across its two tasks.")
    for i, topic in enumerate(cycle["topics"]):
        a, b = result["rows"][2*i:2*i+2]
        paragraphs += ["## " + TOPICS[topic],
                       f"The original caught {a['caught']} of {a['faults']} planted faults. "
                       f"The proposal caught {b['caught']}. On {a['controls']} valid examples "
                       f"the original accepted {a['accepted']} and the proposal accepted {b['accepted']}."]
    paragraphs += ["## What counts as progress",
                   "To adopt a change we require more faults caught on each task, every candidate "
                   "check correct on both tasks and independent review. A tie keeps the current workflow. "
                   "These are small exercises based on the briefs. They measure verification decisions. "
                   "They cannot tell us how a full product build would turn out.",
                   f"Next we’ll test a different pairing. One question is whether the result carries over "
                   f"when we change which records are repeated or rearranged. Trial {cycle['id']}, "
                   f"evidence reference {result['digest'][:12]}."]
    path = "journal/posts/" + slug + ".md"
    paragraphs += ["## Replay the scores",
                   f"Save this post from the repository. At revision `{cycle['runtime'][:12]}`, "
                   "run `python3 -m orchestrator.replay` with the saved Markdown file as its argument. "
                   "The rows give each exercise, seed, workflow and validated comparisons.",
                   *replay.blocks(plan, outputs)]
    earlier = [e for e in recent if "blocks" in e]
    for e in earlier:
        paragraphs += [f"Trial {e['id']} at `{e['base']}` ({e['decision']}). {e['advice']}", *e["blocks"]]
    text = "\n\n".join(paragraphs) + "\n"
    verified = replay.score(text)
    if (verified["scores"] != result["rows"] or
            [e["experiment"] for e in verified["earlier"]] != [e["decision"] for e in earlier]):
        raise ValueError("Cannot replay public result")
    return {path: text}


def render(docs, post):
    """Check the actual public consumer on a fresh tree, using only installed code."""
    expected = {"docs/" + name for name in start.PAGES}
    if set(docs) != expected or len(post) != 1:
        raise ValueError("Unexpected portable workflow or post count")
    name, text = next(iter(post.items()))
    with tempfile.TemporaryDirectory(prefix="arc-preview-") as tmp:
        root = Path(tmp).resolve()
        (root / "docs").mkdir()
        for file, content in docs.items():
            (root / file).write_text(content, encoding="utf8")
        path = root / Path(name).name
        path.write_text(text, encoding="utf8")
        old = start.ROOT
        try:
            start.ROOT = root
            workflow = start.workflow()
        finally:
            start.ROOT = old
        entry = build.read_post(path)
        page = build.article(entry)
        if entry["title"] not in page or any(value not in workflow for value in docs.values()):
            raise ValueError("Missing article or instructions")
        return {entry["slug"] + "/": page.encode(), "start/workflow.txt": workflow.encode()}


def live(commit, pages):
    """Distinguish a failed Pages job from pending deployment or a network outage."""
    for i in range(7):
        if i:
            time.sleep(10)
        try:
            status = _probe(commit, pages)
        except error.HTTPError as exc:
            if exc.code in (404, 410):
                return "different"
            raise
        except ElementTree.ParseError:
            return "different"
        if status != "pending":
            return status
    return "pending"


def _probe(commit, pages):
    status = subprocess.run(["gh", "run", "list", "-R", "probable-panda/arcloop",
                             "--workflow", "journal.yml", "--commit", commit, "--limit", "1",
                             "--json", "headSha,conclusion,status"], capture_output=True,
                            text=True, timeout=60, check=True)
    rows = json.loads(status.stdout)
    if not rows or rows[0]["headSha"] != commit or rows[0]["status"] != "completed":
        return "pending"
    if rows[0]["conclusion"] != "success":
        return "failed"
    for path, data in pages.items():
        with request.urlopen(build.SITE + path + "?rev=" + commit, timeout=30) as response:
            if data != response.read(len(data) + 1):
                return "different"
    with request.urlopen(build.SITE + "feed.xml?rev=" + commit, timeout=30) as response:
        links = {item.text for item in ElementTree.parse(response).findall("channel/item/link")}
    return "pass" if build.SITE + next(iter(pages)) in links else "different"
