"""Build a decision record from the immutable first handoffs and final reviews."""
import argparse
import json
import re
from pathlib import Path

from .exercises import EXERCISES, digest
from .pilot import PROMPTS, confirm, decision, fingerprint, portable, read, save, tree


def require(test, message):
    if not test:
        raise ValueError(message)


def verify_session(path, model, expected=None):
    record = read(path / "answer.json")
    raw = read(path / "response.json")
    require(record["input"] == fingerprint(read(path / "input.json")), "Session input changed")
    require(raw["session_id"] == record["session"]["id"] and raw["result"] == record["text"]
            and not raw["is_error"] and set(raw["modelUsage"]) == {model}, "Invalid provider evidence")
    if expected:
        require(record["session"]["id"] == expected, "Wrong implementation session")
    return record["session"]["id"]


def review_proof(stage, model, reviewer, source):
    """Verify the full reviewer exchange, including retry and JSON repair calls."""
    paths = [stage / "review", *sorted(stage.glob("review-retry-*"),
             key=lambda p: int(p.name.split("-")[-1]))]
    seen = set()
    for path in paths:
        packet = read(path / "input.json")
        require(packet["prompt"] == PROMPTS["review"] and packet["submitted"] == source,
                "Wrong reviewed source or prompt")
        session = verify_session(path, model)
        require(session not in seen, "Review retry reused context")
        seen.add(session)
        reply = path
        for follow in sorted(path.glob("format-*"), key=lambda p: int(p.name.split("-")[-1])):
            verify_session(follow, model, session)
            reply = follow
        text = read(reply / "answer.json")["text"].strip()
        verdict = json.loads(re.sub(r"^"+chr(96)*3+r"(?:json)?\s*|\s*"+chr(96)*3+r"$", "", text))
        if path != paths[-1]:
            require("BLOCKED" in (verdict["correctness"], verdict["quality"]), "Discarded review")
    require(session == reviewer, "Reviewer mismatch")
    return verdict


def costs(folder):
    calls = [read(p) for p in folder.rglob("answer.json")]
    return dict(turns=len(calls), seconds=round(sum(c["seconds"] for c in calls), 2),
                outputs=sum(c["usage"].get("output_tokens", 0) for c in calls),
                inputs=sum(c["usage"].get("input_tokens", 0) for c in calls),
                cache_reads=sum(c["usage"].get("cache_read_input_tokens", 0) for c in calls),
                cache_writes=sum(c["usage"].get("cache_creation_input_tokens", 0) for c in calls))


