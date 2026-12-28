"""Exercise feed projection, real local Git transport and upgrade at a sealed checkpoint."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from orchestrator import control, host, projects, records, status
import test_continuous
from test_release import git


class StatusTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.active = dict(id="20261228t130432z-p2", name="drafts", kind="project", stage="project",
                           started=records.now(), previous=None, private="never publish")
        self.s = dict(cursor=0, history=[], active=self.active, products={
            projects.ORDER[0]: dict(id="20261228t124846z-p1", decision="repair", serial=1,
                                    commit="private", published=True, findings="never publish")})
        self.phase = self.home / "projects" / self.active["id"] / "phase.json"
        records.save(self.phase, dict(role="review", directory="/private/example"))
        self.remote = self.home / "server.git"
        git(self.home, "init", "--bare", "--template=", "-b", "main", str(self.remote))
        self.reporter = status.Reporter(self.home, str(self.remote), lambda: dict(live=True, products=True))
        self.checkpoint()

    def checkpoint(self):
        records.save(self.home / "state.json", self.s)

    def test_projection(self):
        data = status.snapshot(self.home, True)
        self.assertEqual(data["current"]["phase"], "Independent review")
        self.assertEqual(data["upcoming"]["name"], "Signal Garden")
        self.assertEqual(data["repairs"], [dict(name="Crate puzzles", post="loop-20261228t124846z-p1")])
        self.assertNotIn("private", json.dumps(data))
        self.assertNotIn("never publish", json.dumps(data))
        self.active.update(stage="verify", name=projects.ORDER[0], previous="earlier")
        self.checkpoint()
        data = status.snapshot(self.home, True, "waiting-pages")
        self.assertFalse(data["repairs"])
        self.assertEqual(data["current"]["task"], "Repair")
        self.assertEqual(data["current"]["phase"], "Checking publication")
        self.assertEqual(data["waiting"], "Waiting for publication")
        self.assertEqual(data["upcoming"]["name"], "Compare drafts · macOS")

    def test_next_after_method_and_failed_checks(self):
        self.s["products"].update({n: dict(serial=i+2, decision="verified") for i,n in enumerate(projects.ORDER[1:])})
        self.s["products"]["animation"]["decision"] = "blocked"
        self.s["active"] = dict(stage="trial", topics=["platformer","inventory"], started=records.now())
        self.checkpoint()
        data = status.snapshot(self.home, True)
        self.assertEqual(data["upcoming"]["name"], "Crate puzzles")
        self.assertEqual(data["current"]["name"], "Platformer + Inventory")
        self.assertEqual(data["pending"], [dict(name="Frame-by-frame animation · iPad")])
        self.assertEqual(status.snapshot(self.home, False)["upcoming"]["task"], "Workflow trial")
        self.s.update(parked=self.active)
        self.checkpoint()
        self.assertEqual(status.snapshot(self.home, True)["upcoming"]["task"], "Resume build")

    def test_refuse_unknown_labels(self):
        for field, value in (("name", "sensitive"), ("id", "../elsewhere"), ("started", "untrusted")):
            with patch.dict(self.active, {field:value}), self.assertRaises(ValueError):
                self.checkpoint()
                status.snapshot(self.home, True)

    def test_isolated_feed(self):
        base = datetime.now(timezone.utc)
        def tick(offset):
            checked = (base + timedelta(seconds=offset)).strftime("%Y-%m-%dT%H:%M:%SZ")
            with patch.object(status, "now", return_value=checked):
                self.reporter.update()
        def contents():
            return json.loads(git(self.remote, "show", status.REF + ":status.json"))
        tick(0)
        first = contents()
        self.assertEqual(first["current"]["phase"], "Independent review")
        tick(15)
        self.assertEqual(first, contents())
        tick(301)
        self.assertNotEqual(first["checked"], contents()["checked"])
        records.save(self.phase, dict(role="retrospective"))
        tick(316)
        self.assertEqual(contents()["current"]["phase"], "Retrospective")
        self.assertEqual(git(self.remote, "rev-list", "--count", status.REF).strip(), "3")
        self.assertEqual(git(self.remote, "ls-tree", "--name-only", status.REF).strip(), "status.json")
        self.assertNotIn("main", git(self.remote, "show-ref"))
        self.reporter.guard = lambda: dict(live=False)
        tick(700)
        self.assertEqual(git(self.remote, "rev-list", "--count", status.REF).strip(), "3")

    def test_failure_does_not_block_work_or_claim_success(self):
        self.reporter.stop.set()
        with patch.object(status, "publish", side_effect=RuntimeError("private")):
            self.reporter.watch()
        self.assertNotIn("private", (self.home / "status-error.json").read_text())
        self.assertFalse((self.home/"public-status/sent.json").exists())

    def test_immediate_final_wait(self):
        with patch.object(status, "now", side_effect=[
                "2026-12-28T13:00:00Z", "2026-12-28T13:00:00Z", "2026-12-28T13:00:01Z"]):
            self.reporter.update()
            self.reporter.waiting = "waiting-provider"
            self.reporter.update()
        last = json.loads(git(self.remote, "show", status.REF + ":status.json"))
        self.assertEqual(last["waiting"], "Waiting for a provider")
        self.assertEqual(last["checked"], "2026-12-28T13:00:01Z")

    def test_sealed_handoff_only(self):
        p = test_continuous.Pipeline("test_import")
        p.setUp()
        self.addCleanup(p.doCleanups)
        base = p.fixture.base
        c = p.create()
        c.update(result=p.submit(c), stage="prepare", release_base=base)
        state = dict(host.frozen(p.home, base), active=c)
        with patch.object(control, "HOME", p.home):
            def resume():
                return control.migrate(state, base, c["id"], p.fixture.store)
            self.assertEqual(resume()["active"], c)
            with patch.dict(c, stage="project"), self.assertRaises(RuntimeError):
                resume()
            with patch.dict(c["result"], decision="repair"), self.assertRaises(ValueError):
                resume()
            self.assertEqual(len(p.calls), 3)
