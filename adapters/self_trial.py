"""Optional text-only Claude Code coordinator for evals/recursive trial 001.

Never calls Git write operations, grants authority or publishes. Each external
role receives an explicit packet in an empty directory. Use from the repo root
via python3 -m adapters.self_trial. The portable product has no such dependency.
"""
import argparse
import datetime
import difflib
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import uuid

from evals.recursive.exercises import EXERCISES, check, digest
from evals.recursive.pilot import (FLAGS, MODEL, PROMPTS, ROOT, confirm, decision,
                                   encode, fingerprint, portable, read, save, tree)


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def parse(text):
    text = re.sub(r"^"+chr(96)*3+r"(?:json)?\s*|\s*"+chr(96)*3+r"$", "", text.strip())
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError("Expected an object")
    return value


def request(job, packet, history=None):
    """Keep an exact receipt. Replay a completed call from disk, never by inference."""
    job.mkdir(parents=True, exist_ok=True)
    if (job / "answer.json").exists():
        item = read(job / "answer.json")
        if item["input"] != fingerprint(packet) or (history and item["session"] != history):
            raise ValueError("Input or session changed after execution")
        return item
    if (job / "started.json").exists():
        raise RuntimeError(f"Unresolved call in {job}. Check the host before retrying.")
    work = history["dir"] if history else tempfile.mkdtemp(prefix="arc-dialog-")
    if not Path(work).is_dir() or list(Path(work).iterdir()):
        raise ValueError("Dialogue folder is not empty")
    session = history or dict(id=str(uuid.uuid4()), dir=work)
    payload = encode(packet)
    save(job / "started.json", dict(time=now(), input=fingerprint(packet), session=session, pid=os.getpid()))
    (job / "input.json").write_bytes(payload)
    cmd = ["claude", "-p", *FLAGS, "--resume" if history else "--session-id", session["id"]]
    t = time.monotonic()
    result = subprocess.run(cmd, cwd=work, input=payload, capture_output=True)
    (job / "response.json").write_bytes(result.stdout)
    (job / "client.err").write_bytes(result.stderr)
    if result.returncode:
        raise RuntimeError(f"Client failed in {job} ({result.returncode})")
    raw = json.loads(result.stdout)
    if (raw["is_error"] or raw["session_id"] != session["id"] or set(raw["modelUsage"]) != {MODEL}
            or raw.get("permission_denials") or not raw["result"].strip()):
        raise RuntimeError(f"Unmatched, empty or unsuccessful session in {job}")
    receipt = dict(time=now(), seconds=round(time.monotonic() - t, 2), input=fingerprint(packet),
                   usage=raw["usage"], model=MODEL, session=session, text=raw["result"])
    save(job / "answer.json", receipt)
    return receipt


def structured(job, packet, history=None):
    item = request(job, packet, history)
    i = 0
    while True:
        try:
            return parse(item["text"]), item["session"]
        except ValueError as e:
            i += 1
            item = request(job / f"format-{i}", {"format": "Resend just the requested JSON object",
                                                 "issue": str(e)}, item["session"])


def method_packet(files):
    return {"method/" + k: v for k, v in files.items()}


def edit(files, changes):
    updated = files.copy()
    for e in changes:
        name = e["file"].removeprefix("product/docs/").removeprefix("docs/")
        if name not in files or not e["before"] or updated[name].count(e["before"]) != 1:
            raise ValueError("Expected one exact match in " + name)
        updated[name] = updated[name].replace(e["before"], e["after"], 1)
    return updated


def difference(before, after):
    return "".join("".join(difflib.unified_diff(
        before[k].splitlines(True), after[k].splitlines(True), "a/docs/" + k, "b/docs/" + k))
        for k in sorted(before) if before[k] != after[k])


def verdict(review):
    for k in ("correctness", "quality"):
        if review.get(k) not in ("PASS", "CHANGES REQUIRED", "BLOCKED"):
            raise ValueError("Missing verdict")
    if not review.get("evidence") or not review.get("limits"):
        raise ValueError("Missing review evidence or limits")
    return all(review[k] == "PASS" for k in ("correctness", "quality"))


def independent(path, packet, history):
    sequence = 0
    while True:
        name = "review" if sequence == 0 else f"review-retry-{sequence}"
        value, session = structured(path / name, packet)
        if history["id"] == session["id"]:
            raise ValueError("Self review")
        verdict(value)
        if "BLOCKED" not in (value["correctness"], value["quality"]):
            return value, session
        # Never send an infrastructure failure to a builder as a code defect.
        if sequence and not (path / name / "prerequisite-restored.txt").exists():
            raise RuntimeError(f"Resolve review prerequisite in {path / name} and record it")
        sequence += 1


