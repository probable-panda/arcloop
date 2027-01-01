"""Independent compiler work. The normal coordinator alone publishes reviewed results."""
import os
import re
import shutil
import time
import traceback

from journal import briefs, start
from . import backends, fern_games, milestones, projects, providers
from .records import Busy, Paused, Refused, key, load, lock, now, save

NAME = start.LANGUAGE_ID
ID = re.compile(r"[0-9]{8}t[0-9]{6}z-f[1-9][0-9]*")
RESERVE = 5 * 1024**3
WAIT = {"provider": "Waiting for the compiler agent", "space": "Waiting for 5 GiB free on the workspace drive",
        "error": "Retrying the saved turn", "paused": "Paused", "review": "Checking saved evidence"}


def enable(home, state, resume=None):
    """Require an idle handoff or an unrelated report already verified by control.migrate."""
    active = state.get("active")
    if state.get("parked") or (active and not (
            resume and active["id"] == resume and active["kind"] == "project"
            and active["name"] != NAME and active["stage"] == "prepare"
            and active.get("result") and not active.get("commit")
            and active.get("release_base") == state["anchor"])):
        raise Refused("Finish the current work before dedicating Fern")
    entry = state["products"][NAME]
    origin = entry["last_review"]
    proof = {}
    projects.prior_submission(home / "projects" / "fern", dict(name=NAME, previous=origin),
                              legacy=state["legacy_plans"], track=proof)
    if (proof["completed"] != len(milestones.FERN) or entry.get("completed_steps") != proof["completed"]
            or entry.get("pending_step") or entry.get("conflict") or entry.get("decision") not in ("verified", "blocked")
            or entry != load(home / "projects" / origin / "decision.json")):
        raise Refused("Fern needs a completed pilot before parallel work")
    state["fern"] = dict(origin=origin, cursor=0)
    initial = dict(origin=origin, history=[], active=None)
    path = home / "fern" / "state.json"
    if load(path, initial) != initial:
        raise Refused("Cannot replace existing compiler work")
    save(path, initial)


def read(home, state):
    lane = state["fern"]
    work = load(home / "fern" / "state.json")
    if (not work or lane["origin"] != work["origin"] or not 0 <= lane["cursor"] <= len(work["history"])):
        raise Refused("Missing compiler history")
    last = work["history"][lane["cursor"]-1]["id"] if lane["cursor"] else lane["origin"]
    if state["products"][NAME]["last_review"] != last:
        raise Refused("Inconsistent compiler handoff")
    return work


def pin_backend(home, state):
    """Start once after sealed work, even if the journal is several releases behind."""
    lane = state["fern"]
    if "direct_start" in lane:
        return
    work = read(home, state)
    rows = work["history"]
    previous = checked(home, rows[-1], len(rows)) if rows else state["products"][NAME]
    assigned = int(bool(work["active"] or previous.get("pending_step")))
    lane["direct_start"] = max(7, previous["completed_steps"] + 1 + assigned)


def goal(completed, lane=None):
    first = (lane or {}).get("direct_start")
    if first is not None and first <= completed + 1 < first + len(backends.STAGES):
        return backends.goal(completed + 1, first)
    title, text = milestones.followup(completed + 1)
    return dict(number=completed + 1, title=title, goal=text)


def checked(home, row, serial):
    ident = row["id"]
    if not ID.fullmatch(ident) or not ident.endswith("-f" + str(serial)):
        raise Refused("Invalid compiler revision")
    entry = projects.client_receipt(home / "projects" / ident / "decision.json")
    if (entry["id"] != ident or entry["serial"] != serial or entry["name"] != NAME
            or key(entry) != row["digest"] or entry["last_review"] != ident):
        raise Refused("Changed compiler receipt")
    return entry


def next_report(home, state, tip):
    """Import in order. An interrupted push resumes through the normal release path."""
    work = read(home, state)
    cursor = state["fern"]["cursor"]
    if len(work["history"]) == cursor:
        return None
    entry = checked(home, work["history"][cursor], cursor + 1)
    root = home / "projects" / entry["id"]
    plan = projects.client_receipt(root / "project.json")
    previous = state["products"][NAME]
    if (key(plan) != entry["plan"] or plan["name"] != NAME or plan["id"] != entry["id"]
            or plan.get("dedicated") is not True or plan["serial"] != cursor + 1
            or plan["previous"] != previous["last_review"] or plan["experiment"] != state["catalog"][NAME]
            or plan["milestone"] != goal(previous["completed_steps"], state["fern"])):
        raise Refused("Compiler report does not follow the last imported revision")
    if plan.get("feedback"):
        digest = key(plan["feedback"])
        ticket = state["fern"].get("inbox", {}).get(digest)
        if not ticket or ticket["report"] != plan["feedback"] or "resolved" in ticket:
            raise Refused("Unrecognized game feedback")
    job = dict(plan, plan=entry["plan"], kind="project", stage="prepare", release_base=tip,
               result=entry["result"])
    if projects.reconcile(root, job) != entry["result"] or decision(job) != entry:
        raise Refused("Unverified compiler result")
    return job


