"""Only offline clients, synthetic responses and disposable Git stores."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from journal import briefs
from orchestrator import builder, game_models as games, opus, projects, providers, records, status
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

    def test_equal_first_choices_and_distinct_fallbacks(self):
        turn = 0
        for gpt in games.CODEX:
            for expected in [games.NEON, gpt, games.OPUS]:
                choices = games.order(turn)
                self.assertEqual(choices[0], expected)
                self.assertEqual(len(choices), len(set(choices)))
                self.assertEqual(set(choices), {games.OPUS, games.NEON, *games.CODEX})
                for selected in choices:
                    after = games.advance(turn, selected)
                    self.assertNotEqual(games.order(after)[0], selected)
                turn = games.advance(turn, expected)
        self.assertEqual(turn, 0)
        self.assertEqual(games.order(games.advance(2, games.NEON))[0], games.CODEX[1])
        self.assertFalse(games.valid_order(list(reversed(games.LEGACY))))

    def test_opus_repair_and_reflection(self):
        self.agent.state = test_continuous.host.frozen(self.home, self.pipe.fixture.base)
        self.agent.state["game_turn"] = 2
        self.agent.checkpoint()
        self.pipe.quality = "CHANGES"
        self.assertEqual(self.agent.tick(), "repair")
        self.assertEqual(self.agent.state["game_turn"], 3)
        old = self.agent.state["products"][projects.ORDER[0]]
        self.assertEqual(old["result"]["model"], games.OPUS)
        post = next(iter(self.agent.repo.files(self.agent.repo.head(), "journal/posts").values()))
        self.assertIn("The client confirmed Claude Opus 5.6", post)
        repair = projects.create(self.home, projects.ORDER[0], self.pipe.fixture.docs,
                                 self.pipe.fixture.base, 2, old)
        self.pipe.submit(repair, self.invoke)
        self.assertEqual([call[2] for call in self.calls], [games.OPUS, games.OPUS, None]*2)
        self.assertEqual(self.calls[1][1], self.calls[3][1])
        prior = self.home / "projects" / old["id"]
        decision = records.load(prior / "decision.json")
        for edit in [dict(plan="incorrect"), dict(result=dict(decision["result"], model=games.NEON)),
                     dict(result=dict(decision["result"], digest="0"*64))]:
            records.save(prior / "decision.json", dict(decision, **edit))
            with self.assertRaises(records.Refused):
                projects.prior_submission(self.home / "projects" / repair["id"], repair,
                                          legacy={old["id"]: old["plan"]})
        records.save(prior / "decision.json", decision)

    def test_opus_reflection_retry_at_original_path(self):
        calls = []
        def local(work, prompt, sid, guard, **kwargs):
            if kwargs.get("model") == games.OPUS:
                calls.append(work)
                if prompt == projects.RETRO:
                    self.assertEqual(list(work.iterdir()), [])
                    if len(calls) == 2:
                        raise InterruptedError()
                    self.assertEqual(work, calls[0])
            return self.invoke(work, prompt, sid, guard, **kwargs)
        c = projects.create(self.home, projects.ORDER[0], self.pipe.fixture.docs,
                            self.pipe.fixture.base, 1, game_turn=2)
        with self.assertRaises(InterruptedError):
            self.pipe.submit(c, local)
        root = self.home / "projects" / c["id"]
        build = records.load(root / "build.json")
        before = projects.manifest(root / build["work"])
        self.assertEqual(self.pipe.submit(c, local)["model"], games.OPUS)
        self.assertEqual(calls, [calls[0]]*3)
        self.assertEqual(before, projects.manifest(root / build["work"]))

    def test_opus_outage_goes_to_neon(self):
        def unavailable(work, prompt, session, guard, **kwargs):
            if kwargs.get("model") == games.OPUS:
                (work / "product/partial").touch()
                raise providers.Unavailable()
            self.assertFalse((work / "product/partial").exists())
            return self.invoke(work, prompt, session, guard, **kwargs)
        c = projects.create(self.home, projects.ORDER[0], self.pipe.fixture.docs,
                            self.pipe.fixture.base, 1, game_turn=2)
        self.assertEqual(self.pipe.submit(c, unavailable)["model"], games.NEON)

    def test_old_neon_high_plan_and_repair(self):
        c = projects.create(self.home, projects.ORDER[0], self.pipe.fixture.docs,
                            self.pipe.fixture.base, 1)
        root = self.home / "projects" / c["id"]
        plan = dict(records.load(root / "project.json"), builders=list(games.LEGACY))
        records.save(root / "project.json", plan)
        c.update(builders=plan["builders"], plan=records.key(plan))
        self.pipe.quality = "CHANGES"
        result = self.pipe.submit(c, self.invoke)
        self.assertEqual(result["model"], games.NEON_HIGH)
        records.save(root / "decision.json", dict(id=c["id"], name=c["name"], plan=c["plan"], result=result))
        repair = projects.create(self.home, c["name"], self.pipe.fixture.docs, self.pipe.fixture.base, 2, c)
        self.assertEqual(self.pipe.submit(repair, self.invoke)["model"], games.NEON_HIGH)
        self.assertEqual([call[2] for call in self.calls], [games.NEON_HIGH, games.NEON_HIGH, None]*2)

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
                self.assertEqual(c["builders"], list(games.order(0)))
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
    def test_claude_local_command_and_reflection(self):
        sid = str(uuid4())
        for reflect in (True, False):
            work = Path("/tmp/local example/game-workspaces/one")
            args = opus.command(work, sid, reflect)
            for option in ("--restricted", "--strict-mcp-config", "--safe-mode", "--no-chrome"):
                self.assertIn(option, args)
            self.assertEqual(args[args.index("--model")+1], games.OPUS)
            self.assertEqual(args[args.index("--resume")+1], sid)
            self.assertEqual(args[args.index("--tools")+1], "" if reflect else ",".join(opus.TOOLS))
            sandbox = json.loads(args[args.index("--settings")+1])["sandbox"]
            self.assertTrue(sandbox["enabled"] and sandbox["failIfUnavailable"])
            self.assertFalse(sandbox["allowUnsandboxedCommands"])
            self.assertEqual(sandbox["network"]["allowedDomains"], [])
            self.assertIn(str(work.resolve().parent.parent), sandbox["filesystem"]["denyRead"])
            self.assertIn(str(Path.home().resolve()), sandbox["filesystem"]["denyRead"])
            self.assertEqual(sandbox["filesystem"]["allowRead"], [str(work.resolve())])

    def test_pipe_while_sending_large_prompt(self):
        child = ('import sys; sys.stdout.buffer.write(b"x"*1000000); sys.stdout.flush(); '
                 'print(len(sys.stdin.buffer.read()))')
        with tempfile.TemporaryFile() as f, subprocess.Popen(
                [sys.executable, "-c", child], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
            builder._drain(proc, b"y"*80000, f, lambda: None)
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(f.tell(), 1000006)
            f.seek(1000000)
            self.assertEqual(f.read(), b"80000\n")

    def test_opus_event_stream(self):
        sid = str(uuid4())
        def event(kind, **kwargs):
            return dict(type=kind, session_id=sid, **kwargs)
        def assistant(block, model=games.OPUS):
            return event("assistant", message=dict(model=model, content=[block]))
        init = event("system", subtype="init", cwd=str(Path.cwd()), sandbox_enabled=True, model=games.OPUS,
                     tools=list(opus.TOOLS), mcp_servers=[], permissionMode="dontAsk")
        cmd = dict(type="tool_use", name="Bash", id="one", input=dict(command="echo ready"))
        use = assistant(cmd)
        ok = event("user", message=dict(content=[dict(type="tool_result", tool_use_id="one", is_error=False)]),
                   tool_use_result=dict(interrupted=False, stdout="ready", stderr=""))
        text = dict(type="text", text="done")
        answer = assistant(text)
        end = event("result", subtype="success", stop_reason="end_turn", is_error=False, result="done")
        def parse(*events, reflect=False):
            data = io.StringIO("\n".join(map(json.dumps, events)))
            return opus.extract(data, Path.cwd(), sid, reflect)
        out = parse(event("system", subtype="ui_invalidate"), init, use, ok,
                    event("system", subtype="thinking_tokens"), answer, end)
        self.assertEqual((out["commands"], out["succeeded"], out["tools"]), (1, 1, 1))
        interrupted = dict(ok, tool_use_result=dict(ok["tool_use_result"], interrupted=True))
        self.assertEqual(parse(init, use, interrupted, answer, end)["succeeded"], 0)
        denied = dict(tool_name="Bash", tool_use_id="one")
        notice = event("system", subtype="permission_denied", **denied)
        failed = event("user", message=dict(content=[dict(type="tool_result", tool_use_id="one", is_error=True)]))
        self.assertEqual(parse(init, use, notice, failed, answer, dict(end, permission_denials=[denied]))["succeeded"], 0)
        for events in [(use, notice, ok), (use, notice, failed),
                       (use, dict(ok, tool_use_result=dict(ok["tool_use_result"], exitCode=False))),
                       (use, dict(ok, tool_use_result=dict(interrupted=False))),
                       (assistant(dict(cmd, input={})), ok), (dict(use, parent_tool_use_id="child"), ok),
                       (use, assistant(dict(cmd, id="two")), dict(ok, message=dict(content=[
                           ok["message"]["content"][0], dict(ok["message"]["content"][0], tool_use_id="two")])))]:
            with self.assertRaises(providers.Unavailable):
                parse(init, *events, answer, end)
        quiet = dict(init, tools=[])
        self.assertEqual(parse(quiet, answer, end, reflect=True)["tools"], 0)
        with self.assertRaises(providers.Unavailable):
            parse(quiet, use, ok, answer, end, reflect=True)
        for change in (dict(model="other"), dict(cwd="/"), dict(sandbox_enabled=False),
                       dict(session_id=str(uuid4())), dict(mcp_servers=["other"]), dict(tools=["Bash"])):
            with self.assertRaises(providers.Unavailable):
                parse(dict(init, **change), answer, end)
        for invalid in [(use,), (ok,), (use, ok, ok), (use, use), (assistant(text, "other"),),
                        (assistant(dict(cmd, input=dict(run_in_background=True))), ok),
                        (assistant(dict(cmd, name="Agent")), ok), (end,), (dict(answer, session_id=str(uuid4())),)]:
            with self.assertRaises(providers.Unavailable):
                parse(init, *invalid, answer, end)
        for change in [dict(is_error=True), dict(subtype="error"), dict(permission_denials=["error"])]:
            with self.assertRaises(providers.Unavailable):
                parse(init, answer, dict(end, **change))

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
            for model in games.CODEX:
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
            def read(state, path=work.resolve() / 'scratch/verify.mjs', error="file does not exist"):
                info = dict(name='read_file', parameters=dict(Path=str(path)))
                if state == 'ERROR':
                    info['error'] = dict(type='TOOL_ERROR', message=error)
                return dict(step, step_update=dict(tool, state=state, step_index=2,
                                                   tool_name='read_file', tool_info=info))
            active, missing = read('ACTIVE'), read('ERROR')
            result = parse(init, active, missing, step, final, resume=sid)
            self.assertEqual((result['succeeded'], result['commands'], result['tools']), (1, 1, 2))
            self.assertEqual(parse(init, active, missing, final)['succeeded'], 0)
            for rows in [(missing,), (active, missing, missing), (active, read('ERROR', work / 'other')),
                         (active, read('ERROR', error='permission denied')),
                         (read('ACTIVE', '/outside'), read('ERROR', '/outside')),
                         (dict(step, step_update=dict(tool, state='ERROR')),)]:
                with self.assertRaises(providers.Unavailable):
                    parse(init, *rows, final)
            with self.assertRaises(providers.Unavailable):
                parse(init, active, missing, final, resume=sid, reflect=True)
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