def retrospective(path, session, sha):
    return request(path / "retrospective", {"prompt": PROMPTS["retro"], "submission": sha}, session)


def propose(root, original):
    files, history, feedback = original, None, None
    i = 0
    while True:
        i += 1
        path = root / "proposal" / f"r{i}"
        before = {"product/docs/" + k: v for k, v in files.items()}
        packet = dict(prompt=PROMPTS["proposal"], files={**method_packet(original), **before,
                      "brief.md": (root / "workspace/brief.md").read_text()})
        if feedback:
            packet.update(fix=PROMPTS["fix"], findings=feedback)
        n = 0
        while True:
            answer, history = structured(path / f"author-{n}", packet, history)
            try:
                candidate = edit(files, answer["edits"])
                if candidate == files or not answer.get("handoff") or not answer.get("demonstration"):
                    raise ValueError("Missing edit or handoff")
                break
            except (ValueError, KeyError, TypeError) as error:
                packet = {"edit_error": str(error), "retry": "Resend the edits and handoff."}
                n += 1
        receipt = dict(files=candidate, sha=fingerprint(candidate), handoff=answer["handoff"],
                       demonstration=answer["demonstration"],
                       diff=difference(original, candidate), session=history)
        archive(path, receipt)
        retrospective(path, history, receipt["sha"])
        try:
            tests = portable(candidate, original)
        except ValueError as error:
            tests = {"failure": str(error)}
        review, reviewer = independent(path, dict(prompt=PROMPTS["review"],
            brief=packet_brief(root), starting=original, submitted=candidate,
            demonstration=receipt["demonstration"], checks=tests,
            reproduce=feedback.get("findings") if feedback else None), history)
        if verdict(review) and "failure" not in tests:
            record = dict(proposal=i, sha=receipt["sha"], checks=tests, reviewer=reviewer["id"])
            pin(root / "proposal/accepted-for-test.json", record)
            return candidate
        feedback = {"checks": tests, "findings": review.get("findings", "")}
        files = candidate


def packet_brief(root):
    return (root / "workspace/brief.md").read_text()


def pin(path, value):
    if not path.exists():
        save(path, value)
    if read(path) != value:
        raise ValueError(f"Changed record {path}")


def archive(path, receipt):
    pin(path / "submission.json", receipt)
    if "diff" in receipt:
        dest = path / "change.patch"
        if not dest.exists():
            dest.write_text(receipt["diff"])
        if dest.read_text() != receipt["diff"]:
            raise ValueError("Changed candidate patch")
    print("Archived", path.parent.name, path.name, receipt["sha"][:12], flush=True)


def probe(folder, domain, source, spec):
    setup = spec.get("output", "new")
    producer = spec.get("producer", "normal")
    if setup not in ("new", "existing", "file-parent") or producer not in ("normal", "stop-after-one"):
        return {"error": "Use the documented output and producer options."}
    meta = dict(spec=spec, source=digest(source.encode()))
    if not (folder / "probed.json").exists():
        which = "interrupted" if producer == "stop-after-one" else "blocked" if setup == "file-parent" else "clean"
        attempt = folder / f"attempt-{len(list(folder.glob('attempt-*'))) + 1}"
        result = check(domain, source, which, setup=setup, evidence=attempt)
        save(folder / "probed.json", dict(**meta, observed=result))
    data = read(folder / "probed.json")
    if not all(data[k] == v for k, v in meta.items()):
        raise ValueError("Changed probe")
    # Return only what a local builder could observe, never an evaluator verdict.
    return {k: data["observed"][k] for k in ("exit", "stdout", "stderr", "report", "producer", "run")}


def task(root, assignment):
    return read(root / "tasks" / assignment["domain"] / (assignment["seed"] + ".json"))


