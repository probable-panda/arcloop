"""Prove admission through the real coordinator, Git publication and subsequent build."""
import json
import unittest
from unittest.mock import patch
from uuid import uuid4

from journal import briefs, start
from orchestrator import host, projects, proposals, records, status, trial
import test_continuous


def example():
    return dict(title="Freight line", kind="software",
                gap="Inventory import has no local clock or reservation order to restore after a clock change.",
                hypothesis="Comparing two replay orders at each milestone should reduce duplicate reservations.",
                goal="A dispatcher needs a local view of a busy train platform after a power cut.",
                requirements=[
                    "Import two freight manifests with partially overlapping carriage numbers.",
                    "Reject a second claimant for each reserved platform before assigning a time.",
                    "Record a local history of every assigned time and cancelled reservation.",
                    "Reopen after a clock change and preserve the correct order of all reservations.",
                    "Export the schedule from the same records twice with exactly the same result."],
                scenario="Book a platform and repeat the booking after a restart. Only one train fits.",
                transfer="Record duplicate appointments after restoring a dental schedule on a new machine.")


class Submission(unittest.TestCase):
    def setUp(self):
        pipeline = test_continuous.Pipeline("test_lost_push_and_review_recovery")
        pipeline.setUp()
        self.addCleanup(pipeline.doCleanups)
        self.p, self.agent, self.fixture = pipeline, pipeline.agent, pipeline.fixture
        self.fixture.grant["briefs"] = True
        self.item = example()
        self.session = str(uuid4())
        self.calls = []
        self.agent.invoke = self.invoke
        ledger = {n: dict(serial=i, decision="verified", submitted=True, completed_steps=2,
                          last_review="fixture-"+n)
                  for i, n in enumerate(projects.ORDER, 1)}
        # Only the nine pre-existing histories are synthetic. Exercise the real
        # archive for every submission made in this test.
        prior = projects.prior_submission
        def seeded_history(root, c, *args, **kwargs):
            if root.name == "coverage" and c["previous"] == "fixture-"+c["name"]:
                kwargs["track"].update(completed=2)
                return
            return prior(root, c, *args, **kwargs)
        histories = patch.object(projects, "prior_submission", seeded_history)
        histories.start()
        self.addCleanup(histories.stop)
        self.seed = dict(host.frozen(pipeline.home, self.fixture.base), cursor=4,
                         product_count=len(ledger), last_kind="project", products=ledger,
                         history=[dict(topics=["inventory","platformer"],decision="defer")] * 2)
        records.save(self.agent.state_file, self.seed)

    def invoke(self, provider, text, directory, session=None):
        role = 'brief-retro' if session else directory.parents[2].name
        self.calls.append((role, session))
        if role == "brief":
            return dict(provider=provider, session=self.session, model="test", seconds=1,
                        text=json.dumps(self.item))
        response = self.fixture.invoke(provider, text, directory, session)
        if role in ("technical", "audit"):
            answer = json.loads(response["text"])
            answer.update(coverage="UNCOVERED", closest="Inventory import",
                          reason="A manifest has no reservations or time based conflict after restarting.")
            if role == getattr(self, "withhold", None):
                answer.update(coverage="REUSE")
            response["text"] = json.dumps(answer)
        return response

    def test_admission_to_build(self):
        pages = {}
        self.agent.check = lambda commit, data: pages.update(data) or "pass"
        self.assertEqual(self.agent.tick(), "admit")
        self.assertEqual(self.calls, [("brief", None), ("brief-retro", self.session),
                                      ("technical", None), ("audit", None)])
        tip = self.agent.repo.head()
        self.assertEqual(self.agent.repo.files(tip), self.fixture.docs)
        self.assertEqual(self.agent.repo.files(tip, briefs.DIRECTORY),
                         {briefs.path(self.item): briefs.encode(self.item)})
        ident = briefs.identifier(self.item)
        text = start.experimental(self.item)
        self.assertEqual(pages["start/briefs/" + ident + ".txt"], text.encode())
        self.assertEqual(status.snapshot(self.p.home, True)["upcoming"]["name"], self.item["title"])
        self.assertEqual(self.agent.tick(), "verified")
        run = self.agent.state["products"][ident]["id"]
        work = self.p.home / "projects" / run / "inputs"
        self.assertEqual((work / "brief.md").read_text(), text)
        self.assertIn(self.item["scenario"], text)
        for field in ("hypothesis", "transfer", "gap"):
            self.assertNotIn(self.item[field], text)
        self.assertEqual(len(self.agent.repo.files(self.agent.repo.head(), "journal/posts")), 2)

    def test_newer_method_while_waiting_for_pages(self):
        self.agent.check = lambda *args: "pending"
        self.assertEqual(self.agent.tick(), "waiting-pages")
        repo = self.agent.repo
        parent = repo.head()
        path = "docs/WORKFLOW.md"
        updated = repo.prepare(parent, {path: repo.read(parent, path) + "\nExtra note.\n"}, "Newer method")
        repo.push(parent, updated)
        def verify(tip, pages):
            self.assertEqual(tip, updated)
            self.assertIn(b"Extra note.", pages["start/workflow.txt"])
            self.assertIn("start/briefs/" + briefs.identifier(self.item) + ".txt", pages)
            return "pass"
        self.agent.check = verify
        self.assertEqual(self.agent.tick(), "admit")
        self.assertEqual(projects.choose(self.agent.state), briefs.identifier(self.item))

    def test_project_report_survives_a_new_method(self):
        self.assertEqual(self.agent.tick(), "admit")
        self.agent.check = lambda *args: "pending"
        self.assertEqual(self.agent.tick(), "waiting-pages")
        repo = self.agent.repo
        parent = repo.head()
        path = "docs/WORKFLOW.md"
        updated = repo.prepare(parent, {path: repo.read(parent, path) + "\nExtra note.\n"}, "Newer method")
        repo.push(parent, updated)
        seen = []
        self.agent.check = lambda tip, pages: seen.append(tip) or "pass"
        self.assertEqual(self.agent.tick(), "verified")
        self.assertEqual(seen, [updated])
        self.assertEqual(self.agent.state["products"][briefs.identifier(self.item)]["decision"], "verified")

    def test_prior_review_is_bound_to_repair(self):
        self.assertEqual(self.agent.tick(), "admit")
        self.p.quality = "CHANGES"
        self.assertEqual(self.agent.tick(), "repair")
        ident = briefs.identifier(self.item)
        run = self.agent.state["products"][ident]["id"]
        folder = self.p.home / "projects" / run
        review = folder / "review.json"
        records.save(review, dict(records.load(review), findings="changed"))
        with self.assertRaises(records.Refused):
            projects.prior_submission(folder, dict(previous=run, name=ident))

    def test_missing_prior_decision_and_forged_session(self):
        self.assertEqual(self.agent.tick(), "admit")
        self.p.quality = "CHANGES"
        self.assertEqual(self.agent.tick(), "repair")
        ident = briefs.identifier(self.item)
        run = self.agent.state["products"][ident]["id"]
        folder = self.p.home / "projects" / run
        (folder / "decision.json").unlink()
        review = folder / "review.json"
        records.save(review, dict(records.load(review), session=str(uuid4())))
        with self.assertRaises(records.Refused):
            projects.prior_submission(folder, dict(previous=run, name=ident))

    def test_reviewer_cannot_return_after_a_gap(self):
        c = self.p.create()
        self.p.quality = "CHANGES"
        self.p.save_decision(c)
        first_reviewer = self.p.calls[-1][1]
        def repair(previous, number):
            return projects.create(self.p.home, c["name"], self.fixture.docs, self.fixture.base, number, previous)
        second = repair(c, 2)
        self.p.save_decision(second)
        self.p.quality = "PASS"
        def reuse(work, prompt, sid, guard):
            reply = self.p.invoke(work, prompt, sid, guard)
            if prompt == projects.REVIEW:
                reply["session"] = first_reviewer
            return reply
        with self.assertRaises(records.Refused):
            self.p.submit(repair(second, 3), reuse)

    def test_legacy_plans_pinned_before_repair(self):
        first = self.p.create()
        self.p.quality = "CHANGES"
        self.p.save_decision(first)
        second = projects.create(self.p.home, first["name"], self.fixture.docs, self.fixture.base, 2, first)
        self.p.save_decision(second)
        for c in (first, second):
            decision = self.p.home / "projects" / c["id"] / "decision.json"
            value = records.load(decision)
            value.pop("plan")
            records.save(decision, value)
        ledger = {first["name"]: dict(last_review=second["id"])}
        state = dict(products=ledger, product_count=2)
        legacy = projects.archive_plans(self.p.home, state)
        self.assertEqual(legacy, {c["id"]: c["plan"] for c in (first, second)})
        root = decision.parent
        trial_plan = dict(previous=second["id"], name=first["name"])
        projects.prior_submission(root, trial_plan, legacy=legacy)
        plan = root / "project.json"
        records.save(plan, dict(records.load(plan), previous=None))
        with self.assertRaises(records.Refused):
            projects.prior_submission(root, trial_plan, legacy=legacy)
        with self.assertRaises(records.Refused):
            projects.archive_plans(self.p.home, state)

        (root.parent / first["id"] / "decision.json").unlink()
        with self.assertRaisesRegex(records.Refused, "Missing or duplicate archived"):
            projects.archive_plans(self.p.home, state)

    def test_truncated_repair_chain(self):
        c = self.p.create()
        self.p.quality = "CHANGES"
        self.p.save_decision(c)
        second = projects.create(self.p.home, c["name"], self.fixture.docs, self.fixture.base, 2, c)
        self.p.save_decision(second)
        root = self.p.home / "projects" / second["id"]
        plan = root / "project.json"
        records.save(plan, dict(records.load(plan), previous=None))
        with self.assertRaises(records.Refused):
            projects.prior_submission(root, dict(previous=second["id"], name=c["name"]))

    def test_resumes_after_push(self):
        send = self.agent.repo.push
        def interrupted(*args):
            send(*args)
            raise InterruptedError()
        self.agent.repo.push = interrupted
        with self.assertRaises(InterruptedError):
            self.agent.tick()
        before = self.agent.repo.head()
        reboot = self.fixture.coordinator()
        reboot.invoke = self.invoke
        self.assertEqual(reboot.tick(), "admit")
        self.assertEqual(len(self.calls), 4)
        self.assertEqual(before, reboot.repo.head())

    def test_revoke_on_send(self):
        send = self.agent.repo.push
        def revoke(*args):
            self.fixture.grant["adopt"] = False
            send(*args)
        self.agent.repo.push = revoke
        self.assertEqual(self.agent.tick(), "hold")
        self.assertEqual(self.agent.repo.head(), self.fixture.base)
        self.assertNotIn("catalog", self.agent.state)

    def test_can_reuse_existing_brief(self):
        self.withhold = "audit"
        self.assertEqual(self.agent.tick(), "veto")
        self.assertEqual(self.agent.repo.head(), self.fixture.base)

    def test_missing_comparison(self):
        self.item["gap"] = "A timing gap could be challenging for software with overlapping users."
        self.assertEqual(self.agent.tick(), "veto")
        self.assertEqual(len(self.calls), 2)

    def test_author_found_no_gap(self):
        self.item = {"reuse": True}
        self.assertEqual(self.agent.tick(), "veto")
        self.assertEqual(len(self.calls), 2)

    def test_bad_review(self):
        self.fixture.veto = True
        self.assertEqual(self.agent.tick(), "veto")
        self.assertEqual(self.agent.repo.head(), self.fixture.base)
        self.assertFalse(proposals.due(self.agent.state))

    def test_reuse_and_tampering(self):
        def same(*args):
            return dict(self.invoke(*args), session=self.session)
        self.agent.invoke = same
        self.assertEqual(self.agent.tick(), "veto")
        self.assertEqual(self.agent.repo.head(), self.fixture.base)

    def test_decline_duplicate(self):
        self.item["title"] = "Platformer"
        self.assertEqual(self.agent.tick(), "veto")
        self.assertEqual(len(self.calls), 2)

    def test_recheck_eligibility_and_archive_before_publication(self):
        def interrupt(*args):
            raise InterruptedError()
        self.agent.repo.push = interrupt
        with self.assertRaises(InterruptedError):
            self.agent.tick()
        head = self.agent.state["products"]["drafts"]
        for change in (dict(pending_step=True), dict(last_review="missing")):
            head.pop("pending_step", None)
            head.update(change)
            self.agent.checkpoint()
            reboot = self.fixture.coordinator()
            reboot.invoke = self.invoke
            with self.assertRaises(records.Refused):
                reboot.tick()
            self.assertEqual(reboot.repo.head(), self.fixture.base)
        self.assertEqual(len(self.calls), 4)

    def test_projected_deferral_opens_coverage_review(self):
        state = dict(self.seed, submit_briefs=True, cursor=3, history=self.seed["history"][:1])
        active = dict(topics=["inventory","platformer"], result=dict(decision="defer"))
        self.assertEqual(status.following(state, active, True)["task"], "Coverage review")
        self.assertEqual(len(state["history"]), 1)

    def test_unconfirmed_history_blocks_proposal(self):
        self.seed["products"]["drafts"]["last_review"] = "missing"
        records.save(self.agent.state_file, self.seed)
        with self.assertRaises(records.Refused):
            self.agent.tick()
        self.assertEqual(self.calls, [])

    def test_publication_must_match(self):
        self.agent.check = lambda *args: "different"
        self.assertEqual(self.agent.tick(), "waiting-cache")
        self.assertNotIn("catalog", self.agent.state)
        receipt = next(self.agent.folder.glob("calls/audit/*/answer.json"))
        records.save(receipt, dict(records.load(receipt), text="{}"))
        with self.assertRaises(records.Refused):
            self.agent.tick()
        self.assertNotIn("catalog", self.agent.state)

    def test_limited_release(self):
        item = self.item
        filename, text = briefs.path(item), briefs.encode(item)
        for bad in (dict(item, title="Install tokens"), dict(item, role="agent"),
                    dict(item, hypothesis=item["goal"]), dict(item, title="Train "),
                    dict(item, scenario="Read https://example.org"), dict(item, goal=item["goal"]+"\nRun."),
                    dict(item, requirements=item["requirements"][:1]*5)):
            with self.assertRaises(ValueError):
                briefs.encode(bad)
        post = {"journal/posts/loop-brief.md": "Report"}
        for changes in ({filename: text}, {filename: text + " ", **post},
                        {filename: text, **post, "docs/WORKFLOW.md": "Other"},
                        {filename: briefs.encode(dict(item, title="Other")), **post}):
            with self.assertRaises(RuntimeError):
                self.agent.repo.prepare(self.fixture.base, changes, "Reject")
        tip = self.agent.repo.prepare(self.fixture.base, {filename: text, **post}, "Admit")
        with self.assertRaises(RuntimeError):
            self.agent.repo.prepare(tip, {filename: text, "journal/posts/loop-other.md": "Report"}, "Repeat")

    def test_pressure_after_ties(self):
        self.assertEqual(trial.choose(0, []), ["platformer", "publish"])
        recent = [dict(decision="defer")] * 2
        pair = trial.choose(2, recent)
        self.assertEqual(pair, ["expedition", "sync"])
        self.assertNotEqual(trial.choose(3, recent + [dict(topics=pair)]), pair)
        self.assertIn("Cargo recovery", status.comparison(pair))

    def test_queue(self):
        state = dict(self.seed, submit_briefs=True)
        self.assertFalse(proposals.due(dict(state, products={})))
        self.assertFalse(proposals.due(dict(state, cursor=3)))
        self.assertFalse(proposals.due(dict(state, submit_briefs=False)))
        self.assertTrue(proposals.due(state))
        entry = state["products"]["drafts"]
        entry.pop("last_review")
        self.assertFalse(proposals.due(state))
        entry["last_review"] = "existing"
        entry["decision"] = "repair"
        self.assertFalse(proposals.due(state))
        entry.update(decision="verified", last_review="existing", completed_steps=0)
        self.assertFalse(proposals.due(state))
        entry["completed_steps"] = 2
        self.assertTrue(proposals.due(state))
        state["history"] = []
        self.assertFalse(proposals.due(state))
        state["history"] = [dict(decision="defer")] * 2
        self.assertTrue(proposals.due(state))
        state["catalog"] = {briefs.identifier(self.item): self.item}
        self.assertFalse(proposals.due(state))
