"""Only offline clients, synthetic responses and disposable Git stores."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from journal import briefs
from orchestrator import builder, game_models as games, projects, providers, records, status
import test_continuous


class AssignmentTests(unittest.TestCase):
    def setUp(self):
        self.pipe = test_continuous.Pipeline("test_immediate_handoff_and_legacy_delay")
        self.pipe.setUp()
        self.addCleanup(self.pipe.doCleanups)
        self.agent = self.pipe.agent
        self.home = self.pipe.home
        self.calls = []
        self.agent.build = self.invoke

    def invoke(self, work, prompt, sid, guard, **kwargs):
        self.calls.append((prompt, sid, kwargs.get("model")))
        return self.pipe.invoke(work, prompt, sid, guard, **kwargs)

    def test_game_rotation_and_failover(self):
        def unavailable(work, prompt, sid, guard, **kwargs):
            if kwargs.get("model") == games.NEON:
                self.assertIsNone(sid)
                (work / "product/partial.py").write_text("old")
                raise providers.Unavailable()
            self.assertFalse((work / "product/partial.py").exists())
            return self.invoke(work, prompt, sid, guard, **kwargs)
        self.agent.build = unavailable
        self.assertEqual(self.agent.tick(), "verified")
        choice = games.ROTATION[1]
        self.assertEqual([c[2] for c in self.calls], [choice, choice, None])
        self.assertIn(games.DIRECTION, self.calls[0][0])
        self.assertEqual(self.agent.state["game_turn"], 2)
        posts = self.agent.repo.files(self.agent.repo.head(), "journal/posts")
        text = next(iter(posts.values()))
        self.assertIn(games.LABELS[choice], text)
        self.assertIn("unavailable", text)
        self.assertNotIn(games.LABELS[games.NEON], text)
        self.assertEqual(self.agent.tick(), "verified")  # drafts
        self.assertEqual(self.agent.state["game_turn"], 2)
        self.assertNotIn(games.DIRECTION, self.calls[-3][0])
        self.assertEqual([c[2] for c in self.calls[-3:]], [None]*3)
        self.assertEqual(self.agent.tick(), "verified")
        self.assertEqual(self.calls[-3][2], games.ROTATION[2])

    def test_resumption_requires_pinned_assignment_and_failures(self):
        c = projects.create(self.home, projects.ORDER[0], self.pipe.fixture.docs, self.pipe.fixture.base,
                            1, game_turn=0)
        root = self.home / "projects" / c["id"]
        def stop(work, prompt, sid, guard, **kwargs):
            if kwargs.get("model") == games.NEON:
                raise providers.Unavailable()
            if prompt == projects.RETRO:
                raise InterruptedError()
            return self.invoke(work, prompt, sid, guard, **kwargs)
        with self.assertRaises(InterruptedError):
            self.pipe.submit(c, stop)
        built = records.load(root / "build.json")
        self.assertEqual(built["model"], games.ROTATION[1])
        for name, data in [("build", b"{"), ("build", b"{}"), ("retro", b"[]")]:
            path = root / (name + ".json")
            path.write_bytes(data)
            with self.assertRaises(records.Refused):
                self.pipe.submit(c, self.invoke)
            if name == "retro":
                path.unlink()
            records.save(root / "build.json", built)
        for change in [dict(model=games.ROTATION[2]), dict(session=str(uuid4()))]:
            records.save(root / "build.json", dict(built, **change))
            with self.assertRaises(records.Refused):
                self.pipe.submit(c, self.invoke)
        records.save(root / "build.json", built)
        failed, = root.glob("builder/*/unavailable.json")
        failed.unlink()
        with self.assertRaises(records.Refused):
            self.pipe.submit(c, self.invoke)
        self.assertEqual(len(self.calls), 1)

    def test_atomic_assignment_recovery_and_failed_reflection(self):
        c = projects.create(self.home, projects.ORDER[0], self.pipe.fixture.docs, self.pipe.fixture.base,
                            1, game_turn=1)
        root = self.home / "projects" / c["id"]
        def interrupted(path, value):
            if path == root / "build.json":
                raise InterruptedError()
            records.save(path, value)
        with patch.object(projects, "save", interrupted), self.assertRaises(InterruptedError):
            self.pipe.submit(c, self.invoke)
        self.assertFalse((root / "build.json").exists())
        result = self.pipe.submit(c, self.invoke)
        self.assertEqual(result["model"], games.ROTATION[1])
        self.assertEqual([c[2] for c in self.calls], [games.ROTATION[1]]*2+[None])
        self.assertEqual(self.calls[1][1], records.load(root / "build.json")["session"])
        route, = root.glob("builder/*/assignment.json")
        conflicting = root / "builder" / uuid4().hex / "assignment.json"
        records.save(conflicting, records.load(route))
        with self.assertRaises(records.Refused):
            projects.reconcile(root, c)
        conflicting.unlink()
        path = root / "retro.json"
        original = records.load(path)
        for field in ["commands", "succeeded", "tools"]:
            records.save(path, dict(original, **{field: 1}))
            with self.assertRaises(records.Refused):
                self.pipe.submit(c, self.invoke)
            with self.assertRaises(records.Refused):
                projects.reconcile(root, c)
        self.assertEqual(len(self.calls), 3)
        records.save(path, original)
        (root / "build.json").unlink()
        route.unlink()
        path.unlink()
        with self.assertRaises(records.Refused):
            self.pipe.submit(c, self.invoke)
        self.assertEqual(len(self.calls), 3)

    def test_lost_assignment_during_reflection_does_not_rebuild(self):
        c = projects.create(self.home, projects.ORDER[0], self.pipe.fixture.docs, self.pipe.fixture.base,
                            1, game_turn=0)
        root = self.home / "projects" / c["id"]
        def stop(work, prompt, sid, guard, **kwargs):
            if prompt == projects.RETRO:
                raise providers.Unavailable()
            return self.invoke(work, prompt, sid, guard, **kwargs)
        with self.assertRaises(providers.Unavailable):
            self.pipe.submit(c, stop)
        (root / "build.json").unlink()
        next(root.glob("builder/*/assignment.json")).unlink()
        with self.assertRaises(records.Refused):
            self.pipe.submit(c, self.invoke)
        self.assertEqual(len(self.calls), 1)

    def test_interrupt_during_copy_resumes_selected_builder(self):
        c = projects.create(self.home, projects.ORDER[0], self.pipe.fixture.docs, self.pipe.fixture.base,
                            1, game_turn=1)
        original = projects.copy_tree
        def interrupt(src, dst):
            if dst.name.startswith("staging-"):
                dst.mkdir()
                raise InterruptedError()
            return original(src, dst)
        with patch.object(projects, "copy_tree", interrupt), self.assertRaises(InterruptedError):
            self.pipe.submit(c, self.invoke)
        self.assertEqual(self.pipe.submit(c, self.invoke)["model"], games.ROTATION[1])
        self.assertEqual([call[2] for call in self.calls], [games.ROTATION[1]]*2+[None])

    def test_conflicting_submissions_are_not_scheduled_as_new_games(self):
        def stop(*args, **kwargs):
            if args[1] == projects.RETRO:
                raise InterruptedError()
            return self.invoke(*args, **kwargs)
        self.agent.build = stop
        with self.assertRaises(InterruptedError):
            self.agent.tick()
        root = self.agent.folder
        route, = root.glob("builder/*/assignment.json")
        records.save(root / "builder" / uuid4().hex / "assignment.json", records.load(route))
        self.assertEqual(self.agent.tick(), "incomplete")
        entry = self.agent.state["products"][projects.ORDER[0]]
        self.assertTrue(entry["conflict"])
        ledger = {n: dict(decision="verified") for n in projects.ORDER}
        ledger[projects.ORDER[0]] = dict(entry, retry=0)
        self.assertIsNone(projects.choose(dict(products=ledger, last_kind="method")))
        self.assertEqual(len(self.calls), 1)

    def test_malformed_first_review_retries_only_review(self):
        def malformed(*args, **kwargs):
            reply = self.invoke(*args, **kwargs)
            return dict(reply, text="oops") if args[1] == projects.REVIEW else reply
        self.agent.build = malformed
        self.assertEqual(self.agent.tick(), "provider-delay")
        state = self.agent.state
        state["project_retry"] = 0
        records.save(self.agent.state_file, state)
        self.agent.build = self.invoke
        self.assertEqual(self.agent.tick(), "verified")
        self.assertEqual([c[2] for c in self.calls], [games.NEON, games.NEON, None, None])

    def test_retry_invalid_roles_without_changing_builder_or_discarding_a_valid_verdict(self):
        self.agent.state = test_continuous.host.frozen(self.home, self.pipe.fixture.base)
        self.agent.state["game_turn"] = 1
        self.agent.checkpoint()
        def invalid(work, prompt, sid, guard, **kwargs):
            reply = self.invoke(work, prompt, sid, guard, **kwargs)
            if prompt == projects.RETRO and len(self.calls) == 2:
                return dict(reply, tools=1)
            if prompt == projects.REVIEW:
                (work / "product/cache.pyc").write_bytes(b"cache")
            return reply
        self.agent.build = invalid
        for _ in range(2):
            self.assertEqual(self.agent.tick(), "provider-delay")
            self.agent.state["project_retry"] = 0
            self.agent.checkpoint()
        root = self.home / "projects" / self.agent.state["parked"]["id"]
        self.assertTrue(list(root.glob("invalid/*.json")))
        self.assertTrue(list(root.glob("reviewer/*/invalid.json")))
        self.agent.build = self.invoke
        self.pipe.quality = "CHANGES"
        self.assertEqual(self.agent.tick(), "repair")
        model = games.ROTATION[1]
        self.assertEqual([c[2] for c in self.calls], [model, model, model, None, None])
        self.assertEqual(self.calls[1][1], self.calls[2][1])

    def test_incomplete_game_does_not_advance(self):
        def incomplete(*args, **kwargs):
            if kwargs["model"] == games.NEON:
                raise providers.Unavailable()
            return dict(self.invoke(*args, **kwargs), succeeded=0)
        self.agent.build = incomplete
        self.assertEqual(self.agent.tick(), "incomplete")
        self.assertEqual(self.agent.state.get("game_turn", 0), 0)

    def test_repair_rechecks_history_and_malformed_receipts(self):
        def outage(*args, **kwargs):
            raise providers.Unavailable()
        self.agent.build = outage
        self.assertEqual(self.agent.tick(), "provider-delay")
        self.agent.state["project_retry"] = 0
        self.agent.checkpoint()
        def build(work, prompt, sid, guard, **kwargs):
            if kwargs.get("model") == games.NEON:
                raise providers.Unavailable()
            return self.invoke(work, prompt, sid, guard, **kwargs)
        self.pipe.quality = "CHANGES"
        self.agent.build = build
        self.assertEqual(self.agent.tick(), "repair")
        name = projects.ORDER[0]
        old = self.agent.state["products"][name]
        root = self.home / "projects" / old["id"]
        c = projects.create(self.home, name, self.pipe.fixture.docs, self.pipe.fixture.base, 2, old)
        self.pipe.quality = "PASS"
        self.pipe.submit(c, build)
        assignment, = root.glob("builder/*/assignment.json")
        route = records.load(assignment)
        selected = root / "builder" / route["unavailable"][0]["id"] / "unavailable.json"
        other, = [f for f in root.glob("builder/*/unavailable.json")
                  if f != selected and records.load(f)["model"] == games.NEON]
        forged = dict(route, unavailable=[dict(id=other.parent.name, receipt=records.key(records.load(other)))])
        records.save(assignment, forged)
        with self.assertRaises(records.Refused):
            self.pipe.submit(c, build)
        records.save(assignment, route)
        for receipt in [assignment, selected]:
            contents = receipt.read_bytes()
            for bad in [b"[]", b"{", b"null", b'{"id":NaN}', None]:
                if bad is None:
                    receipt.unlink()
                else:
                    receipt.write_bytes(bad)
                with self.assertRaises(records.Refused):
                    self.pipe.submit(c, build)
                with self.assertRaises(records.Refused):
                    projects.reconcile(self.home / "projects" / c["id"], c)
            receipt.write_bytes(contents)
        self.assertEqual(self.pipe.submit(c, build)["model"], games.ROTATION[1])
        self.assertEqual(len(self.calls), 6)
        decision = root / "decision.json"
        records.save(decision, dict(records.load(decision), result=[]))
        with self.assertRaises(records.Refused):
            self.pipe.submit(c, build)

    def test_repair_reflection_and_replay(self):
        self.pipe.quality = "CHANGES"
        self.assertEqual(self.agent.tick(), "repair")
        name = projects.ORDER[0]
        old = self.agent.state["products"][name]
        self.assertEqual(old["result"]["model"], games.NEON)
        item = projects.create(self.home, name, self.pipe.fixture.docs, self.pipe.fixture.base,
                               2, old, game_turn=2)
        self.assertNotIn("builders", item)
        def offline(*args, **kwargs):
            self.assertEqual(kwargs.get("model"), games.NEON)
            raise providers.Unavailable()
        with self.assertRaises(providers.Unavailable):
            self.pipe.submit(item, offline)
        self.pipe.submit(item, self.invoke)
        self.assertEqual([c[2] for c in self.calls], [games.NEON, games.NEON, None]*2)
        self.assertEqual(self.calls[3][1], self.calls[1][1])
        path = self.home / "projects" / item["id"]
        retro = path / "retro.json"
        records.save(retro, dict(records.load(retro), model=games.ROTATION[1]))
        with self.assertRaises(records.Refused):
            projects.reconcile(path, item)

    def test_neon_keeps_terminal_path_with_new_files_per_repair(self):
        paths = []
        def observe(work, prompt, sid, guard, **kwargs):
            if kwargs.get("model") == games.NEON and prompt != projects.RETRO:
                paths.append(work)
                self.assertFalse((work / "scratch/old").exists())
                (work / "scratch/old").touch()
            return self.invoke(work, prompt, sid, guard, **kwargs)
        self.agent.build = observe
        self.pipe.quality = "CHANGES"
        self.assertEqual(self.agent.tick(), "repair")
        name = projects.ORDER[0]
        old = self.agent.state["products"][name]
        prior = self.home / "projects" / old["id"]
        before = projects.manifest(prior)
        self.assertFalse(paths[0].exists())
        paths[0].mkdir()
        (paths[0] / "interrupted").touch()
        item = projects.create(self.home, name, self.pipe.fixture.docs, self.pipe.fixture.base, 2, old)
        self.pipe.submit(item, observe)
        self.assertEqual(paths, [paths[0]]*2)
        self.assertEqual(projects.manifest(prior), before)
        self.assertFalse(paths[0].exists())
        self.assertTrue(list(paths[0].parent.glob("interrupted-*/interrupted")))

    def test_old_neon_session_never_resumes_in_different_workspace(self):
        self.pipe.quality = "CHANGES"
        self.assertEqual(self.agent.tick(), "repair")
        name = projects.ORDER[0]
        old = self.agent.state["products"][name]
        item = projects.create(self.home, name, self.pipe.fixture.docs, self.pipe.fixture.base, 2, old)
        root = self.home / "projects" / item["id"]
        built, review = projects.prior_submission(root, item)
        self.assertEqual(built.pop("terminal"), records.key(name))
        with patch.object(projects, "prior_submission", return_value=(built, review)):
            with self.assertRaisesRegex(records.Refused, "terminal directory"):
                self.pipe.submit(item, self.invoke)
        self.assertEqual(len(self.calls), 3)

    def test_neon_workspace_rejects_link_and_restores_failed_attempt(self):
        work = self.home / "clean"
        work.mkdir()
        slots = self.home / "game-workspaces"
        slots.symlink_to(self.home / "missing", target_is_directory=True)
        with self.assertRaises(records.Refused):
            with projects.game_workspace(self.home, "one", work, games.NEON):
                self.fail("Unexpected parent link followed")
        slots.unlink()
        with self.assertRaises(providers.Unavailable):
            with projects.game_workspace(self.home, "one", work, games.NEON) as slot:
                (slot / "attempt").touch()
                raise providers.Unavailable()
        self.assertTrue((work / "attempt").exists())
        with projects.game_workspace(self.home, "two", work, games.NEON) as other:
            self.assertNotEqual(slot, other)
        slot.symlink_to(work, target_is_directory=True)
        with self.assertRaises(records.Refused):
            with projects.game_workspace(self.home, "one", work, games.NEON):
                self.fail("Unexpected link followed")

    def test_experimental_game_and_software(self):
        for kind in ["game", "software"]:
            key, item = next((k, v) for k, v in briefs.catalog(projects.ROOT).items() if v["kind"] == kind)
            c = projects.create(self.home, key, self.pipe.fixture.docs, self.pipe.fixture.base,
                                10 if kind == "game" else 11, item=item, game_turn=len(games.ROTATION))
            self.assertEqual("builders" in c, kind == "game")
            if kind == "game":
                self.assertEqual(c["builders"], list(games.ROTATION))
                self.assertEqual(self.pipe.submit(c, self.invoke)["model"], games.NEON)
            else:
                self.assertNotIn("model", self.pipe.submit(c, self.invoke))

    def test_live_labels_use_only_the_allowlist(self):
        c = self.pipe.create()
        records.save(self.agent.state_file, dict(active=c, products={}, history=[], cursor=0))
        path = self.home / "projects" / c["id"] / "phase.json"
        for value in ["private", games.NEON]:
            records.save(path, dict(role="review", model=value))
            data = status.snapshot(self.home, True)
            self.assertNotIn("private", str(data))
            self.assertEqual(data["current"]["phase"], "Independent review")
            self.assertEqual(data["current"].get("builder"), games.LABELS.get(value))


class ClientTests(unittest.TestCase):
    def test_reject_other_codex_model_on_first_and_resume(self):
        sid = str(uuid4())
        events = [dict(type="thread.started", thread_id=sid), dict(type="turn.started"),
                  dict(type="item.completed", item=dict(type="agent_message", text="done")),
                  dict(type="turn.completed")]
        def read(session):
            return builder.extract(io.StringIO("\n".join(map(json.dumps, events))), session, games.ROTATION[1])
        for session in (None, sid):
            for reported in [None, games.ROTATION[1], games.ROTATION[2]]:
                events[0]["model"] = reported
                if reported == games.ROTATION[2]:
                    with self.assertRaises(providers.Unavailable):
                        read(session)
                else:
                    self.assertEqual(read(session)["session"], sid)

    def test_neon_setup_and_tool_free_reflection(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            args = games.neon_command(work, str(uuid4()), True)
            self.assertNotIn("--disable-slash-commands", args)
            self.assertEqual(args[args.index("--mode")+1], "plan")
            self.assertIn("command(*)", json.loads(args[args.index("--settings")+1])["permissions"]["deny"])
            self.assertIn("deny", (work / ".agents/hooks.json").read_text())
            with patch.object(Path, "home", return_value=work):
                (work / ".gemini/antigravity-cli").mkdir(parents=True)
                with patch.object(Path, "symlink_to", side_effect=PermissionError):
                    with self.assertRaises(providers.Unavailable):
                        builder.invoke(work, "build", None, lambda: None, model=games.NEON)

    def test_pin_codex_on_resume(self):
        with tempfile.TemporaryDirectory() as root:
            for model in games.ROTATION[1:]:
                for session in (None, str(uuid4())):
                    with patch.object(builder, "_run", return_value={}) as child:
                        out = builder.invoke(Path(root), "build", session, lambda: None, model=model)
                    self.assertEqual(out["model"], model)
                    args = child.call_args.args[1]
                    self.assertEqual(args[args.index("--model")+1], model)
                    self.assertIn("sandbox_workspace_write.network_access=false", args)
            with self.assertRaises(ValueError):
                builder.invoke(Path(root), "build", None, lambda: None, model="--arbitrary")

    def test_neon_protocol(self):
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            args = games.neon_command(work, None, False)
            for flag in ["--disable-memory", "--disable-slash-commands", "--sandbox", "--no-server"]:
                self.assertIn(flag, args)
            sid = str(uuid4())
            init = dict(event="init", conversation_id=sid, init=dict(model=games.NEON, cwd=str(work),
                        permission_mode="request-review", agent="arcloop-game"))
            tool = dict(conversation_id=sid, state="DONE", step_type="tool", tool_name="run_command",
                        step_index=1, tool_info=dict(output="Command exited with code 0.\n\nCommand output:\nok"))
            step = dict(event="step_update", step_update=tool)
            final = dict(event="result", result=dict(conversation_id=sid, status="SUCCESS", response="done"))
            def parse(*rows, resume=None, reflect=False):
                stream = io.BytesIO(b"".join(json.dumps(r).encode()+b"\n" for r in rows))
                return games.neon_extract(stream, work, resume, reflect)
            self.assertEqual(parse(init, step, final)["succeeded"], 1)
            timed = dict(step, step_update=dict(tool, tool_info=dict(
                output="Duration: 20s\nCommand exited with code 0.\n\nCommand output:\nok")))
            def task(name="manage_task", **params):
                return dict(step, step_update=dict(tool, tool_name=name,
                            step_index=2, tool_info=dict(parameters=params)))
            for field in ["TaskId", "CommandId"]:
                local = task("command_status", **{field: sid+"/task-1"})
                self.assertEqual(parse(init, timed, local, final)["succeeded"], 1)
                for bad_id in [sid+"/task-9", str(uuid4())+"/task-1"]:
                    with self.assertRaises(providers.Unavailable):
                        parse(init, timed, task("command_status", **{field: bad_id}), final)
            for local in [dict(Action="list"), dict(Action="status", TaskId=sid+"/task-1"),
                          dict(Action="kill", TaskId=sid+"/task-1")]:
                result = parse(init, timed, task(**local), final)
                self.assertEqual((result["succeeded"], result["commands"]), (1, 1))
            for foreign in [dict(Action="status", TaskId=sid+"/task-9"),
                            dict(Action="kill", TaskId=str(uuid4())+"/task-1"),
                            dict(Action="schedule"), dict(Action="list", other=True)]:
                with self.assertRaises(providers.Unavailable):
                    parse(init, step, task(**foreign), final)
            for invalid in [dict(tool, tool_name="schedule"), dict(tool, conversation_id=str(uuid4()))]:
                with self.assertRaises(providers.Unavailable):
                    parse(init, dict(step, step_update=invalid), final)
            bad = dict(init, init=dict(init["init"], model="other"))
            for rows in [(bad, step, final), (init, step), (init, step, step, final),
                         (init, final, step), (init, step, dict(final, result=dict(final["result"], status="ERROR")))]:
                with self.assertRaises(providers.Unavailable):
                    parse(*rows)
            with self.assertRaises(providers.Unavailable):
                parse(init, step, final, resume=sid, reflect=True)
            with self.assertRaises(providers.Unavailable):
                parse(init, step, final, resume=str(uuid4()))
            with self.assertRaises(providers.Unavailable):
                parse(init, dict(step, step_update=dict(tool, state="ACTIVE")), final)