def decision(job):
    result = job["result"]
    accepted = milestones.accepted(result)
    entry = dict(id=job["id"], name=NAME, serial=job["serial"], plan=job["plan"],
                base=job["base"], result=result, decision=result["decision"], submitted=True,
                last_review=job["id"], finished=result["when"], pending_step=not accepted,
                completed_steps=job["milestone"]["number"] - int(not accepted))
    if job.get("feedback") and accepted:
        entry["resolved"] = key(job["feedback"])
    return entry


def acknowledge(state, job, published):
    previous = state["products"][NAME]
    if (job["serial"] != state["fern"]["cursor"] + 1 or job["previous"] != previous["last_review"]
            or job["milestone"] != goal(previous["completed_steps"], state["fern"])):
        raise Refused("Out-of-order compiler report")
    entry = decision(job)
    # The main product sequence and the method cadence belong to the main queue.
    entry.update(serial=previous["serial"], published=published)
    if published:
        entry["commit"] = job["commit"]
        state["last_dispatch"] = now()
    if job.get("feedback") and milestones.accepted(job["result"]):
        state["fern"]["inbox"][key(job["feedback"])]["resolved"] = job["id"]
    state["products"][NAME] = entry
    if milestones.accepted(job["result"]):
        state["fern"].pop("kit_retry", None)
    state["fern"].update(cursor=job["serial"], yield_main=True)
    state["active"] = None


def turn(home, repo, guard, invoke=projects.builder.invoke):
    """Run one build, same-session reflection and fresh review under the Fern lock."""
    policy = guard()
    main = load(home / "state.json")
    if not main.get("fern") or main["anchor"] != policy["anchor"]:
        raise Paused()
    work = read(home, main)
    path = home / "fern" / "state.json"
    history = work["history"]
    previous = (checked(home, history[-1], len(history)) if history
                else main["products"][NAME])
    item = main["catalog"][NAME]
    step = goal(previous["completed_steps"], main["fern"])
    job = work["active"]
    if not job:
        if shutil.disk_usage(home).free < RESERVE:
            return "space"
        # Pin the latest workflow previously seen by the one publishing coordinator.
        base = main["fern"].get("base", main["anchor"])
        tip = repo.head()
        if (not repo.contains(main["anchor"], base) or not repo.contains(base, tip)
                or repo.read(base, briefs.path(item)) != briefs.encode(item)):
            raise Paused()
        from .host import PROTECTED
        if PROTECTED.intersection(repo.changed(main["anchor"], tip)):
            raise Paused()
        names = {"docs/" + page for page in start.PAGES}
        docs = repo.files(base, names=names)
        if set(docs) != names:
            raise Refused("Incomplete workflow")
        job = projects.create(home, NAME, docs, base, len(history)+1, {"id": previous["last_review"]},
                              item, milestone=step, dedicated=True,
                              feedback=None if "direct_start" in step else fern_games.pending(home, main, history))
        work["active"] = job
        save(path, work)
    if (not ID.fullmatch(job["id"]) or job["serial"] != len(history)+1 or job["name"] != NAME
            or job.get("dedicated") is not True or job.get("experiment") != item
            or job["previous"] != previous["last_review"] or job.get("milestone") != step):
        raise Refused("Invalid current compiler assignment")
    result = projects.submit(home, job, guard, invoke)
    guard()
    entry = decision(dict(job, result=result))
    receipt = home / "projects" / job["id"] / "decision.json"
    if load(receipt, entry) != entry:
        raise Refused("Changed compiler decision")
    save(receipt, entry)
    history.append(dict(id=job["id"], digest=key(entry)))
    work["active"] = None
    save(path, work)
    return "complete"


def run():
    from . import host
    os.umask(0o077)
    home = host.HOME
    folder = home / "fern"
    version = host.build_id()
    last_beat = 0.0

    def guard():
        nonlocal last_beat
        policy = host.gate(home, version)
        if not (policy.get("fern") is True and policy.get("products") is True):
            raise Paused()
        if time.monotonic() - last_beat >= 45:
            save(folder / "heartbeat.json", dict(result="working", time=now()))
            last_beat = time.monotonic()
        return policy

    try:
        with lock(folder):
            guard()
            repo = host.Store(folder / "mirror", host.REMOTE)
            while True:
                guard()
                save(folder / "heartbeat.json", dict(result="working", time=now()))
                try:
                    result = turn(home, repo, guard)
                except providers.Unavailable:
                    result = "provider"
                except Refused:
                    save(folder / "failure.json", dict(time=now(), trace=traceback.format_exc()))
                    result = "review"
                if result != "complete":
                    save(folder / "heartbeat.json", dict(result=result, time=now()))
                    return
    except Busy:
        return
    except Paused:
        save(folder / "heartbeat.json", dict(result="paused", time=now()))
    except Exception:
        save(folder / "failure.json", dict(time=now(), trace=traceback.format_exc()))
        save(folder / "heartbeat.json", dict(result="error", time=now()))