def implement(root, assignment, method, rev, feedback=None):
    path = root / "jobs" / assignment["id"] / f"r{rev}"
    files = task(root, assignment)
    source, session = files["verify.py"], None
    prompt = dict(prompt=PROMPTS["maintenance"], files={**method_packet(method),
        "brief.md": files["brief.md"], **{"product/" + k: v for k, v in files.items() if k != "brief.md"}})
    if rev > 1:
        prior = read(path.parent / f"r{rev-1}/submission.json")
        source, session = prior["source"], prior["session"]
        prompt = dict(prompt=PROMPTS["fix"], feedback=feedback, current=source)
    n = 0
    while True:
        turn = path / f"builder-{n}"
        answer, session = structured(turn, prompt, session)
        source = answer.get("source", source)
        if not isinstance(source, str) or not source.strip():
            raise ValueError("Missing verifier source")
        if answer.get("action") == "submit" and answer.get("handoff"):
            receipt = dict(source=source, sha=digest(source.encode()), session=session,
                           handoff=answer["handoff"], method=fingerprint(method), task=fingerprint(files))
            archive(path, receipt)
            return receipt
        tests = answer.get("probes", [])
        prompt = {"results": [probe(turn / f"probe-{i}", assignment["domain"], source, t)
                              for i, t in enumerate(tests)], "current_source_sha256": digest(source.encode()),
                  "next": "Continue or submit using the original JSON format."}
        n += 1


def measure(root, rev, pending, submissions):
    # The independent judge knows the domain and opaque submission ID only.
    batch = root / "judge" / f"r{rev}"
    packet = {a["id"]: {"domain": a["domain"], "source": submissions[a["id"]]["source"]} for a in pending}
    pin(batch / "inputs.json", packet)
    if not (batch / "scores.json").exists():
        subprocess.run([sys.executable, "-m", "evals.recursive.assess", str(batch)], cwd=ROOT, check=True)
    scores = read(batch / "scores.json")
    if set(scores) != set(packet):
        raise ValueError("Incomplete assessment")
    for key, result in scores.items():
        if result["source"] != submissions[key]["sha"] or set(result["checks"]) != set(EXERCISES):
            raise ValueError("Evaluation is for another revision")
        for name, passed in result["checks"].items():
            raw = read(batch / key / result["attempt"] / name / "result.json")
            if raw["passed"] is not passed:
                raise ValueError("Scoring mismatch")
    return scores


def review(root, a, rev, receipt, score, prior):
    path = root / "jobs" / a["id"] / f"r{rev}"
    evidence = root / "judge" / f"r{rev}" / a["id"] / score["attempt"]
    results = [read(evidence / k / "result.json") for k in EXERCISES]
    value, reviewer = independent(path, dict(prompt=PROMPTS["review"],
        starting=task(root, a), submitted=receipt["source"], checks=results,
        reproduce=prior.get("findings") if prior else None), receipt["session"])
    passed = verdict(value) and all(score["checks"].values())
    pin(path / "assessment.json", dict(revision=rev, sha=receipt["sha"], reviewer=reviewer["id"],
        status="passed" if passed else "open", verdict=value, checks=score["checks"]))
    return None if passed else dict(findings=value.get("findings"), results=results)


def run(root, seal, stop):
    data = confirm(root, seal)
    original = tree(root / "workspace/method")
    candidate = propose(root, original)
    confirm(root, seal)
    if stop == "proposal":
        return
    methods = dict(baseline=original, candidate=candidate)
    pending, rev, problems, final = data["order"], 1, {}, {}
    while pending:
        submissions = {}
        for a in pending:
            confirm(root, seal)
            submissions[a["id"]] = implement(root, a, methods[a["arm"]], rev, problems.get(a["id"]))
        # No outside feedback before the entire round has been archived.
        confirm(root, seal)
        scores = measure(root, rev, pending, submissions)
        if rev == 1:
            first = scores
        if stop == "first":
            return
        retry = []
        for a in pending:
            key = a["id"]
            receipt = submissions[key]
            retrospective(root / "jobs" / key / f"r{rev}", receipt["session"], receipt["sha"])
            issue = review(root, a, rev, receipt, scores[key], problems.get(key))
            if issue:
                problems[key] = issue
                retry.append(a)
            else:
                final[key] = rev
        pending = retry
        rev += 1
    confirm(root, seal)
    pairs = {}
    for a in data["order"]:
        key = (a["domain"], a["seed"])
        row = pairs.setdefault(key, dict(domain=key[0], seed=key[1]))
        row[a["arm"]] = first[a["id"]]["checks"]
    # Coordinator must independently check cost, instructions, reproducibility
    # and the absence of new manual work before recommending any adoption.
    pin(root / "comparison.json", dict(pairs=list(pairs.values()), final=final,
        candidate=fingerprint(candidate), baseline=fingerprint(original), seal=seal,
        decision=decision(list(pairs.values()), len(final) == 12, None)))
    print("Paired evidence ready for independent audit. No adoption.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("seal")
    parser.add_argument("--through", choices=("proposal", "first", "audit"), default="audit")
    args = parser.parse_args()
    folder = args.directory.resolve()
    with (folder / "coordinator.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(folder, args.seal, args.through)
