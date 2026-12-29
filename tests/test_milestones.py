"""Exercise the real scheduler and sealed review pipeline on successive revisions."""
import json
from pathlib import Path
import tempfile
import unittest

from journal import start
from orchestrator import control, milestones, projects, proposals, records, status
import test_continuous


class Milestones(unittest.TestCase):
    def setUp(self):
        self.p = test_continuous.Pipeline("test_import")
        self.p.setUp()
        self.addCleanup(self.p.doCleanups)
        self.agent = self.p.agent
        self.name = projects.ORDER[0]
        self.p.quality = "PASS"
        self.agent.build = self.initial
        self.assertEqual(self.agent.tick(), "blocked")
        self.first = self.agent.state["products"][self.name]
        self.first.pop("retry")
        self.agent.state["products"].update({
            n: dict(decision="verified", serial=i+2) for i, n in enumerate(projects.ORDER[1:])})
        self.agent.state["last_kind"] = "method"
        self.agent.checkpoint()
        self.agent.build = self.build
        self.verdict = "PASS"
        self.original = "BLOCKED"
        self.prompts = []

    def initial(self, work, prompt, sid, guard, **kwargs):
        result = self.p.invoke(work, prompt, sid, guard, **kwargs)
        if prompt == projects.REVIEW:
            result["text"] = json.dumps(dict(json.loads(result["text"]), correctness="BLOCKED",
                                             verified=[1,2,3,5]))
        return result

    def build(self, work, prompt, sid, guard, **kwargs):
        self.prompts.append(prompt)
        self.assertEqual((work / "brief.md").read_text(), start.brief(self.name))
        if prompt.startswith(projects.REVIEW):
            out = self.p.invoke(work, projects.REVIEW, sid, guard)
            text = json.loads(out["text"])
            text.update(correctness=self.original, milestone=self.verdict, unrelated_block=self.original == "BLOCKED")
            if self.original == "BLOCKED":
                text["verified"] = [1, 2, 3, 5]
            out["text"] = json.dumps(text)
            return out
        return self.p.invoke(work, prompt, sid, guard, **kwargs)

    def test_milestone_recovery(self):
        self.assertIn("Recover a puzzle", status.snapshot(self.p.home, True)["upcoming"]["task"])
        self.agent.check = lambda *args: "pending"
        self.assertEqual(self.agent.tick(), "waiting-pages")
        c = self.agent.active
        self.assertEqual(c["previous"], self.first["id"])
        self.assertEqual(c["milestone"]["number"], 1)
        self.assertEqual(self.p.calls[0][1], self.p.calls[3][1])
        self.assertEqual(self.p.calls[3][1], self.p.calls[4][1])
        self.assertNotEqual(self.p.calls[2][1], self.p.calls[5][1])
        self.assertIn("Recover a puzzle", self.prompts[0])
        self.assertIn("Recover a puzzle", self.prompts[2])
        self.assertIn("Recover a puzzle", status.snapshot(self.p.home, True)["current"]["task"])
        reboot = self.p.fixture.coordinator()
        reboot.build = self.build
        self.assertEqual(reboot.tick(), "blocked")
        self.assertEqual(len(self.prompts), 3)
        entry = reboot.state["products"][self.name]
        self.assertEqual(entry["completed_steps"], 1)
        self.assertEqual(entry["decision"], "blocked")
        self.assertEqual(milestones.upcoming(self.name, entry)["number"], 2)
        article = reboot.repo.read(reboot.repo.head(), "journal/posts/loop-"+entry["id"]+".md")
        for value in ["Milestone passed", "4 of 5 original", "Milestones", "Recover a puzzle"]:
            self.assertIn(value, article)
        self.assertNotIn("private findings", article)
        root = self.p.home / "projects" / c["id"]
        report = records.load(root / "review.json")
        records.save(root / "review.json", dict(report, milestone="BLOCKED"))
        with self.assertRaises(records.Refused):
            projects.reconcile(root, c)

    def test_failed_milestone_reuses_original_session(self):
        self.verdict = "CHANGES"
        self.original = "PASS"
        self.assertEqual(self.agent.tick(), "repair")
        entry = self.agent.state["products"][self.name]
        self.assertTrue(entry["pending_step"])
        self.assertEqual(milestones.upcoming(self.name, entry)["number"], 1)
        self.verdict = "PASS"
        self.assertEqual(self.agent.tick(), "verified")
        entry = self.agent.state["products"][self.name]
        self.assertEqual(entry["completed_steps"], 1)
        self.assertEqual(self.p.calls[0][1], self.p.calls[6][1])
        self.assertIsNone(projects.choose(self.agent.state))

    def test_changes_to_original_block_advancement(self):
        self.original = "CHANGES"
        self.assertEqual(self.agent.tick(), "repair")
        entry = self.agent.state["products"][self.name]
        self.assertTrue(entry["pending_step"])
        self.assertNotIn("completed_steps", entry)
        self.assertFalse(milestones.accepted(dict(milestone="PASS", quality="PASS", correctness="BLOCKED", checks=0)))

    def test_previous_checks_and_implementation_required(self):
        before = {"a.py":["base", 420]}
        after = {"a.py":["new", 420]}
        review = dict(correctness="BLOCKED", unrelated_block=True, quality="PASS",
                      verified=[1,2,3,5], succeeded=1, milestone="PASS")
        def earns(files, **overrides):
            return milestones.earns(dict(review, **overrides), [1,2,3,5], before, files)
        self.assertTrue(earns(after))
        self.assertFalse(earns(after, verified=[]))
        self.assertFalse(earns(after, verified=[1,2,4,5]))
        self.assertFalse(earns(after, unrelated_block=False))
        self.assertFalse(earns(after, correctness="PASS", unrelated_block=False))
        self.assertFalse(earns(before))
        for name in ("evidence/test.py", "test_scanner.py", "scanner_test.go",
                     "lexer.spec.ts", "LexerTests.swift", "__tests__/scanner.js",
                     "README.rst", "fixtures/main.py", "expected.csv", "recording.gif"):
            self.assertFalse(earns(dict(before, **{name:["log", 420]})), name)
        self.assertTrue(earns(dict(before, **{"src/lexer.fern":["code", 420]})))

    def test_evidence_only_submission_stays_open(self):
        def report_only(work, prompt, *args, **kwargs):
            if "Separate product milestone" in prompt and not prompt.startswith(projects.REVIEW):
                product = work / "product"
                saved = (product / "core.py").read_bytes()
                reply = self.build(work, prompt, *args, **kwargs)
                (product / "core.py").write_bytes(saved)
                for filename in ("README.rst", "expected.csv", "recording.gif", "test_scanner.py"):
                    (product / filename).write_text("evidence")
                return reply
            return self.build(work, prompt, *args, **kwargs)
        self.agent.build = report_only
        self.original = "PASS"
        self.assertEqual(self.agent.tick(), "repair")
        self.assertTrue(self.agent.state["products"][self.name]["pending_step"])

    def test_retry_preserves_newly_verified_check(self):
        self.verdict, self.original = "CHANGES", "PASS"
        self.assertEqual(self.agent.tick(), "repair")
        self.verdict, self.original = "PASS", "BLOCKED"
        self.assertEqual(self.agent.tick(), "blocked")
        entry = self.agent.state["products"][self.name]
        self.assertTrue(entry["pending_step"])
        info = {}
        projects.prior_submission(self.p.home / "projects" / "coverage",
                                  dict(name=self.name, previous=entry["last_review"]), track=info)
        self.assertEqual(info["completed"], 0)
        self.assertEqual(info["baseline"]["verified"], [1,2,3,4,5])
        self.assertIn(self.first["id"], info["baseline"]["path"].parts)

    def test_blocked_forecast_matches_retry_delay(self):
        self.agent.check = lambda *args: "pending"
        self.assertEqual(self.agent.tick(), "waiting-pages")
        self.assertEqual(status.following(self.agent.state, self.agent.active, True)["task"], "Workflow trial")
        self.assertNotIn("retry", self.first)

    def test_skipping_a_step_is_refused(self):
        self.first["completed_steps"] = 1
        self.agent.checkpoint()
        self.assertEqual(self.agent.tick(), "incomplete")
        self.assertEqual(self.prompts, [])

    def test_mutated_comparison_gets_fresh_review(self):
        original = self.build
        def alter(work, prompt, *args, **kwargs):
            answer = original(work, prompt, *args, **kwargs)
            if prompt.startswith(projects.REVIEW):
                (work / "baseline" / "extra").touch()
            return answer
        self.agent.build = alter
        self.assertEqual(self.agent.tick(), "provider-delay")
        self.agent.state["project_retry"] = 0
        self.agent.checkpoint()
        self.agent.build = self.build
        self.assertEqual(self.agent.tick(), "blocked")
        self.assertEqual(len(self.prompts), 4)
        self.assertIn("completed_steps", self.agent.state["products"][self.name])

    def test_order_and_staged_coverage(self):
        state = self.agent.state
        language = start.LANGUAGE_ID
        item = start.briefs.catalog(start.ROOT)[language]
        state.update(catalog={language:item}, submit_briefs=True, cursor=12)
        self.assertEqual(projects.choose(state), language)
        ledger = state["products"]
        ledger[language] = dict(serial=10, decision="blocked", last_review="a",
                                result=dict(verified=[1,2,4,5], checks=7, quality="PASS"))
        ledger["drafts"]["decision"] = "repair"
        self.assertEqual(projects.choose(state), language)
        self.assertEqual(milestones.upcoming(language, ledger[language])["title"], "A scanner written in Fern")
        self.assertEqual(projects.choose(dict(state, step_streak=2)), "drafts")
        self.assertEqual(projects.choose(dict(state, fern_at=state["product_count"])), self.name)
        cooldown = dict(state, fern_at=state["product_count"]-1)
        ledger[language]["serial"] = 0
        self.assertEqual(projects.choose(cooldown), self.name)
        only_repair = dict(ledger, **{self.name: dict(self.first, retry=10**11)})
        self.assertEqual(projects.choose(dict(cooldown, products=only_repair)), "drafts")
        self.assertFalse(proposals.due(state))
        for flags in [dict(conflict=True), dict(retry=10**11)]:
            self.assertEqual(projects.choose(dict(state, products=dict(ledger, **{language:dict(ledger[language], **flags)}))), self.name)
        self.assertIsNone(projects.choose(dict(state, parked={"name":self.name})))
        original = proposals.freeze(state)
        self.assertIn("Paddle duel", original["coverage"])
        with tempfile.TemporaryDirectory() as tmp:
            control.stage(Path(tmp))
            from unittest.mock import patch
            with patch.object(start, "ROOT", Path(tmp).resolve() / "runtime"):
                self.assertEqual(original, proposals.freeze(state))
