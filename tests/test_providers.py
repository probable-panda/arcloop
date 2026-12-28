"""Offline provider protocol and process tests. Never call an account."""

import json
import os
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

from orchestrator import providers


SID = "11111111-2222-4333-8444-555555555555"
OTHER = "aaaaaaaa-2222-4333-8444-555555555555"


def encoded(events):
    return "".join(json.dumps(event) + "\n" for event in events).encode()


def codex():
    return [
        {"type": "thread.started", "thread_id": SID},
        {"type": "turn.started"},
        {"type": "item.completed", "item": {"type": "reasoning", "text": "internal"}},
        {"type": "item.completed", "item": {"type": "agent_message", "phase": "commentary",
                                             "text": "preliminary"}},
        {"type": "item.completed", "item": {"type": "agent_message", "phase": "final_answer",
                                             "text": "done"}},
        {"type": "turn.completed", "usage": {"input_tokens": 4, "secret": "private"}},
    ]


def gemini(directory):
    return [
        {"event": "init", "conversation_id": SID,
         "init": {"model": "gemini-4-neon-high", "cwd": str(directory), "agent": "arcloop-text",
                  "permission_mode": "request-review", "tools": ["catalog"]}},
        {"event": "step_update", "step_update": {"conversation_id": SID,
                                                  "state": "DONE", "step_type": "agent_response"}},
        {"event": "result", "result": {"conversation_id": SID, "status": "SUCCESS",
                                       "response": "done"}},
    ]


def claude():
    return [
        {"type": "system", "subtype": "init", "session_id": SID,
         "tools": [], "mcp_servers": [], "model": "claude-model"},
        {"type": "assistant", "session_id": SID,
         "message": {"content": [{"type": "text", "text": "done"}]}},
        {"type": "result", "subtype": "success", "session_id": SID,
         "result": "done", "is_error": False, "stop_reason": "end_turn"},
    ]


