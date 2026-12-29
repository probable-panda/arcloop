import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from orchestrator import builder, control, host, projects, providers, records
import test_orchestrator


class Pipeline(unittest.TestCase):
    def setUp(self):
        self.fixture = test_orchestrator.Drills("test_recovery")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.calls = []
        self.quality = "PASS"
        self.agent = self.fixture.go
        self.fixture.grant["products"] = True
        self.agent.build = self.invoke
        self.home = self.fixture.home

    def invoke(self, work, prompt, sid, guard, *, model=None):
        guard()
        name = "review" if prompt == projects.REVIEW else "retro" if prompt == projects.RETRO else "build"
        result = sid or str(uuid4())
        self.calls.append((name, result))
        product = work / "product"
        text = "Private observations"
        if name == "build":
            (product / "core.py").write_text("print(" + str(len(self.calls)) + ")")
            (product / "HANDOFF.md").write_text(text)
        if name == "review":
            self.assertIsNone(sid)
            self.assertTrue((product / "core.py").exists())
            text = json.dumps(dict(correctness="PASS", quality=self.quality,
                                   verified=[1, 2, 3, 4, 5], findings="private findings"))
        n = int(name != "retro")
        return dict(session=result, text=text, succeeded=n, commands=n, seconds=2, **({"model": model} if model else {}))

    def create(self):
        return projects.create(self.home, projects.ORDER[0], self.fixture.docs, self.fixture.base, 1)

    def submit(self, c, call=None):
        return projects.submit(self.home, c, self.agent.guard, call or self.invoke)

    def test_immediate_handoff_and_legacy_delay(self):
        old = host.frozen(self.home, self.fixture.base)
        old.update(next=9e10, cursor=1, history=[dict(id="existing")])
        records.save(self.agent.state_file, old)
        real = self.agent.tick
        def tick():
            if len(self.calls) == 6:
                raise records.Paused()
            return real()
        self.agent.tick = tick
        with self.assertRaises(records.Paused):
            host.continuous(self.agent, self.home)
        s = records.load(self.agent.state_file)
        self.assertEqual(s["history"], old["history"])
        self.assertEqual(s["cursor"], 1)
        self.assertEqual(s["next"], 0)
        self.assertEqual(s["product_count"], 2)
        self.assertEqual(set(s["products"]), set(projects.ORDER[:2]))
        self.assertEqual(self.calls[0][1], self.calls[1][1])
        self.assertNotEqual(self.calls[0][1], self.calls[2][1])
        posts = self.fixture.store.files(self.fixture.store.head(), "journal/posts")
        self.assertEqual(len(posts), 2)
        self.assertNotIn("private findings", str(posts))
        self.assertNotIn("Private observations", str(posts))
        self.assertEqual(self.fixture.store.files(self.fixture.store.head()), self.fixture.docs)

    def test_crash_before_review_summary(self):
        c = self.create()
        self.quality = "CHANGES"
        def interrupt(p, value):
            if p.name == "review.json":
                raise InterruptedError()
            records.save(p, value)
        with patch.object(projects, "save", interrupt), self.assertRaises(InterruptedError):
            self.submit(c)
        self.quality = "PASS"
        self.assertEqual(self.submit(c)["decision"], "repair")
        self.assertEqual(len(self.calls), 3)

    def test_review_cannot_change_snapshot(self):
        c = self.create()
        def altered(work, prompt, session, guard):
            r = self.invoke(work, prompt, session, guard)
            if prompt == projects.REVIEW:
                (work / "product/core.py").write_text("bad")
            return r
        with self.assertRaises(records.Refused):
            self.submit(c, altered)

    def save_decision(self, c):
        result = self.submit(c)
        records.save(self.home / "projects" / c["id"] / "decision.json",
                     dict(id=c["id"], name=c["name"], serial=c["serial"], base=c["base"], plan=c["plan"], result=result))
        return result

    def test_lost_receipt_and_repair(self):
        c = self.create()
        self.quality = "CHANGES"
        c["result"] = self.save_decision(c)
        self.assertEqual(self.submit(c), c["result"])
        self.assertEqual(len(self.calls), 3)
        self.quality = "PASS"
        repair = projects.create(self.home, c["name"], self.fixture.docs, self.fixture.base, 2, c)
        self.assertEqual(self.submit(repair)["decision"], "verified")
        self.assertEqual(self.calls[0][1], self.calls[3][1])
        self.assertNotEqual(self.calls[2][1], self.calls[5][1])
        p = self.home / "projects" / c["id"] / "retro.json"
        records.save(p, dict(records.load(p), text="replacement"))
        with self.assertRaises(records.Refused):
            self.submit(c)

    def test_evidence_only_repair_and_missing_prior(self):
        c = self.create()
        self.quality = "BLOCKED"
        self.assertEqual(self.save_decision(c)["decision"], "blocked")
        revision = projects.create(self.home, c["name"], self.fixture.docs, self.fixture.base, 2, c)
        prior = self.home / "projects" / c["id"] / "review.json"
        verdict = records.load(prior)
        prior.unlink()
        with self.assertRaises(records.Refused):
            self.submit(revision)
        self.assertEqual(len(self.calls), 3)
        records.save(prior, verdict)
        self.quality = "PASS"
        def recheck(work, prompt, sid, guard):
            if prompt in (projects.REVIEW, projects.RETRO):
                return self.invoke(work, prompt, sid, guard)
            self.assertEqual(sid, self.calls[0][1])
            (work / "product" / "HANDOFF.md").write_text("Rechecked on device")
            return dict(text="updated", commands=1, succeeded=1, session=sid)
        self.assertEqual(self.submit(revision, recheck)["decision"], "verified")

    def test_lost_push_and_review_recovery(self):
        push = self.agent.repo.push
        def lose(*a):
            push(*a)
            raise InterruptedError()
        self.agent.repo.push = lose
        with self.assertRaises(InterruptedError):
            self.agent.tick()
        tip = self.fixture.store.head()
        reboot = self.fixture.coordinator()
        reboot.build = self.invoke
        self.assertEqual(reboot.tick(), "verified")
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(self.fixture.store.head(), tip)

    def test_provider_delay_preserves_project_and_other_work(self):
        self.agent.build = lambda *a, **kwargs: (_ for _ in ()).throw(providers.Unavailable())
        self.assertEqual(self.agent.tick(), "provider-delay")
        parked = self.agent.state["parked"]
        self.fixture.tie = True
        self.assertEqual(self.agent.tick(), "defer")
        self.agent.state["project_retry"] = 0
        self.agent.checkpoint()
        self.agent.build = self.invoke
        self.assertEqual(self.agent.tick(), "verified")
        self.assertEqual(self.agent.state["products"][parked["name"]]["id"], parked["id"])

    def test_no_source_and_incomplete_evidence(self):
        c = self.create()
        def missing(work, prompt, session, guard):
            out = self.invoke(work, prompt, session, guard)
            if prompt.startswith(projects.BUILD):
                (work / "product/core.py").unlink()
            return out
        with self.assertRaises(records.Refused):
            self.submit(c, missing)
        def partial(work, prompt, session, guard):
            out = self.invoke(work, prompt, session, guard)
            if prompt == projects.REVIEW:
                out["succeeded"] = 0
            return out
        self.assertEqual(self.submit(c, partial)["decision"], "blocked")

    def test_starter_and_mode_only_edit(self):
        c = projects.create(self.home, "triage", self.fixture.docs, self.fixture.base, 1)
        def chmod(work, prompt, session, guard):
            p = work / "product/app.js"
            p.chmod(0o755)
            (p.parent / "HANDOFF.md").write_text("report")
            return dict(session="fake", text="No changes", succeeded=1)
        with self.assertRaises(records.Refused):
            self.submit(c, chmod)
        self.assertEqual(self.submit(c)["decision"], "verified")
        root = self.home / "projects" / c["id"]
        original, = root.glob("reviewer/*/work/original/app.js")
        self.assertEqual(original.read_text(), (projects.ROOT / projects.STARTER / "app.js").read_text())

    def test_import(self):
        c = self.create()
        self.submit(c)
        s = {"next": 9e10, "history": [{"id": "past"}]}
        with patch.object(control, "HOME", self.home):
            migrated = control.migrate(s, self.fixture.base, c["id"], self.fixture.store)
            self.assertEqual(migrated["active"]["stage"], "prepare")
            self.assertEqual(migrated["active"]["result"]["decision"], "verified")
            self.assertEqual(migrated["active"]["release_base"], self.fixture.base)
            self.assertEqual(migrated["next"], 0)
            self.assertEqual(migrated["history"], s["history"])
            with self.assertRaises(RuntimeError):
                control.migrate(migrated, "head")
            with self.assertRaises(ValueError):
                control.migrate(s, "head", "../outside")

    def test_import_requires_matching_workflow_and_brief(self):
        base = self.fixture.base
        with patch.object(control, "HOME", self.home):
            for i in (1, 2):
                docs = self.fixture.docs.copy()
                if i == 1:
                    docs["docs/WORKFLOW.md"] = "Draft only"
                c = projects.create(self.home, projects.ORDER[0], docs, base, i)
                self.submit(c)
                if i == 2:
                    p = self.home / "projects" / c["id"] / "project.json"
                    records.save(p, dict(records.load(p), name="drafts"))
                with self.assertRaisesRegex(ValueError, "pinned workflow"):
                    control.migrate(dict(product_count=i-1), base, c["id"], self.fixture.store)

    def test_import_cannot_reroll_a_review(self):
        c = self.create()
        self.quality = "CHANGES"
        self.submit(c)
        with patch.object(control, "HOME", self.home):
            migrated = control.migrate(host.frozen(self.home, self.fixture.base), self.fixture.base,
                                       c["id"], self.fixture.store)
        records.save(self.agent.state_file, migrated)
        root = self.home / "projects" / c["id"]
        (root / "review.json").rename(root / "missing.json")
        self.quality = "PASS"
        with self.assertRaises(records.Refused):
            self.agent.tick()
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(self.fixture.store.head(), self.fixture.base)

    def test_invalid_handoff_and_reviewer_input(self):
        c = self.create()
        self.submit(c)
        root = self.home / "projects" / c["id"]
        p, = root.glob("reviewer/*/work/brief.md")
        original = p.read_bytes()
        p.write_text("Changed")
        with self.assertRaises(records.Refused):
            projects.reconcile(root, c)
        p.write_bytes(original)
        response, = root.glob("reviewer/*/response.json")
        raw = records.load(response)
        raw["text"] = json.dumps(dict(json.loads(raw["text"]), verified=[0,1,2,3,4]))
        records.save(response, raw)
        review = root / "review.json"
        records.save(review, dict(records.load(review), verified=[0,1,2,3,4]))
        with self.assertRaises(records.Refused):
            projects.reconcile(root, c)

    def test_retro_tools_and_reviewer_reuse(self):
        c = self.create()
        def edit(work, prompt, sid, guard):
            out = self.invoke(work, prompt, sid, guard)
            if prompt == projects.RETRO:
                out["tools"] = 1
            return out
        with self.assertRaises(records.Refused):
            self.submit(c, edit)
        self.save_decision(c)
        old = self.calls[-1][1]
        revision = projects.create(self.home, c["name"], self.fixture.docs, self.fixture.base, 2, c)
        def reuse(work, prompt, sid, guard):
            out = self.invoke(work, prompt, sid, guard)
            if prompt == projects.REVIEW:
                out["session"] = old
            return out
        with self.assertRaises(records.Refused):
            self.submit(revision, reuse)


