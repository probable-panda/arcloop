"""Parallel operation on the actual project pipeline with disposable local Git."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from journal import briefs, start
from orchestrator import control, fern, host, milestones, projects, proposals, providers, records, status
import test_continuous


class FernWorker(unittest.TestCase):
    def setUp(self):
        self.p = test_continuous.Pipeline("test_import")
        self.p.setUp()
        self.addCleanup(self.p.doCleanups)
        self.f = self.p.fixture
        self.main = self.p.agent
        self.home = self.p.home
        self.f.grant["fern"] = True
        self.item = briefs.catalog(start.ROOT)[fern.NAME]
        path = self.f.writer / briefs.path(self.item)
        path.parent.mkdir(parents=True)
        path.write_text(briefs.encode(self.item))
        self.f.publish("pilot brief")
        self.f.base = self.f.store.head()
        self.f.grant.update(anchor=self.f.base)
        self.repo = host.Store(self.home / "fern" / "mirror", str(self.f.origin))
        ledger = {}
        state = dict(host.frozen(self.home, self.f.base), products=ledger, catalog={fern.NAME:self.item},
                     legacy_plans={}, product_count=6)
        self.verdict = "PASS"
        previous = None
        for i in range(6):
            step = milestones.upcoming(fern.NAME, previous) if previous else None
            c = projects.create(self.home, fern.NAME, self.f.docs, self.f.base, i+1, previous, self.item,
                                milestone=step)
            result = projects.submit(self.home, c, self.main.guard, self.invoke)
            entry = dict(id=c["id"], name=fern.NAME, serial=i+1, result=result, last_review=c["id"],
                         base=c["base"], plan=c["plan"], decision="blocked", completed_steps=i)
            records.save(self.home / "projects" / c["id"] / "decision.json", entry)
            ledger[fern.NAME] = previous = entry
        self.original = entry
        self.session = self.p.calls[0][1]
        self.p.calls.clear()
        fern.enable(self.home, state)
        self.main.state = state
        self.main.checkpoint()

    def invoke(self, work, prompt, sid, guard, **kwargs):
        if prompt.startswith(projects.REVIEW):
            r = self.p.invoke(work, projects.REVIEW, sid, guard)
            data = dict(json.loads(r["text"]), correctness="BLOCKED", verified=[1,2,4,5])
            if prompt != projects.REVIEW:
                data.update(milestone=self.verdict, unrelated_block=True)
            return dict(r, text=json.dumps(data))
        return self.p.invoke(work, prompt, sid, guard, **kwargs)

    def turn(self, invoke=None):
        with records.lock(self.home / "fern"):
            return fern.turn(self.home, self.repo, self.main.guard, invoke or self.invoke)

    def test_parallel_recovery(self):
        # The main service holds its writer lock throughout a real unrelated build.
        def concurrent(work, prompt, sid, guard, **kwargs):
            if prompt.startswith(projects.BUILD):
                self.assertEqual(self.turn(), "complete")
                self.assertEqual(self.turn(), "complete")
            return self.p.invoke(work, prompt, sid, guard, **kwargs)
        self.main.build = concurrent
        self.assertEqual(self.main.tick(), "verified")
        self.assertEqual(self.main.state["product_count"], 7)
        self.assertEqual(self.p.calls[0][1], self.session)
        self.assertEqual(self.p.calls[1][1], self.session)
        self.assertEqual(self.p.calls[3][1], self.session)
        self.assertNotEqual(self.p.calls[2][1], self.p.calls[5][1])
        self.assertEqual(status.snapshot(self.home, True)["fern"]["reports"], 2)
        send = self.main.repo.push
        def lost(*args):
            send(*args)
            raise InterruptedError()
        self.main.repo.push = lost
        with self.assertRaises(InterruptedError):
            self.main.tick()
        tip = self.main.repo.head()
        report = self.main.active
        self.assertTrue(report["dedicated"])
        self.assertEqual(report["previous"], self.original["id"])
        self.assertIn("native compiler", self.main.repo.read(tip, "journal/posts/loop-"+report["id"]+".md"))
        reboot = self.f.coordinator()
        self.assertEqual(reboot.tick(), "blocked")
        self.assertEqual(reboot.repo.head(), tip)
        self.assertEqual(reboot.state["fern"]["cursor"], 1)
        self.assertEqual(reboot.state["product_count"], 7)
        self.assertEqual(len(self.p.calls), 9)
        reboot.build = self.p.invoke
        self.assertEqual(reboot.tick(), "verified")
        self.assertEqual(reboot.state["product_count"], 8)
        self.assertEqual(reboot.tick(), "blocked")
        self.assertEqual(reboot.state["fern"]["cursor"], 2)
        self.assertEqual(reboot.state["products"][fern.NAME]["completed_steps"], 7)
        self.assertEqual(status.snapshot(self.home, True)["fern"]["reports"], 0)

    def test_retry_and_review_only_restart(self):
        def interrupted(work, prompt, *args, **kwargs):
            if prompt.startswith(projects.REVIEW):
                raise providers.Unavailable()
            return self.invoke(work, prompt, *args, **kwargs)
        with self.assertRaises(providers.Unavailable):
            self.turn(interrupted)
        self.assertEqual(len(self.p.calls), 2)
        before = records.load(self.home / "fern/state.json")["active"]
        self.verdict = "CHANGES"
        self.assertEqual(self.turn(), "complete")
        self.assertEqual(len(self.p.calls), 3)
        self.verdict = "PASS"
        self.assertEqual(self.turn(), "complete")
        rows = records.load(self.home / "fern/state.json")["history"]
        self.assertEqual(rows[0]["id"], before["id"])
        self.assertEqual(fern.checked(self.home, rows[0], 1)["completed_steps"], 5)
        self.assertEqual(fern.checked(self.home, rows[1], 2)["completed_steps"], 6)
        self.assertEqual(self.p.calls[3][1], self.session)

    def test_ownership_and_tamper(self):
        state = self.main.state
        for i, name in enumerate(projects.ORDER):
            state["products"][name] = dict(serial=i+1, decision="verified")
        state["products"][fern.NAME].pop("retry", None)
        self.assertIsNone(projects.choose(state))
        with records.lock(self.home / "fern"), self.assertRaises(records.Busy):
            self.turn()
        with patch.object(fern, "RESERVE", 10**20):
            self.assertEqual(self.turn(), "space")
        self.turn()
        row = records.load(self.home / "fern/state.json")["history"][0]
        path = self.home / "projects" / row["id"] / "review.json"
        records.save(path, dict(records.load(path), findings="changed"))
        with self.assertRaises(records.Refused):
            fern.next_report(self.home, state, self.f.base)
        self.assertEqual(self.main.repo.head(), self.f.base)
        self.main.tick()
        self.assertTrue((self.home / "fern/import-error.json").exists())
        self.assertEqual(self.main.state["product_count"], 7)

    def test_private_status_and_independent_copy(self):
        self.assertNotEqual(control.definition(self.home)["Label"], control.fern_definition(self.home)["Label"])
        with tempfile.TemporaryDirectory() as tmp:
            control.stage(Path(tmp))
            self.assertIn("orchestrator.fern import run", (Path(tmp)/"runtime/fern_entry.py").read_text())
        with self.assertRaises(records.Paused):
            fern.turn(self.home, self.repo, lambda: (_ for _ in ()).throw(records.Paused()), self.invoke)
        def probe(work, prompt, *args, **kwargs):
            if prompt.startswith(projects.REVIEW):
                records.save(self.home / "fern/heartbeat.json", dict(time=records.now(), result="working"))
                view = status.snapshot(self.home, True)
                self.assertEqual(view["fern"]["phase"], "Independent review")
                self.assertNotIn("private", json.dumps(view))
                self.assertNotIn("findings", json.dumps(view))
            return self.invoke(work, prompt, *args, **kwargs)
        self.turn(probe)
        src, dst = self.home / "many", self.home / "copy"
        src.mkdir()
        for i in range(24):
            (src / str(i)).write_text("sample")
        projects.copy_tree(src, dst)
        (dst / "0").write_text("edited")
        self.assertEqual((src / "0").read_text(), "sample")

    def test_lost_build_index_and_malformed_answer(self):
        def interrupt(path, value):
            if path.name == "build.json":
                raise InterruptedError()
            records.save(path, value)
        with patch.object(projects, "save", interrupt), self.assertRaises(InterruptedError):
            self.turn()
        self.assertEqual(len(self.p.calls), 1)
        def invalid(work, prompt, *a, **kw):
            reply = self.invoke(work, prompt, *a, **kw)
            return dict(reply, text="{}") if prompt.startswith(projects.REVIEW) else reply
        with self.assertRaises(providers.Unavailable):
            self.turn(invalid)
        self.assertEqual(self.turn(), "complete")
        self.assertEqual([r for r, _ in self.p.calls], ["build", "retro", "review", "review"])
        self.assertNotEqual(self.p.calls[-1][1], self.p.calls[-2][1])
        self.assertEqual(self.main.tick(), "blocked")

    def test_disputed_before_publication(self):
        self.turn()
        self.main.begin(self.f.base, self.f.grant)
        self.assertEqual(self.main.active["stage"], "prepare")
        receipt = self.main.folder / "review.json"
        records.save(receipt, dict(records.load(receipt), findings="changed"))
        self.assertEqual(self.main.tick(), "withheld")
        self.assertIsNone(self.main.active)
        self.assertEqual(self.main.state["fern"]["cursor"], 0)
        self.assertEqual(self.main.repo.head(), self.f.base)
        self.assertEqual(self.main.tick(), "verified")

    def test_stale_heartbeat_and_registration(self):
        records.save(self.home / "fern/heartbeat.json", dict(result="provider", time="2020-01-01T12:00:00Z"))
        view = status.snapshot(self.home, True)["fern"]
        self.assertEqual(view["phase"], "Awaiting worker update")
        self.assertEqual(view["verified"], 4)
        plist = self.home / "test.plist"
        with patch.object(control, "FERN_PLIST", plist), patch.object(control, "HOME", self.home), \
             patch.object(host, "gate", return_value=self.f.grant), patch.object(control.subprocess, "run") as launch:
            with patch.object(control.plistlib, "dump", side_effect=InterruptedError()), self.assertRaises(InterruptedError):
                control.start_fern()
            self.assertFalse(plist.exists())
            self.assertFalse(launch.called)
            control.start_fern()
            self.assertEqual(control.plistlib.loads(plist.read_bytes()), control.fern_definition(self.home))
            self.assertTrue(launch.called)
            plist.write_bytes(b"other service")
            with self.assertRaises(control.plistlib.InvalidFileException):
                control.start_fern()
            self.assertEqual(plist.read_bytes(), b"other service")

    def test_partial_install_and_repeated_unload(self):
        plist = self.home / "main.plist"
        companion = self.home / "companion.plist"
        records.save(self.home / "grant.json", self.f.grant)
        running = {control.DOMAIN + "/" + control.LABEL}
        def launch(cmd, **kw):
            if cmd[1] == "bootout":
                running.remove(cmd[2])
            return control.subprocess.CompletedProcess(cmd, 0 if cmd[2] in running else 113)
        with patch.object(control, "HOME", self.home), patch.object(control, "PLIST", plist), \
             patch.object(control, "FERN_PLIST", companion), patch.object(control.subprocess, "run", launch):
            for interrupted in ("absent", "not loaded", "malformed"):
                running.add(control.DOMAIN + "/" + control.LABEL)
                plist.write_bytes(control.plistlib.dumps(control.definition(self.home)))
                if interrupted == "not loaded":
                    companion.write_bytes(control.plistlib.dumps(control.fern_definition(self.home)))
                if interrupted == "malformed":
                    companion.write_bytes(b"do not replace")
                    with self.assertRaises(control.plistlib.InvalidFileException):
                        control.unload()
                    self.assertEqual(companion.read_bytes(), b"do not replace")
                else:
                    control.unload()
                    control.unload()
                self.assertFalse(running)
                self.assertFalse(plist.exists())

    def test_zero_commands_do_not_count(self):
        def no_checks(work, prompt, *args, **kwargs):
            result = self.invoke(work, prompt, *args, **kwargs)
            return dict(result, succeeded=0) if prompt.startswith(projects.REVIEW) else result
        self.turn(no_checks)
        view = status.snapshot(self.home, True)
        self.assertEqual(view["fern"]["verified"], 0)
        self.assertEqual(view["fern"]["reports"], 1)
        self.assertEqual(view["upcoming"]["task"], "First build")
        self.assertEqual(self.main.tick(), "blocked")
        entry = self.main.state["products"][fern.NAME]
        post = self.main.repo.read(entry["commit"], "journal/posts/loop-" + entry["id"] + ".md")
        self.assertIn("0 of 5 original", post)
        self.assertEqual(proposals.freeze(self.main.state)["products"][0]["checked"], [])

    def test_unrelated_sealed_handoff(self):
        state = dict(self.main.state)
        state.pop("fern")
        c = projects.create(self.home, projects.ORDER[0], self.f.docs, self.f.base, 7)
        c.update(result=self.p.submit(c), stage="prepare", release_base=self.f.base)
        state["active"] = c
        with patch.object(control, "HOME", self.home):
            migrated = control.migrate(state, self.f.base, c["id"], self.f.store)
        with self.assertRaises(records.Refused):
            fern.enable(self.home, migrated)
        for fields in (dict(name=fern.NAME), dict(stage="project"), dict(commit="unexpected")):
            with patch.dict(migrated["active"], fields), self.assertRaises(records.Refused):
                fern.enable(self.home, migrated, c["id"])
        fern.enable(self.home, migrated, c["id"])
        self.assertEqual(migrated["active"], c)
        records.save(self.main.state_file, migrated)
        self.assertEqual(self.turn(), "complete")
        self.assertEqual(self.main.tick(), "verified")
        self.assertEqual(self.main.state["product_count"], 7)
        self.assertEqual(self.main.tick(), "blocked")
        self.assertEqual(self.main.state["fern"]["cursor"], 1)

    def native(self, work, prompt, sid, guard, **kwargs):
        from orchestrator import fern_games
        result = self.invoke(work, prompt, sid, guard, **kwargs)
        if prompt.startswith(projects.BUILD):
            for name in fern_games.KIT:
                p = work / "product" / name
                p.parent.mkdir(exist_ok=True)
                p.write_text("compiler" + str(len(self.p.calls)))
                if name in ("run", "native/fern"):
                    p.chmod(0o700)
        return result

    def enable_games(self):
        self.assertEqual(self.turn(self.native), "complete")
        self.assertEqual(self.main.tick(), "blocked")
        self.main.state["fern"]["games"] = True
        self.main.checkpoint()

    def direct(self, work, prompt, sid, guard, **kwargs):
        from orchestrator import backends
        reply = self.native(work, prompt, sid, guard, **kwargs)
        if prompt.startswith((projects.BUILD, projects.REVIEW)):
            self.assertIn(backends.RULES, prompt)
            self.assertIn("ARM64", prompt)
            self.assertIn("x86-64", prompt)
            self.assertIn("WebAssembly", prompt)
            self.assertIn("No C or Clang", prompt)
            if prompt.startswith(projects.BUILD) and not getattr(self, "host_only", False):
                source = work / "product/direct/emit.fern"
                source.parent.mkdir(exist_ok=True)
                source.write_text("def byte():\n    return %d\n" % len(self.p.calls))
            if prompt.startswith(projects.REVIEW):
                self.assertIn(backends.REVIEW, prompt)
        return reply

    def test_direct_backend_handoff_with_unpublished_history(self):
        from orchestrator import backends, fern_games
        self.turn(self.native)
        state = self.main.state
        self.assertEqual(state["fern"]["cursor"], 0)
        fern.pin_backend(self.home, state)
        self.assertEqual(state["fern"]["direct_start"], 7)
        report = dict(game="fern-04-sokoban", compiler="older", evidence="queued")
        state["fern"]["inbox"] = {records.key(report): dict(report=report, serial=1)}
        self.main.checkpoint()
        self.assertEqual(status.fern_status(self.home, state)["task"], backends.STAGES[0][0])
        # A passing legacy review and changes only to the host must not advance.
        self.host_only = True
        self.turn(self.direct)
        work = fern.read(self.home, state)
        row = fern.checked(self.home, work["history"][-1], 2)
        self.assertFalse(row["result"]["advanced"])
        self.host_only = False
        for index, (title, _) in enumerate(backends.STAGES):
            self.assertEqual(status.fern_status(self.home, state)["task"], title)
            self.assertEqual(self.turn(self.direct), "complete")
            work = fern.read(self.home, state)
            latest = work["history"][-1]
            plan = records.load(self.home / "projects" / latest["id"] / "project.json")
            self.assertEqual(plan["milestone"], backends.goal(7+index, 7))
            self.assertNotIn("feedback", plan)
            self.assertEqual(fern_games.pending(self.home, state, work["history"]), report)
        fern.pin_backend(self.home, state)
        self.assertEqual(state["fern"]["direct_start"], 7)
        for i in range(len(work["history"])):
            self.main.state["fern"]["yield_main"] = False
            self.main.checkpoint()
            self.main.tick()
            self.assertEqual(self.main.state["fern"]["cursor"], i+1)
        self.turn(self.native)
        work = fern.read(self.home, self.main.state)
        plan = records.load(self.home / "projects" / work["history"][-1]["id"] / "project.json")
        self.assertEqual(plan["feedback"], report)

    def test_direct_backend_preserves_legacy_assignment(self):
        from orchestrator import backends
        self.enable_games()
        def interrupt(work, prompt, *args, **kwargs):
            if prompt.startswith(projects.REVIEW):
                raise providers.Unavailable()
            return self.native(work, prompt, *args, **kwargs)
        with self.assertRaises(providers.Unavailable):
            self.turn(interrupt)
        state = self.main.state
        fern.pin_backend(self.home, state)
        self.assertEqual(state["fern"]["direct_start"], 8)
        self.main.checkpoint()
        self.p.calls.clear()
        self.turn(self.native)
        self.assertEqual([name for name, _ in self.p.calls], ["review"])
        self.assertEqual(self.turn(self.direct), "complete")
        step = backends.goal(8, 8)
        plan = dict(dedicated=True, id="20270101t000000z-f3", previous="old",
                    name=fern.NAME, milestone=step)
        for bad in (dict(step, contract="other"), dict(step, goal="weaker"), dict(step, direct_start=7)):
            altered = dict(plan, milestone=bad)
            with self.assertRaises(records.Refused):
                projects.validate_step(altered, altered)
        for path in ("direct/fixtures/a.fern", "direct/test_a.fern", "direct/driver.py", "x.fern"):
            self.assertFalse(backends.changed({}, {path: ["n", 0o600]}))

    def test_direct_backend_preserves_pending_legacy_repair(self):
        self.enable_games()
        state = self.main.state
        self.verdict = "CHANGES"
        self.turn(self.native)
        fern.pin_backend(self.home, state)
        self.assertEqual(state["fern"]["direct_start"], 8)
        self.main.checkpoint()
        self.assertEqual(status.fern_status(self.home, state)["task"], fern.goal(6)["title"])
        self.verdict = "PASS"
        self.turn(self.native)
        self.turn(self.direct)
        self.assertIn("ARM64", status.fern_status(self.home, state)["task"])

    def test_game_feedback_recovery(self):
        from orchestrator import fern_games
        self.enable_games()
        self.assertEqual(projects.choose(self.main.state), "fern-04-sokoban")
        evidence = "private example from the compiler"
        def game(work, prompt, sid, guard, **kwargs):
            if prompt == projects.RETRO:
                return self.p.invoke(work, prompt, sid, guard, **kwargs)
            self.assertEqual(set(projects.manifest(work / "fern")), set(fern_games.KIT))
            self.assertIn(start.brief("04-sokoban"), (work / "brief.md").read_text())
            if prompt.startswith(projects.BUILD):
                (work / "product/client.fern").write_text("def main():\n    return 12\n")
                return self.p.invoke(work, prompt, sid, guard, **kwargs)
            self.assertIn("fern_feedback", prompt)
            reply = self.p.invoke(work, projects.REVIEW, sid, guard)
            body = dict(json.loads(reply["text"]), fern_feedback=evidence, correctness="CHANGES")
            return dict(reply, text=json.dumps(body))
        self.main.build = game
        self.assertEqual(self.main.tick(), "repair")
        entry = self.main.state["products"]["fern-04-sokoban"]
        post = self.main.repo.read(entry["commit"], "journal/posts/loop-" + entry["id"] + ".md")
        self.assertIn("Fern compiler from milestone 6", post)
        self.assertNotIn(evidence, post)
        self.assertNotIn(evidence, str(status.snapshot(self.home, True)))
        self.assertEqual(projects.choose(self.main.state), "fern-07-echo-vault")
        def feedback(work, prompt, sid, guard, **kwargs):
            if prompt != projects.RETRO:
                self.assertIn(evidence, prompt)
            return self.native(work, prompt, sid, guard, **kwargs)
        self.verdict = "CHANGES"
        self.turn(feedback)
        self.verdict = "PASS"
        self.turn(feedback)
        work = fern.read(self.home, self.main.state)
        self.assertNotIn("resolved", work["history"][-1])
        self.assertIsNone(fern_games.pending(self.home, self.main.state, work["history"]))
        with patch.dict(work["history"][-1], resolved="forged"):
            self.assertIsNone(fern_games.pending(self.home, self.main.state, work["history"]))
        self.assertEqual(self.main.tick(), "repair")
        self.main.state["fern"]["yield_main"] = False
        self.main.checkpoint()
        self.assertEqual(self.main.tick(), "blocked")
        lane = self.main.state["fern"]
        self.assertEqual(next(iter(lane["inbox"].values()))["resolved"], work["history"][-1]["id"])
        self.assertIsNone(fern_games.pending(self.home, self.main.state, work["history"]))
        self.assertEqual(fern_games.compiler(self.home, self.main.state)[1]["step"], 7)
        root = self.home / "projects" / entry["id"]
        (root / "inputs/fern/run").write_text("altered")
        with self.assertRaisesRegex(records.Refused, "historical Fern"):
            projects.prior_submission(root, dict(name=entry["name"], previous=entry["id"]))

    def test_kit_recovery_and_isolation(self):
        from orchestrator import fern_games
        self.enable_games()
        source = fern_games.compiler(self.home, self.main.state)
        c = projects.create(self.home, "fern-04-sokoban", self.f.docs, self.f.base, 7,
                            game_turn=2, compiler=source)
        self.assertEqual(c["compiler"]["step"], 6)
        def modify(work, prompt, sid, guard, **kwargs):
            (work / "fern/native/fern").write_text("wrong")
            return self.p.invoke(work, prompt, sid, guard, **kwargs)
        with self.assertRaisesRegex(records.Refused, "pinned"):
            self.p.submit(c, modify)
        self.assertNotEqual((source[0] / "native/fern").read_text(), "wrong")
        (source[0] / "native/fern").write_text("changed")
        with self.assertRaises(records.Refused):
            fern_games.compiler(self.home, self.main.state)

    def test_method_upgrade_only_when_stale(self):
        self.main.start(self.f.base)
        old = self.main.state
        self.f.publish("updated runtime")
        tip = self.f.store.head()
        with patch.object(control, "HOME", self.home):
            with self.assertRaises(RuntimeError):
                control.migrate(old, self.f.base, store=self.f.store)
            for change in (dict(plan="wrong"), dict(commit="unknown"), dict(stage="prepare")):
                with patch.dict(old["active"], change), self.assertRaises(RuntimeError):
                    control.migrate(old, tip, store=self.f.store)
            migrated = control.migrate(old, tip, store=self.f.store)
        self.assertEqual(migrated["active"], old["active"])
        self.f.grant.update(anchor=tip)
        records.save(self.main.state_file, migrated)
        self.assertEqual(self.main.tick(), "stale")

    def test_missing_kit_does_not_block_import(self):
        from orchestrator import fern_games
        def incomplete(work, prompt, *args, **kwargs):
            result = self.native(work, prompt, *args, **kwargs)
            if prompt.startswith(projects.BUILD):
                (work / "product/linux.h").unlink()
            return result
        self.turn(incomplete)
        self.assertEqual(self.main.tick(), "blocked")
        self.main.state["fern"]["games"] = True
        self.main.checkpoint()
        self.turn(self.native)
        self.assertEqual(self.main.tick(), "kit-deferred")
        saved = records.load(self.main.state_file)
        self.assertFalse(saved["fern"].get("yield_main"))
        self.assertEqual(projects.choose(saved), projects.ORDER[0])
        self.assertFalse(list((self.home / "projects").glob("*-p7")))
        self.assertEqual(self.main.tick(), "blocked")
        self.assertEqual(self.main.state["fern"]["cursor"], 2)
        self.assertEqual(projects.choose(self.main.state), "fern-04-sokoban")
        self.assertEqual(fern_games.compiler(self.home, self.main.state)[1]["step"], 7)

    def test_prepared_game_dispute(self):
        self.enable_games()
        def game(work, prompt, sid, guard, **kwargs):
            if prompt.startswith(projects.REVIEW):
                r = self.p.invoke(work, projects.REVIEW, sid, guard)
                return dict(r, text=json.dumps(dict(json.loads(r["text"]), fern_feedback="private")))
            if prompt.startswith(projects.BUILD):
                (work / "product/game.fern").write_text("def main():\n    return 0\n")
            return self.p.invoke(work, prompt, sid, guard, **kwargs)
        self.main.build = game
        with patch.object(self.main, "release", side_effect=InterruptedError), self.assertRaises(InterruptedError):
            self.main.tick()
        root = self.main.folder
        self.assertEqual(self.main.active["stage"], "prepare")
        (root / "inputs/fern/run").write_text("changed")
        self.assertEqual(self.main.tick(), "incomplete")
        self.assertTrue(self.main.state["products"]["fern-04-sokoban"]["conflict"])
        self.assertNotIn("inbox", self.main.state["fern"])
        self.assertTrue((root / "withheld.json").exists())
        self.assertEqual(projects.choose(self.main.state), "fern-07-echo-vault")