class Providers(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name).resolve()

    def call(self, provider, events, session=None):
        with patch.object(providers, "_execute", return_value=encoded(events)) as execute:
            answer = providers.invoke(provider, "/secret\n--help", self.dir, session)
        args, data, directory = execute.call_args.args
        self.assertNotIn("secret", " ".join(args))
        self.assertIn(b"secret", data)
        self.assertEqual(directory, self.dir)
        self.assertEqual(answer["provider"], provider)
        self.assertEqual(answer["text"], "done")
        self.assertEqual(answer["session"], SID)
        self.assertGreaterEqual(answer["seconds"], 0)
        return args, data, answer

    def test_codex_controls_and_explicit_resume(self):
        args, _, result = self.call("codex", codex())
        self.assertEqual(result["model"], "unknown")
        self.assertEqual(result["usage"], {"input_tokens": 4})
        for flag in ("--ignore-user-config", "--ignore-rules", "--no-read-memories",
                     "--no-subagents", 'approval_policy="never"'):
            self.assertIn(flag, args)
        self.assertEqual(args[args.index("--sandbox") + 1], "read-only")
        self.assertEqual(args[args.index("--web-search") + 1], "disabled")
        self.assertEqual(args[args.index("shell_tool") - 1], "--disable")
        args, _, _ = self.call("codex", codex(), SID)
        self.assertEqual(args[-3:], ["resume", SID, "-"])
        self.assertNotIn("--no-subagents", args)

    def test_agy_guards_and_resume(self):
        events = gemini(self.dir)
        args, body, result = self.call("gemini", events)
        self.assertEqual(result["model"], "gemini-4-neon-high")
        self.assertEqual(args[0], "agy")
        self.assertIn("--no-server", args)
        self.assertIn("--sandbox", args)
        self.assertIn("--disable-memory", args)
        self.assertEqual(args[args.index("--mode") + 1], "plan")
        settings = json.loads(args[args.index("--settings") + 1])
        self.assertIn("read_file(*)", settings["permissions"]["deny"])
        self.assertFalse(json.loads(body)["message"]["content"].startswith("/"))
        self.assertEqual(len(body.splitlines()), 1)
        agent = self.dir / ".agents/agents/arcloop-text/agent.md"
        self.assertIn("tools: []", agent.read_text())
        self.assertIn("deny", (self.dir / ".agents/hooks.json").read_text())
        del events[0]["init"]["agent"]
        args, _, _ = self.call("gemini", events, SID)
        self.assertEqual(args[args.index("--conversation") + 1], SID)
        agent.write_text("changed")
        with self.assertRaises(providers.Unavailable):
            self.call("gemini", events, SID)

    def test_claude_oauth_compatible_restricted_resume(self):
        args, _, result = self.call("claude", claude())
        self.assertEqual(result["model"], "claude-model")
        self.assertEqual(args[args.index("--tools") + 1], "")
        self.assertEqual(args[args.index("--permission-mode") + 1], "dontAsk")
        for flag in ("--strict-mcp-config", "--safe-mode", "--restricted", "--disable-slash-commands"):
            self.assertIn(flag, args)
        self.assertNotIn("--bare", args)
        args, _, _ = self.call("claude", claude(), SID)
        self.assertEqual(args[-2:], ["--resume", SID])

    def test_session_binding_before_send_and_after_response(self):
        self.call("codex", codex())
        with patch.object(providers, "_execute") as execute:
            for provider, sid in [("claude", SID), ("codex", OTHER), ("codex", "--last"),
                                  ("codex", ""), ("codex", None), ("unknown", None)]:
                with self.subTest(provider=provider, session=sid), self.assertRaises(providers.Unavailable):
                    providers.invoke(provider, "prompt", self.dir, sid)
            execute.assert_not_called()
        events = codex()
        events[0]["thread_id"] = OTHER
        with self.assertRaises(providers.Unavailable):
            self.call("codex", events, SID)

    def test_reject_tool_events_even_with_successful_final_output(self):
        c, g, a = codex(), gemini(self.dir), claude()
        c[2]["item"]["type"] = "command_execution"
        g[1]["step_update"]["step_type"] = "view_file"
        a[1]["message"]["content"].append({"type": "tool_use"})
        for provider, events in [("codex", c), ("gemini", g), ("claude", a)]:
            with self.subTest(provider=provider), self.assertRaises(providers.Unavailable):
                self.call(provider, events)

    def test_reject_malformed_incomplete_and_error_events_then_recover(self):
        for stream in [b"secret", b"\xff", b"", b"[]\n", encoded(codex()[:-1]),
                       encoded(codex()).replace(b"done", b" "),
                       encoded(codex()).replace(SID.encode(), b"invalid"),
                       encoded(codex() + [{"type": "error", "error": "secret"}])]:
            with patch.object(providers, "_execute", return_value=stream):
                with self.assertRaises(providers.Unavailable) as error:
                    providers.invoke("codex", "secret", self.dir)
                self.assertNotIn("secret", str(error.exception))
        self.call("codex", codex())

    def test_reject_gemini_and_claude_errors_and_session_changes(self):
        for field, bad in [("status", "ERROR"), ("conversation_id", OTHER),
                           ("error", "secret"), ("finished_reason", "error")]:
            events = gemini(self.dir)
            events[-1]["result"][field] = bad
            with self.subTest(field=field), self.assertRaises(providers.Unavailable):
                self.call("gemini", events)
        for field, bad in [("session_id", OTHER), ("is_error", True), ("subtype", "error"),
                           ("permission_denials", ["Bash"]), ("stop_reason", "max_tokens")]:
            events = claude()
            events[-1][field] = bad
            with self.subTest(field=field), self.assertRaises(providers.Unavailable):
                self.call("claude", events)

    def fake(self, body):
        executable = self.dir / "codex"
        executable.write_text("#!/usr/bin/python3\nimport sys, os, time\n" + body)
        executable.chmod(0o700)

    def test_process_input_and_environment_no_credentials_or_raw_errors(self):
        with patch.dict(os.environ, {"PATH": str(self.dir), "OPENAI_API_KEY": "secret"}):
            with self.assertRaises(providers.Unavailable):
                providers.invoke("codex", "prompt", self.dir)
            self.fake("print('secret', file=sys.stderr)\nsys.exit(1)")
            with self.assertRaises(providers.Unavailable) as error:
                providers.invoke("codex", "prompt", self.dir)
            self.assertNotIn("secret", str(error.exception))
            self.fake("assert 'OPENAI_API_KEY' not in os.environ\n"
                      "assert 'secret' in sys.stdin.read() and 'secret' not in str(sys.argv)\n"
                      f"sys.stdout.buffer.write({encoded(codex())!r})")
            self.assertEqual(providers.invoke("codex", "secret", self.dir)["text"], "done")

    def test_timeout_kills_child_holding_open_output_pipe(self):
        self.fake("if os.fork() == 0:\n"
                  "    time.sleep(0.85)\n"
                  "    open('escaped', 'w').close()\n"
                  "else:\n"
                  "    open('launched', 'w').close()\n")
        with patch.dict(os.environ, {"PATH": str(self.dir)}), patch.object(providers, "_TIMEOUT", .5):
            with self.assertRaisesRegex(providers.Unavailable, "timed out"):
                providers.invoke("codex", "prompt", self.dir)
        self.assertTrue((self.dir / "launched").exists())
        time.sleep(.95)
        self.assertFalse((self.dir / "escaped").exists())

    def test_client_home_is_ephemeral_and_separate(self):
        account = self.dir / "account"
        (account / ".agents/skills").mkdir(parents=True)
        store = account / ".gemini/antigravity-cli"
        store.mkdir(parents=True)
        (store / "existing").write_text("preserve")
        work = self.dir / "job/work"
        work.mkdir(parents=True)
        homes = []
        def inspect(args, data, directory, env):
            temp = Path(env["HOME"])
            homes.append(temp)
            self.assertEqual(temp.parent, directory.parent)
            self.assertNotEqual(temp, directory)
            self.assertFalse((temp / ".agents").exists())
            if args[0] == "codex":
                self.assertEqual(env["CODEX_HOME"], str(account / ".codex"))
            elif args[0] == "claude":
                self.assertEqual(env["CLAUDE_CONFIG_DIR"], str(account / ".claude"))
            else:
                self.assertEqual((temp / ".gemini/antigravity-cli").resolve(), store)
                raise providers.Unavailable()
        with patch.dict(os.environ, {"HOME": str(account)}), patch.object(providers, "_communicate", inspect):
            for command in ["codex", "claude"]:
                providers._execute([command], b"", work)
            with self.assertRaises(providers.Unavailable):
                providers._execute(["agy"], b"", work)
        self.assertTrue(all(not p.exists() for p in homes))
        self.assertEqual((store / "existing").read_text(), "preserve")


if __name__ == "__main__":
    unittest.main()