class QueueTests(unittest.TestCase):
    def test_catalog_and_priority(self):
        self.assertEqual(projects.PREVIOUS | set(projects.ORDER), set(projects.NAMES))
        self.assertFalse(projects.PREVIOUS.intersection(projects.ORDER))
        ledger = {}
        for number, name in enumerate(projects.ORDER, 1):
            self.assertEqual(projects.choose(dict(products=ledger)), name)
            ledger[name] = dict(serial=number, decision="repair")
        self.assertIsNone(projects.choose(dict(products=ledger, last_kind="project")))
        self.assertEqual(projects.choose(dict(products=ledger, last_kind="method")), projects.ORDER[0])

    def test_no_loop_on_wait_or_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            for terminal in ("waiting-cache", "waiting-pages", "publication-needs-attention"):
                with unittest.mock.patch.object(host.Coordinator, "tick", side_effect=["defer", terminal]) as call:
                    host.continuous(host.Coordinator, Path(tmp))
                    self.assertEqual(call.call_count, 2)

    def test_staged_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            control.stage(root)
            runtime = root / "runtime"
            cmd = "import sys;sys.path.insert(0,sys.argv[1]);from orchestrator import host;print(host.build_id())"
            self.assertEqual(host.build_id(), subprocess.check_output(
                [sys.executable, "-I", "-B", "-c", cmd, str(runtime)], text=True).strip())
            self.assertTrue((runtime / projects.STARTER / "index.html").is_file())
            self.assertEqual(projects.manifest(runtime / projects.STARTER),
                             projects.manifest(projects.ROOT / projects.STARTER))

    def test_pinned_language_packet(self):
        start = projects.start
        item = start.briefs.catalog(start.ROOT)[start.LANGUAGE_ID]
        launch = start.brief(start.LANGUAGE_ID)
        for file in start.LANGUAGE_FILES:
            self.assertEqual(launch.count(start.source(file)), 1)
        self.assertNotIn(item["hypothesis"], launch)
        self.assertNotIn(item["transfer"], launch)
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp).resolve()
            control.stage(home)
            runtime = home / "runtime"
            with patch.object(start, "ROOT", runtime):
                self.assertEqual(start.experimental(item), launch)
                alternate = dict(item, title="Another language trial")
                self.assertNotIn("# Signal Garden", start.experimental(alternate))
                file = runtime / start.LANGUAGE_FILES[1]
                file.write_text(file.read_text() + "Extra condition")
                with self.assertRaisesRegex(ValueError, "reviewed packet"):
                    start.experimental(item)

    def test_resume_overrides_original_working_directory(self):
        with tempfile.TemporaryDirectory() as d:
            work = Path(d).resolve() / "repair"
            work.mkdir()
            with patch.object(builder.subprocess, "Popen", side_effect=OSError) as cli:
                with self.assertRaises(providers.Unavailable):
                    builder.invoke(work, "repair", str(uuid4()), lambda: True)
            args = cli.call_args.args[0]
            self.assertEqual(cli.call_args.kwargs["cwd"], work)
            self.assertLess(args.index("--cd"), args.index("resume"))
            self.assertEqual(args[args.index("--cd")+1], str(work))

    def test_stream_and_workspace(self):
        args = builder.command(None)
        self.assertEqual(args[args.index("--sandbox")+1], "workspace-write")
        self.assertIn("sandbox_workspace_write.network_access=false", args)
        self.assertIn('approval_policy="never"', args)
        stream = [dict(type="thread.started", thread_id=str(uuid4())), dict(type="turn.started"),
                  dict(type="item.completed", item=dict(type="agent_message", text="response")),
                  dict(type="turn.completed")]
        def read(events):
            return builder.extract(io.StringIO("\n".join(map(json.dumps, events))), None)
        self.assertEqual(read(stream)["text"], "response")
        for x in (stream[:3], stream + [stream[2]], stream[:3] + stream[2:], stream[1:]):
            with self.assertRaises(providers.Unavailable):
                read(x)
        tool = dict(type="command_execution", id="cmd1", status="failed", exit_code=False)
        attempt = dict(type="item.completed", item=tool)
        self.assertEqual(read(stream[:2]+[attempt]+stream[2:])["succeeded"], 0)
        for x in (stream[:2]+[dict(type="item.started", item=tool)]+stream[2:],
                  stream[:3]+[attempt]+stream[3:], stream[:2]+[attempt,attempt]+stream[2:],
                  stream[:3]+[dict(type="turn.completed", is_error=True)],
                  stream[:2]+[dict(type="invalid")]+stream[2:]):
            with self.assertRaises(providers.Unavailable):
                read(x)

    def test_revocation_survives_old_grant_restoration(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            proof = dict(build=host.build_id(), passed=["recovery","failover","rollback"])
            records.save(root/"qualification.json", proof)
            grant = dict(run=True, adopt=True, remote=host.REMOTE, qualification=records.key(proof))
            records.save(root/"grant.json", grant)
            with patch.object(control, "HOME", root), patch.object(sys, "argv", ["control", "revoke"]):
                control.main()
            records.save(root/"grant.json", grant)
            self.assertFalse(host.gate(root)["adopt"])
            with self.assertRaises(records.Paused):
                host.gate(root, "previously loaded process")

    def test_refuse_product_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "link").symlink_to(root / "absent")
            with self.assertRaises(records.Refused):
                projects.manifest(root)
