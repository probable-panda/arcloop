"""Render a bounded public record. No raw logs, prompts, paths or reviewer text."""
import json
import subprocess
import tempfile
import time
from pathlib import Path
from urllib import request, error
from xml.etree import ElementTree

from journal import build, start
from . import game_models, media, replay
from .exercises import TOPICS

LABELS = {"codex": "Codex (version unknown)", "claude": "Claude (version unknown)",
          "gemini": "Gemini 4 Neon High"}
TOPIC_NAMES = {"platformer": "Platformer", "publish": "Recording publisher",
               "inventory": "Inventory", "reservations": "Room reservations",
               "expedition": "Cargo recovery", "sync": "Offline sync"}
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


def render(docs, post, captures=None):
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
        assets = {}
        if captures:
            if len(captures) != 1:
                raise ValueError("Expected a single reviewed cover")
            filename, data = next(iter(captures.items()))
            match = media.COVER.fullmatch(filename)
            if (not match or match[1] != entry["slug"] or entry["cover"] != Path(filename).name
                    or not isinstance(data, bytes) or media.clean(data) != data):
                raise ValueError("Unexpected report cover")
            (root / entry["cover"]).write_bytes(data)
            assets["assets/" + entry["cover"]] = data
        page = build.article(entry, cover_dir=root if captures else None)
        if entry["title"] not in page or any(value not in workflow for value in docs.values()):
            raise ValueError("Missing article or instructions")
        return {entry["slug"] + "/": page.encode(), "start/workflow.txt": workflow.encode(), **assets}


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


# Only host-owned labels and numeric measurements cross from projects into the log.
CASES = {
    "04-sokoban": ("Can you undo the winning push?", [
        "Single steps and walls", "Pushing without pulling", "Undo after a blocked or winning push",
        "Victory only on the last target", "All three puzzles and clean resets"]),
    "drafts": ("Can we merge two drafts without losing either original?", [
        "Open and compare two files", "Selective edits and undo", "Save a new file safely",
        "Detect an external edit", "Close and reopen with unsaved changes"]),
    "05-signal-garden": ("What does a redirected pulse change?", ['Movement and pulse redirection', 'Three enemy tactics', 'Beacon pursuit', 'Escalating waves', 'Defense and destruction']),
    "triage": ("Can a saved queue survive a deleted assignee?", [
        "Combined filters", "Named views across reloads", "Recovery from a deleted assignee",
        "Keyboard and focus behavior", "Existing records and editing"]),
    "06-tidekeepers": ("Which sites survive the storm?", ['Repeatable water flow', 'Barriers', 'Pumps and energy', 'Defense costs', 'Survival across three storms']),
    "inspection": ("What happens if a phone loses the upload reply?", [
        "A usable inspection checklist", "Optional photo and camera denial", "Offline recovery",
        "Delivery queue and retries", "Exactly one report after a lost reply"]),
    "07-echo-vault": ("Can the player get back out after reloading?", ['Seed replay', 'Routes to the artifact', 'Inventory', 'Restoring world state', 'The return journey']),
    "animation": ("Does an exported loop keep its timing?", [
        "Drawing and erasing", "Independent frames", "Onion skinning", "Playback and holds",
        "Reopening and exporting the project"]),
    "08-night-shift": ("Can two routes through the same block both work?", ['Facility systems', 'Traceable detection', 'Two viable routes', 'Power interruption', 'Extraction and capture']),
}


def project_article(c, result):
    from .projects import NAMES
    from . import milestones
    name = c["name"]
    item = c.get("experiment")
    if item:
        if start.briefs.identifier(item) != name:
            raise ValueError("Mismatched experimental product")
        project = item["title"]
        title, labels = project + " · First build", item["requirements"]
    else:
        family = start.FERN_GAMES.get(name, name)
        title, labels = CASES[family]
        project = NAMES[family]
        if name in start.FERN_GAMES:
            project += " · Fern"
            title = project + " · First build"
    decision = result["decision"]
    word = {"verified": "Passed independent review", "blocked": "Verification remains open",
            "repair": "Sent back for repairs"}[decision]
    total = len(result["verified"]) if result["checks"] else 0
    meta = dict(title=title if not c["previous"] else project + " · " + word,
                summary=f"{project} · {word}. The independent reviewer verified {total} of 5 requirements.",
                project=["ArcLoop", "Product builds", project] + (["Agent proposals"] if item else []),
                game=project if name in start.GAMES or (item and item["kind"] == "game") else None,
                published=result["when"],
                cover="loop.svg", alt="The ArcLoop mark", workflow=c["base"][:10],
                models=[LABELS["codex"]])
    if name in start.FERN_GAMES:
        meta["game"] = NAMES[start.FERN_GAMES[name]]
        meta["project"].append("Fern")
    step = c.get("milestone")
    if step:
        progress = "Milestone passed" if milestones.accepted(result) else "Milestone still open"
        meta["project"].append("Milestones")
        meta.update(title=project + " · " + step["title"],
                    summary=f"{progress}. The reviewer verified {total} of 5 original requirements. {word}.")
    if result.get("model"):
        meta["models"] = [game_models.LABELS[result["model"]]]
    if result.get("screenshot"):
        meta.update(cover="loop-" + c["id"] + ".png", alt=f"{project} running in the reviewed build")
    body = [json.dumps(meta, indent=2, ensure_ascii=False),
            f"The builder started {project} in a private workspace with the nine workflow pages. "
            f"We saved {result['files']} files, asked the builder to reflect in the same session "
            "and gave a new reviewer a clean copy.",
            "## What the reviewer could verify"]
    if result.get("model"):
        selected = result["model"]
        verb = "The coordinator requested" if selected in game_models.CODEX else "The client confirmed"
        note = f"{verb} {game_models.LABELS[selected]} for implementation."
        if c.get("builders") and selected != c["builders"][0]:
            note += " An earlier client was unavailable. This game started in a fresh workspace."
        body.insert(1, note)
    if step:
        start_at = 2 if result.get("model") else 1
        body[start_at:start_at+1] = [step["goal"], progress + ". The builder continued from the prior submission "
                     "and reflected in the same session. A fresh reviewer checked the milestone "
                     "separately from the five original requirements."]
    if name in start.FERN_GAMES:
        body.insert(-1, f"This edition uses the Fern compiler from milestone {c['compiler']['step']}. "
                    + ("The independent review sent a language or tooling report to the Fern queue."
                       if result.get("fern_feedback") else "The reviewer reported no Fern issues."))
    if c.get("feedback"):
        game = NAMES[start.FERN_GAMES[c["feedback"]["game"]]]
        body.insert(-1, f"This turn addressed feedback from {game}. "
                    + ("The independent reviewer accepted the change." if milestones.accepted(result)
                       else "The report remains open."))
    for i in range(1, 6):
        label = labels[i-1] if labels else f"Requirement {i}"
        status = "Verified" if result["checks"] and i in result["verified"] else "Still open"
        body.append(f"{label} · {status}")
    body += ["## The decision",
             f"Correctness was rated {result['correctness']}. Code quality was rated {result['quality']}. "
             "These are agent assessments. They leave human usability and enjoyment open.",
             {"repair": "The findings go back to the implementing session. The original submission stays available for comparison.",
              "blocked": "The remaining evidence is incomplete. The coordinator can move on to the next brief while these checks stay open.",
              "verified": "The submission passed this review. A product result alone cannot promote a change to the workflow."}[decision],
             f"Run {c['id']} · Local submission `{result['digest'][:12]}`."]
    return {"journal/posts/loop-" + c["id"] + ".md": "\n\n".join(body) + "\n"}
