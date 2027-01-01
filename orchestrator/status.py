"""Publish only catalog labels, phase, public links and times on an isolated branch."""
import json
import re
import threading
import time
from datetime import datetime, timezone

from . import fern, game_models, milestones, projects, proposals, public, trial
from .records import Refused, load, now, save, lock
from .release import Store

REF = "refs/heads/live-status"
CHECK_SECONDS = 15
HEARTBEAT = 300
PHASES = {"build": "Building", "review": "Independent review", "retrospective": "Retrospective",
          "prepare": "Preparing report", "push": "Publishing", "verify": "Checking publication",
          "trial": "Testing the workflow", "authoring": "Drafting and reviewing"}
WAIT = {"waiting-pages": "Waiting for publication", "waiting-cache": "Checking publication",
        "waiting-provider": "Waiting for a provider", "error": "Recovering",
        "publication-needs-attention": "Publication needs attention", "paused": "Paused"}


def stamp(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def product(state, name):
    if name not in projects.order(state):
        raise ValueError("Unknown project")
    return projects.label(state, name)


def comparison(topics):
    return " + ".join(public.TOPIC_NAMES[key] for key in topics) if topics else "Workflow comparison"


def following(state, active, enabled):
    """Project one terminal result without modifying the scheduler or guessing its verdict."""
    if enabled:
        parked = state.get("parked")
        if parked and state.get("project_retry", 0) <= time.time():
            return dict(name=product(state, parked["name"]), task="Resume build")
        if active.get("kind") == "brief":
            return dict(name="New experiment", task="If accepted after review")
        ledger = dict(state.get("products", {}))
        future = dict(state, products=ledger)
        if active.get("kind") == "project" and not active.get("dedicated"):
            name = active["name"]
            previous = ledger.get(name, {})
            serial = state.get("product_count", 0) + 1
            result = active.get("result", {})
            entry = dict(serial=serial, decision=result.get("decision", "incomplete"),
                         result=result, last_review=active["id"])
            milestones.record(future, dict(active, serial=serial), previous, entry)
            ledger[name] = entry
            future.update(product_count=serial, last_kind="project")
        if active.get("topics"):
            future["cursor"] += 1
            future["last_kind"] = "method"
            decision = active.get("result", {}).get("decision")
            if decision:
                future["history"] = (state["history"] + [dict(decision=decision, topics=active["topics"])])[-12:]
        if proposals.due(future):
            return dict(name="Check for uncovered gaps", task="Coverage review")
        choice = projects.choose(future)
        if choice:
            step = milestones.upcoming(choice, ledger.get(choice, {}))
            task = step["title"] if step else "First build" if choice not in ledger else "Revisit"
            return dict(name=product(state, choice), task=task)
    topics = None if active.get("topics") else trial.choose(state["cursor"], state["history"])
    return dict(name=comparison(topics), task="Workflow trial")


def fern_status(home, state):
    """Report trusted objectives and phase labels only, independently of the main heartbeat."""
    try:
        data = fern.read(home, state)
        count = len(data["history"])
        entry = (fern.checked(home, data["history"][-1], count)
                 if count else state["products"][fern.NAME])
        completed = entry["completed_steps"]
        step = fern.goal(completed, state["fern"])
        active = data["active"]
        phase = "Preparing next build"
        if active:
            if not fern.ID.fullmatch(active["id"]) or active["milestone"] != step:
                raise Refused("Invalid compiler status")
            role = load(home / "projects" / active["id"] / "phase.json", {}).get("role", "build")
            phase = PHASES[role]
        beat = load(home / "fern" / "heartbeat.json", {})
        if not beat or not -60 <= (stamp(now()) - stamp(beat["time"])).total_seconds() <= 180:
            phase = "Awaiting worker update"
        elif beat.get("result") in fern.WAIT:
            phase = fern.WAIT[beat["result"]]
        task = step["title"]
        if active and active.get("feedback"):
            task = "Feedback from " + product(state, active["feedback"]["game"])
        return dict(task=task, phase=phase, completed=completed,
                    verified=len(entry["result"]["verified"]) if entry["result"]["checks"] else 0,
                    reports=count - state["fern"]["cursor"])
    except (Refused, OSError, ValueError, KeyError, TypeError):
        return dict(task="Fern compiler", phase="Checking saved evidence", completed=None, reports=0)


def snapshot(home, enabled, waiting=None):
    state = load(home / "state.json")
    if not state:
        return None
    active = state.get("active") or {}
    project = active.get("kind") == "project"
    stage = active.get("stage")
    current = None
    model = None
    if active:
        started = active["started"]
        stamp(started)
        if active.get("dedicated"):
            name, task = "Fern", "Journal report"
        elif project:
            name = product(state, active["name"])
            step = milestones.upcoming(active["name"], state.get("products", {}).get(active["name"], {}))
            if active.get("milestone") and active["milestone"] != step:
                raise ValueError("Unrecognized milestone")
            task = step["title"] if active.get("milestone") else "Repair" if active["previous"] else "First build"
            if stage == "project":
                if not re.fullmatch(r"[0-9]{8}t[0-9]{6}z-p[0-9]+", active["id"]):
                    raise ValueError("Invalid project")
                phase = load(home / "projects" / active["id"] / "phase.json", {})
                stage = phase.get("role", "build")
                model = phase.get("model")
            else:
                model = active.get("result", {}).get("model")
        elif active.get("kind") == "brief":
            name, task = "Check for uncovered gaps", "Coverage review"
            if stage == "trial":
                stage = "authoring"
        else:
            name, task = comparison(active["topics"]), "Workflow trial"
        current = dict(name=name, task=task, phase=PHASES[stage], started=started)
        if isinstance(model, str) and model in game_models.LABELS:
            current["builder"] = game_models.LABELS[model]
    repairs, open_checks = [], []
    for key, entry in sorted(state.get("products", {}).items(), key=lambda pair: pair[1]["serial"]):
        if state.get("fern") and key == fern.NAME:
            continue
        if key == active.get("name") or entry["decision"] == "verified":
            continue
        item = dict(name=product(state, key))
        if entry.get("published") and entry.get("commit") and re.fullmatch(
                r"[0-9]{8}t[0-9]{6}z-p[0-9]+", entry["id"]):
            item["post"] = "loop-" + entry["id"]
        (repairs if entry["decision"] == "repair" else open_checks).append(item)
    data = dict(version=1, current=current, upcoming=following(state, active, enabled),
                waiting=WAIT[waiting] if waiting else None, repairs=repairs, pending=open_checks)
    if enabled and state.get("fern"):
        data["fern"] = fern_status(home, state)
    return data


def publish(store, data, guard):
    """Only fast-forward our single-file feed. Never check out a remote tree."""
    remote = store.remote
    tip = store._git("ls-remote", "--refs", "--", remote, REF).split()
    parent = []
    if tip:
        if len(tip) != 2 or tip[1].decode() != REF:
            raise ValueError("Unexpected status ref")
        store._git("fetch", "--quiet", "--no-tags", "--no-recurse-submodules", "--", remote, REF)
        previous = store._commit(tip[0].decode())
        tree = store._git("ls-tree", "-z", previous)
        if not re.fullmatch(rb"100644 blob [a-f0-9]+\tstatus\.json\x00", tree):
            raise ValueError("Unexpected status branch contents")
        old = json.loads(store._git("show", previous + ":status.json"))
        if old == data:
            return  # The preceding push was accepted before its receipt was saved.
        if old.get("version") != 1 or stamp(old["checked"]) >= stamp(data["checked"]):
            raise ValueError("Unexpected or newer status snapshot")
        parent = ["-p", previous]
    raw = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    blob = store._git("hash-object", "-w", "--stdin", data=raw).strip()
    tree = store._git("mktree", data=b"100644 blob " + blob + b"\tstatus.json\n").decode().strip()
    commit = store._git("commit-tree", tree, *parent, "-m", "Refresh public ArcLoop status",
                        timestamp=data["checked"]).decode().strip()
    guard()
    store._git("push", "--quiet", "--", remote, store._commit(commit) + ":" + REF)


class Reporter:
    """Observe durable checkpoints without blocking experiments on the network."""
    def __init__(self, home, remote, guard):
        self.home, self.remote, self.guard = home, remote, guard
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.watch, name="journal-status", daemon=True)
        self.waiting = None

    def update(self):
        policy = self.guard()
        if policy.get("live") is not True:
            return
        data = snapshot(self.home, policy.get("products") is True, self.waiting)
        if data is None:
            return
        path = self.home / "public-status"
        path.mkdir(mode=0o700, exist_ok=True)
        with lock(path):
            saved = load(path / "sent.json", {})
            checked = now()
            if (saved.get("data") == data and
                    0 <= (stamp(checked) - stamp(saved["checked"])).total_seconds() < HEARTBEAT):
                return
            # An immediate final wait can follow a build in the same clock second.
            # Only our own reporter waits. The experiment worker keeps its cadence.
            if saved.get("checked") == checked:
                time.sleep(1)
                checked = now()

            def before_send():
                if self.guard().get("live") is not True:
                    raise ValueError("Status publishing disabled")
            publish(Store(path / "store", self.remote), dict(data, checked=checked), before_send)
            save(path / "sent.json", dict(data=data, checked=checked))

    def watch(self):
        while True:
            final = self.stop.is_set()
            try:
                self.update()
            except Exception:
                # Neither failure messages nor raw local records belong on the public branch.
                try:
                    save(self.home / "status-error.json", dict(when=now()))
                except OSError:
                    pass
            if final:
                return
            self.stop.wait(CHECK_SECONDS)

    def finish(self, result):
        self.waiting = result
        self.stop.set()
        self.thread.join(timeout=15)
