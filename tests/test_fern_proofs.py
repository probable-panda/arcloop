"""No live clients, compilers or services."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from adapters import fern_proofs as fp
from orchestrator import builder, projects, providers, records


class ProofWorker(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        (root / "inputs/docs").mkdir(parents=True)
        (root / "inputs/docs/WORKFLOW.md").write_text("method")
        (root / "inputs/brief.md").write_text("brief")
        (root / "seed").mkdir()
        (root / "seed/main.fern").write_text("initial")
        (root / "direct").mkdir()
        (root / "direct/web.fern").write_text("independent")
        plan = dict(titles=fp.TITLES, direction=fp.direction_key(), source="fixture",
                    seed=records.key(projects.manifest(root / "seed")),
                    inputs=records.key(projects.manifest(root / "inputs")))
        records.save(root / "plan.json", plan)
        self.events = []
        self.requirements = []
        self.mode = ""
        self.count = self.reviews = 0
        reserve = patch.object(fp.fern, "RESERVE", 1)
        reserve.start()
        self.addCleanup(reserve.stop)

    def invoke(self, work, prompt, session, gate):
        gate()
        if prompt == builder.REFLECTION:
            self.assertEqual(session, "author")
            self.events.append("retrospective")
            return dict(session=session, commands=0, succeeded=0, tools=0, text="reflected")
        if prompt.startswith(fp.BUILD):
            self.assertEqual(session, "author" if self.count else None)
            self.count += 1
            self.events.append("build")
            if self.count == 2 and self.mode == "retry":
                self.assertIn("wrong result", prompt)
                self.assertIn("Milestone 1.", prompt)
            if fp.BRIDGE in prompt:
                self.assertEqual((work / "backend/web.fern").read_text(), "independent")
            if self.mode == "fixture" and self.count == 1:
                (work / "product/test_foo.py").write_text("test")
            elif not (self.mode == "docs" and self.count == 2):
                (work / "product/main.fern").write_text(str(self.count))
            sample = work / "product/contracts/EXAMPLE.md"
            sample.parent.mkdir(exist_ok=True)
            sample.write_text(" " if self.mode == "docs" and self.count == 1 else "example")
            if fp.DIRECTION in prompt:
                self.assertIn("rule, given", prompt)
                if self.count == 5 and self.mode == "python-only":
                    (sample.parent / "checker.py").write_text("python")
                    (sample.parent / "test_checker.fern").write_text("test")
                else:
                    (sample.parent / "checker.fern").write_text(str(self.count))
            return dict(session="author", commands=1, succeeded=1, text="implemented")
        self.assertTrue(prompt.startswith(fp.REVIEW))
        if fp.DIRECTION in prompt:
            self.assertIn(fp.AUDIT, prompt)
            if "Milestone 10." in prompt:
                self.assertIn("two seed-free rebuilds", prompt)
        self.assertIsNone(session)
        self.assertTrue((work / "baseline/main.fern").exists())
        self.events.append("review")
        self.reviews += 1
        first = self.reviews == 1
        if self.mode == "interrupt" and first:
            raise providers.Unavailable()
        if self.mode == "forge":
            (work / "product/main.fern").write_text("changed")
        if self.mode in ("retry", "docs") and self.reviews == 2:
            self.assertEqual((work / "baseline/main.fern").read_text(), "initial")
        reject = self.mode == "retry" and first
        verdict = dict(quality="PASS", correctness="CHANGES" if reject else "PASS", milestone="PASS",
                       verified=[1] if self.mode == "partial" and first else [1,2,3,4,5],
                       unrelated_block=False, findings="wrong result" if reject else "tested")
        return dict(session="author" if self.mode == "same" else f"review{self.reviews}",
                    text=json.dumps(verdict), succeeded=1, commands=1)

    def replay(self):
        def backend(minimum):
            self.requirements.append(minimum)
            if minimum == 6 and self.mode == 'no-seed':
                return None
            return None if self.mode == "missing" else (
                self.root / "direct", records.key(projects.manifest(self.root / "direct")))
        return fp.replay(self.root, self.invoke, lambda: None, backend)

    def test_recover_roles_and_seal_with_new_reviewers(self):
        self.mode = "interrupt"
        with self.assertRaises(providers.Unavailable):
            self.replay()
        self.assertEqual(self.events, ["build", "retrospective", "review"])
        self.assertEqual(self.replay(), "reviewed")
        self.assertEqual(self.events[3], "review")
        self.assertEqual((self.count, self.reviews), (10, 11))
        self.assertEqual(self.replay(), "reviewed")
        self.assertEqual((self.count, self.reviews), (10, 11))
        self.assertEqual((self.root / "seed/main.fern").read_text(), "initial")
        self.assertEqual((self.root / "direct/web.fern").read_text(), "independent")

    def repair(self, mode):
        self.mode = mode
        self.assertEqual(self.replay(), "reviewed")
        self.assertEqual(self.count, 11)
        self.assertFalse(records.load(self.root / "0001/decision.json")["accepted"])
        self.assertTrue(records.load(self.root / "0002/decision.json")["accepted"])

    def test_negative_review(self):
        self.repair("retry")

    def test_docs_only_repair(self):
        self.repair("docs")

    def test_require_implementation(self):
        self.repair("fixture")

    def test_partial_review_cannot_pass(self):
        self.repair("partial")

    def test_fresh_session_required(self):
        self.mode = "same"
        with self.assertRaises(providers.Unavailable):
            self.replay()
        self.assertFalse((self.root / "0001/decision.json").exists())

    def test_pending_direct_compiler_no_duplicate_work(self):
        self.mode = "missing"
        self.assertEqual(self.replay(), "awaiting-direct")
        self.assertEqual(self.count, 8)
        self.assertFalse((self.root / "handoff.json").exists())
        self.mode = "no-seed"
        self.assertEqual(self.replay(), "awaiting-direct")
        self.assertEqual(self.count, 9)
        self.mode = ""
        self.assertEqual(self.replay(), "reviewed")
        self.assertEqual(self.count, 10)
        self.assertEqual(self.requirements, [5, 5, 6, 6])

    def test_changed_review_copy_cannot_advance(self):
        self.mode = "forge"
        with self.assertRaises(providers.Unavailable):
            self.replay()
        self.assertFalse((self.root / "0001/decision.json").exists())
        self.mode = ""
        self.assertEqual(self.replay(), "reviewed")
        self.assertEqual(self.count, 10)

    def test_deleted_history_is_not_rebuilt(self):
        self.replay()
        (self.root / "0002/decision.json").unlink()
        with self.assertRaises(records.Refused):
            self.replay()
        self.assertEqual(self.count, 10)

    def test_space_and_pause(self):
        with patch.object(fp.fern, "RESERVE", 2**63):
            self.assertEqual(self.replay(), "space")
        with patch.object(fp, "guard", side_effect=records.Paused()):
            fp.run(self.root)
        self.assertEqual(records.load(self.root / "heartbeat.json")["result"], "paused")
        self.assertEqual(self.count, 0)

    def test_completed_handoff_checks_original_snapshot(self):
        self.replay()
        with patch.object(fp, "guard", return_value=None):
            fp.run(self.root)
            self.assertEqual(records.load(self.root / "heartbeat.json")["result"], "reviewed")
            data = records.load(self.root / "handoff.json")
            (self.root / data["snapshot"] / "main.fern").write_text("tamper")
            fp.run(self.root)
            self.assertEqual(records.load(self.root / "heartbeat.json")["result"], "error")

    def test_missing_stage_folder(self):
        self.replay()
        (self.root / "handoff.json").unlink()
        (self.root / "0002").rename(self.root / "gone")
        with self.assertRaises(records.Refused):
            self.replay()
        self.assertEqual(self.count, 10)


    def test_self_hosting_rejects_host_only_changes_even_after_positive_review(self):
        self.mode = "python-only"
        self.assertEqual(self.replay(), "reviewed")
        self.assertEqual(self.count, 11)
        self.assertFalse(records.load(self.root / "0005/decision.json")["accepted"])
        self.assertTrue(records.load(self.root / "0006/decision.json")["accepted"])
        self.assertEqual(records.load(self.root / "0006/request.json")["stage"], 4)

    def legacy(self):
        plan = records.load(self.root / "plan.json")
        plan.pop("direction")
        plan["titles"] = list(fp.ORIGINAL)
        records.save(self.root / "plan.json", plan)
        return plan

    def test_extend_after_original_work_without_repeating_it(self):
        def interrupt(work, prompt, session, gate):
            if prompt.startswith(fp.REVIEW) and self.count == 4:
                raise providers.Unavailable()
            return self.invoke(work, prompt, session, gate)

        with self.assertRaises(providers.Unavailable):
            fp.replay(self.root, interrupt, lambda: None)
        old = self.legacy()
        plan = self.root / "0004/request.json"
        before = plan.read_bytes()
        fp.extend_plan(self.root)
        self.assertEqual(records.load(self.root / "plan.v1.json"), old)
        self.assertEqual(self.replay(), "reviewed")
        self.assertEqual(plan.read_bytes(), before)
        self.assertEqual(self.count, 10)
        self.assertEqual(self.reviews, 10)
        self.assertEqual(records.load(self.root / "0005/request.json")["direction"], fp.direction_key())
        records.save(self.root / "plan.v1.json", dict(old, source="changed"))
        with self.assertRaises(records.Refused):
            self.replay()

    def test_no_replacement_of_an_issued_handoff(self):
        self.legacy()
        records.save(self.root / "0005/request.json", dict(stage=4))
        with self.assertRaises(records.Refused):
            fp.extend_plan(self.root)
        self.assertFalse((self.root / "plan.v1.json").exists())

    def test_changed_direction_fails_closed(self):
        with patch.object(fp, "DIRECTION", "changed"):
            with self.assertRaises(records.Refused):
                self.replay()
        self.assertEqual(self.count, 0)