def build(root, seal):
    data = confirm(root, seal)
    report = read(root / "comparison.json")
    original = tree(root / "workspace/method")
    accepted = read(root / "proposal/accepted-for-test.json")
    prop = root / "proposal" / f"r{accepted['proposal']}"
    candidate = read(prop / "submission.json")
    require(portable(candidate["files"], original) == accepted["checks"]
            and candidate["sha"] == accepted["sha"] == report["candidate"]
            and report["baseline"] == fingerprint(original) and report["seal"] == seal, "Candidate changed")
    model = data["host"]["model"]
    authors = {verify_session(prop / "author-0", model)}
    reviews = {accepted["reviewer"]}
    verify_session(prop / "retrospective", model, next(iter(authors)))
    signoff = review_proof(prop, model, accepted["reviewer"], candidate["files"])
    require(all(signoff[k] == "PASS" for k in ("quality", "correctness")), "Proposal still open")
    measures = []
    for a in data["order"]:
        key = a["id"]
        job = root / "jobs" / key
        latest = report["final"][key]
        source = read(root / "tasks" / a["domain"] / (a["seed"] + ".json"))
        author = verify_session(job / "r1/builder-0", model)
        require(author not in authors, "Builder context reused")
        authors.add(author)
        for rev in range(1, latest + 1):
            stage = job / f"r{rev}"
            receipt = read(stage / "submission.json")
            sha = digest(receipt["source"].encode())
            require(sha == receipt["sha"] and receipt["task"] == fingerprint(source)
                    and receipt["method"] == report[a["arm"]], "Wrong product, task or method")
            verify_session(stage / "builder-0", model, author)
            verify_session(stage / "retrospective", model, author)
            assessment = read(stage / "assessment.json")
            reviewer = assessment["reviewer"]
            require(reviewer not in reviews and assessment["sha"] == sha, "Stale or repeated review")
            require(review_proof(stage, model, reviewer, receipt["source"]) == assessment["verdict"],
                    "Different provider verdict")
            reviews.add(reviewer)
            row = read(root / "judge" / f"r{rev}" / "scores.json")[key]
            require(row["source"] == sha and row["checks"] == assessment["checks"], "Mismatched evidence")
            evidence = root / "judge" / f"r{rev}" / key / row["attempt"]
            for name in EXERCISES:
                raw = read(evidence / name / "result.json")
                require(raw["passed"] is row["checks"][name], "Unmatched raw outcome")
                if raw["passed"] and name in ("clean", "recovery"):
                    for filename, sha256 in raw["producer_artifacts"].items():
                        require(digest((evidence / name / filename).read_bytes()) == sha256,
                                "Missing or changed delivery")
                    require(read(evidence / name / "report.json") == raw["report"], "Report changed")
            if rev == 1:
                initial = read(stage / "builder-0/input.json")["files"]
                require(fingerprint({k[7:]: v for k, v in initial.items() if k.startswith("method/")})
                        == receipt["method"], "Builder received the wrong method")
                first = row["checks"]
            if rev == latest:
                require(assessment["status"] == "passed" and set(row["checks"]) == set(EXERCISES)
                        and all(v is True for v in row["checks"].values())
                        and all(assessment["verdict"][kind] == "PASS" for kind in ("correctness", "quality")),
                        "Incomplete final review")
        probes = [read(p) for p in (job / "r1").glob("builder-*/probe-*/probed.json")]
        evidence = [p for p in probes if p["source"] == digest(source["verify.py"].encode())
                    and p["observed"]["exercise"] == a["seed"] and p["observed"]["passed"] is False]
        measures.append(dict(**a, first=first, reproduced=bool(evidence), resolved=first[a["seed"]],
                             rounds=latest, initial_probes=len(probes), cost=costs(job),
                             final=assessment["sha"]))
    require(len(authors) == 13 and not authors.intersection(reviews), "Role separation failed")
    require(max(read(p / "answer.json")["time"] for p in root.glob("jobs/*/r1/builder-*"))
            < min(read(p)["time"] for p in root.glob("jobs/*/r1/retrospective/answer.json")),
            "Missing first-handoff barrier")
    pairs = {}
    for item in measures:
        k = item["domain"], item["seed"]
        pairs.setdefault(k, dict(domain=k[0], seed=k[1]))[item["arm"]] = item["first"]
    require(list(pairs.values()) == report["pairs"], "Inconsistent comparison")
    return dict(proposal=accepted["sha"], baseline=fingerprint(original), seal=seal, tasks=measures,
                authors=len(authors), author_ids=sorted(authors), reviewers=len(reviews), proposal_cost=costs(root / "proposal"),
                total=costs(root))


def conclude(summary, assessment):
    """Require an explicit separate audit. Never interpret an absent grant as approval."""
    require(assessment.get("reviewed") == fingerprint(summary), "Audit is for another comparison")
    require(assessment.get("evidence") and assessment.get("reviewer"), "Missing independent audit")
    require(assessment["reviewer"] not in summary["author_ids"], "Author cannot approve")
    evidence, pairs = {}, {}
    for item in summary["tasks"]:
        k = item["domain"], item["seed"]
        pairs.setdefault(k, dict(domain=k[0], seed=k[1]))[item["arm"]] = item["first"]
        evidence.setdefault(k, {})[item["arm"]] = dict(reproduced=item["reproduced"], resolved=item["resolved"],
            cost_checked=assessment.get("cost_checked") is True)
    return decision(list(pairs.values()), True, assessment.get("no_new_manual_step"), evidence)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("seal")
    parser.add_argument("--assessment", type=Path)
    args = parser.parse_args()
    summary = build(args.directory, args.seal)
    target = args.directory / "audit.json"
    if not target.exists():
        save(target, summary)
    require(read(target) == summary, "Audit changed")
    print("Evidence", fingerprint(summary))
    if args.assessment:
        audit = read(args.assessment)
        result = conclude(summary, audit)
        save(args.directory / "decision.json", dict(audit=audit, result=result, adopted=False))
        print(result, "No change to the workflow.")
