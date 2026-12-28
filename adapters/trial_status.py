"""Read-only handoff for a coordinator returning to the first local trial."""
import argparse
from contextlib import contextmanager
import fcntl
import json
from pathlib import Path
from uuid import UUID

from evals.recursive import audit
from evals.recursive.pilot import confirm, fingerprint, read


def identity(value):
    """The local host issues UUID sessions, other reviewers may have text IDs."""
    try:
        return UUID(value.casefold()).hex
    except ValueError:
        return value.casefold()


def reviewed_result(summary, assessment):
    """Require the protocol's actual assessment fields before trusting a decision."""
    if not isinstance(assessment, dict):
        raise ValueError("Expected an independent assessment")
    reviewer = assessment.get("reviewer")
    evidence = assessment.get("evidence")
    if not isinstance(reviewer, str) or not reviewer or reviewer != reviewer.strip():
        raise ValueError("Expected one nonblank reviewer identifier")
    if identity(reviewer) in {identity(author) for author in summary["author_ids"]}:
        raise ValueError("Author cannot approve")
    if not isinstance(evidence, str) or not evidence.strip():
        raise ValueError("Expected a written independent assessment")
    if any(type(assessment.get(k)) is not bool for k in ("cost_checked", "no_new_manual_step")):
        raise ValueError("Missing or invalid assessment flags")
    return audit.conclude(summary, assessment)


@contextmanager
def observe(root):
    """Share a finished run with other readers. Never interrupt a running writer."""
    lock = root / "coordinator.lock"
    if not lock.exists():
        # A first launch can create the lock during the scan. Only read work
        # records through a locked descriptor, even on this first observation.
        outputs = ("proposal", "jobs", "judge", "comparison.json", "audit.json", "decision.json")
        started = any((root / item).exists() for item in outputs)
        if not lock.exists():
            if started:
                raise ValueError("Existing run has lost its coordinator lock file")
            yield "new"
            return
    with lock.open("rb") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            yield "running"
        else:
            yield "idle"


def status(root, seal):
    data = confirm(root, seal)
    with observe(root) as state:
        info = dict(protocol=data["source"], baseline=data["baseline"], assigned=len(data["order"]))
        if state == "new":
            return dict(info, first=0, reviews=0, state="ready",
                        next="Use adapters.self_trial with this run and seal.")
        info.update(first=len(list(root.glob("jobs/*/r1/submission.json"))),
                    reviews=len(list(root.glob("jobs/*/r*/assessment.json"))))
        if state == "running":
            return dict(info, state="running", next="Observe the active coordinator.")
        incomplete = [p.parent.relative_to(root).as_posix() for p in root.rglob("started.json")
                      if not (p.parent / "answer.json").is_file()]
        if incomplete:
            return dict(info, state="unresolved", calls=sorted(incomplete),
                        next="Check the original process and provider replies before recovery.")
        comparison = root / "comparison.json"
        summary = root / "audit.json"
        decision = root / "decision.json"
        if not comparison.exists():
            if summary.exists() or decision.exists():
                raise ValueError("Missing comparison for recorded audit or decision")
            return dict(info, state="resumable",
                        next="Resolve any repeated blocked reviews first. Resume adapters.self_trial with the same run and seal.")
        rebuilt = audit.build(root, seal)
        info.update(evidence=fingerprint(rebuilt), proposal=rebuilt["proposal"])
        if not summary.exists():
            if decision.exists():
                raise ValueError("Missing audit for recorded decision")
            return dict(info, state="audit", next="Run evals.recursive.audit to save the evidence.")
        if fingerprint(read(summary)) != info["evidence"]:
            raise ValueError("Evidence changed after audit")
        if not decision.exists():
            return dict(info, state="assessment",
                        next="Obtain an independent assessment and record it once with the audit command.")
        record = read(decision)
        result = reviewed_result(rebuilt, record["audit"])
        if result != record["result"] or record["adopted"] is not False:
            raise ValueError("Decision differs from the evidence or claims adoption")
        return dict(info, state="decided", result=result, adopted=False,
                    next="Check the journal and hand off the next question. Preserve this run.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("seal")
    args = parser.parse_args()
    print(json.dumps(status(args.directory.resolve(), args.seal), indent=2))
