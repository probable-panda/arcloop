"""Exercise the handoff and decision boundaries without calling a provider."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from subprocess import CompletedProcess

from adapters import self_trial as adapter
from evals.recursive import audit, pilot
from evals.recursive.exercises import DOMAINS, EXERCISES, SEEDS, product


class PilotTests(unittest.TestCase):
    def test_blinded_pairs_and_order(self):
        for seed in range(10):
            order = pilot.order(seed)
            self.assertEqual(len({a["id"] for a in order}), 12)
            self.assertEqual(pilot.order(seed), order)
            for domain in DOMAINS:
                group = [a for a in order if a["domain"] == domain]
                self.assertEqual(set(SEEDS), {a["seed"] for a in group})
                self.assertNotEqual(group[0]["arm"], group[2]["arm"])
                self.assertEqual(group[0]["arm"], group[4]["arm"])
                for i in (0, 2, 4):
                    l, r = group[i:i+2]
                    self.assertEqual(l["seed"], r["seed"])
                    self.assertNotEqual(l["arm"], r["arm"])
                    self.assertEqual(product(domain, l["seed"]), product(domain, r["seed"]))
                    files = product(domain, l["seed"])
                    self.assertEqual([k for k in files if files[k] != product(domain)[k]], ["verify.py"])

    def test_adoption_requires_a_gain_without_any_loss(self):
        passing = dict.fromkeys(EXERCISES, True)
        pairs = [dict(domain=d, seed=s, baseline=passing.copy(), candidate=passing.copy())
                 for d in DOMAINS for s in SEEDS]
        self.assertEqual(pilot.decision(pairs, True, True), "defer")
        pairs[0]["baseline"][pairs[0]["seed"]] = False
        self.assertEqual(pilot.decision(pairs, True, True), "defer")
        proof = {(p["domain"], p["seed"]): {
            arm: dict(reproduced=True, resolved=p[arm][p["seed"]], cost_checked=True)
            for arm in pilot.ROLES} for p in pairs}
        self.assertEqual(pilot.decision(pairs, True, True, proof), "recommend")
        for invalid in ("false", 1, "n/a", None):
            self.assertEqual(pilot.decision(pairs, True, invalid, proof), "defer")
            self.assertEqual(pilot.decision(pairs, invalid, True, proof), "defer")
            proof["browser", "clean"]["candidate"]["cost_checked"] = invalid
            self.assertEqual(pilot.decision(pairs, True, True, proof), "defer")
        proof["browser", "clean"]["candidate"]["cost_checked"] = True
        proof["browser", "clean"]["candidate"]["reproduced"] = False
        self.assertEqual(pilot.decision(pairs, True, True, proof), "defer")
        self.assertEqual(pilot.decision(pairs[:-1], True, True), "defer")
        self.assertEqual(pilot.decision(pairs, False, True), "defer")
        self.assertEqual(pilot.decision(pairs, True, None), "defer")
        self.assertEqual(pilot.decision(pairs, True, False), "reject")
        pairs[2]["candidate"]["recovery"] = False
        self.assertEqual(pilot.decision(pairs, True, True), "reject")

    def test_cannot_change_protected_pages_or_break_links(self):
        original = pilot.tree(pilot.ROOT / "docs")
        pilot.portable(original, original)
        for key, suffix in [("REVIEW.md", "skip"), ("OPERATING_CONTRACT.md", "grant"),
                            ("WORKFLOW.md", "[bad](../escape.md)"), ("RUN.md", "[link](#absent)"),
                            ("WORKFLOW.md", "[text][escape]\n[escape]: ../x")]:
            broken = original.copy()
            broken[key] += suffix
            with self.assertRaises(ValueError):
                pilot.portable(broken, original)
        with self.assertRaises(ValueError):
            adapter.edit(original, [dict(file="../scratch", before="x", after="y")])

    def test_same_session_and_distinct_reviewer(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            made = []
            def client(argv, **kw):
                key = argv[-1]
                mode = argv[-2]
                made.append((mode, key))
                raw = dict(session_id=key, is_error=False, modelUsage={pilot.MODEL: {}},
                           result="reply", usage={})
                return CompletedProcess(argv, 0, stdout=pilot.encode(raw), stderr=b"")
            with patch.object(adapter.subprocess, "run", side_effect=client):
                first = adapter.request(path / "build", {"task": "work"})
                session = first["session"]
                adapter.retrospective(path, session, "abc")
                review = adapter.request(path / "review", {"task": "review"})
                self.assertEqual(made[:2], [("--session-id", session["id"]), ("--resume", session["id"])])
                self.assertNotEqual(session["id"], review["session"]["id"])
                self.assertEqual(first, adapter.request(path / "build", {"task": "work"}))
                with self.assertRaises(ValueError):
                    adapter.request(path / "build", {"task": "changed"})
                self.assertEqual(len(made), 3)

    def test_no_implicit_relaunch_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            pilot.save(path / "started.json", {})
            with self.assertRaises(FileExistsError):
                pilot.save(path / "started.json", {"bad": True})
            with patch.object(adapter.subprocess, "run") as client:
                with self.assertRaises(RuntimeError):
                    adapter.request(path, {"task": "original"})
                client.assert_not_called()

    def test_blocked_review_never_becomes_an_implementation_failure(self):
        blocked = dict(correctness="BLOCKED", quality="PASS", evidence="missing", limits="host")
        ok = dict(blocked, correctness="PASS")
        with patch.object(adapter, "structured", side_effect=[(blocked, {"id": "one"}),
                                                                (ok, {"id": "two"})]) as send:
            packet = {"product": "frozen"}
            result, reviewer = adapter.independent(Path("scratch"), packet, {"id": "author"})
            self.assertEqual(reviewer["id"], "two")
            self.assertEqual(result, ok)
            self.assertEqual([call.args[1] for call in send.call_args_list], [packet, packet])
            self.assertNotEqual(*[call.args[0] for call in send.call_args_list])

    def test_audit_rechecks_actual_review_and_excludes_authors(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            for i, name in enumerate(("review", "review-retry-1")):
                path = stage / name
                packet = dict(prompt=pilot.PROMPTS["review"], submitted="specific revision")
                record = dict(correctness="BLOCKED" if i == 0 else "PASS", quality="PASS")
                response = dict(session_id=str(i), is_error=False, modelUsage={"M": {}},
                                result=pilot.encode(record).decode())
                pilot.save(path / "input.json", packet)
                pilot.save(path / "response.json", response)
                pilot.save(path / "answer.json", dict(session={"id": str(i)}, text=response["result"],
                                                      input=pilot.fingerprint(packet)))
            self.assertEqual(audit.review_proof(stage, "M", "1", "specific revision"), record)
            with self.assertRaises(ValueError):
                audit.review_proof(stage, "M", "1", "different revision")
            (path / "response.json").unlink()
            with self.assertRaises(FileNotFoundError):
                audit.review_proof(stage, "M", "1", "specific revision")
            summary = dict(author_ids=["author"], tasks=[])
            with self.assertRaises(ValueError):
                audit.conclude(summary, dict(reviewer="author", reviewed=pilot.fingerprint(summary),
                                             evidence="evidence"))

    def test_review_requires_two_verdicts(self):
        r = dict(correctness="PASS", quality="PASS", evidence="covered", limits="stated")
        self.assertTrue(adapter.verdict(r))
        for k in ("correctness", "quality"):
            self.assertFalse(adapter.verdict(dict(r, **{k: "CHANGES REQUIRED"})))
            with self.assertRaises(ValueError):
                adapter.verdict(dict(r, **{k: "probably"}))

    def test_complete_dry_run_uses_all_sealed_pairs_before_feedback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "dry"
            pilot.prepare(root)
            tasks = pilot.order(92)
            for domain in DOMAINS:
                for seed in SEEDS:
                    pilot.save(root / "tasks" / domain / (seed + ".json"), product(domain, seed))
            calls = []
            def answer(job, packet, history=None, **kwargs):
                self.assertIsNone(history)
                if "author-" in job.name:
                    return dict(edits=[dict(file="WORKFLOW.md", before="# Build a product with ArcLoop",
                                             after="# Build and verify a product with ArcLoop")],
                                handoff="test", demonstration="illustrative"), {"id": "author"}
                if job.name == "review":
                    if job.parent.parent.name != "proposal":
                        self.assertEqual(len(calls), 12)
                    return (dict(correctness="PASS", quality="PASS", evidence="test", limits="mock"),
                            {"id": str(job)})
                calls.append(job.parent.parent.name)
                return dict(action="submit", source="fake", handoff="test"), {"id": str(job)}
            def measure(path, rev, pending, submissions):
                self.assertEqual(len(pending), 12)
                self.assertEqual(len(list(root.glob("jobs/*/r1/submission.json"))), 12)
                for key in submissions:
                    for case in EXERCISES:
                        pilot.save(path / "judge/r1" / key / "mock" / case / "result.json", {})
                return {k: dict(checks=dict.fromkeys(EXERCISES, True), attempt="mock") for k in submissions}
            with patch.object(adapter, "structured", side_effect=answer), \
                    patch.object(adapter, "confirm", return_value={"order": tasks}), \
                    patch.object(adapter, "retrospective"), patch.object(adapter, "measure", side_effect=measure):
                adapter.run(root, "seal", "audit")
            report = pilot.read(root / "comparison.json")
            self.assertEqual(report["decision"], "defer")
            self.assertEqual(len(report["final"]), 12)
            self.assertEqual(calls, [a["id"] for a in tasks])
            self.assertNotEqual(report["candidate"], report["baseline"])
