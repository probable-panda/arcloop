"""Single-turn, text-only adapters for the signed-in macOS CLIs."""

import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
from uuid import UUID


class Unavailable(RuntimeError):
    """This attempt returned no usable role output. Routing belongs to the caller."""


_TIMEOUT = 900
_GEMINI = "gemini-4-neon-high"
_GUARD = "Use only the supplied text. Never use tools, files or external resources.\n\n"
_AGENT = """---
name: arcloop-text
description: Text-only work from the supplied packet
mainAgent: true
subagent: false
inheritMcp: false
tools: []
---

# Instructions
""" + _GUARD
_HOOK = {"arcloop-deny": {"enabled": True, "PreToolUse": [
    {"matcher": "*", "hooks": [
        {"command": """/usr/bin/printf '%s' '{"decision":"deny","reason":"Text only"}'"""}
    ]}
]}}
_SETTINGS = {
    "allowNonWorkspaceAccess": False,
    "permissions": {"allow": [], "deny": [
        "command(*)", "read_file(*)", "write_file(*)", "read_url(*)", "mcp(*)",
    ]},
}


def _require(condition, reason="unexpected provider response"):
    if not condition:
        raise Unavailable(reason)


def _session(value):
    _require(isinstance(value, str) and len(value) == 36, "invalid provider session")
    parsed = UUID(value)
    _require(parsed.int and str(parsed) == value, "invalid provider session")
    return value


def _gemini_guards(directory, fresh):
    # agy's init lists its entire tool catalog even for an empty agent allowlist.
    root = directory / ".agents"
    agent = root / "agents" / "arcloop-text"
    for folder in (root, agent.parent, agent):
        _require(not folder.is_symlink(), "unsafe provider directory")
        if fresh:
            folder.mkdir(mode=0o700, exist_ok=True)
    for path, expected in ((agent / "agent.md", _AGENT),
                           (root / "hooks.json", json.dumps(_HOOK))):
        if fresh and not path.exists():
            with path.open("x", encoding="utf-8") as stream:
                stream.write(expected)
        _require(not path.is_symlink() and path.is_file() and
                 path.read_text(encoding="utf-8") == expected, "invalid Gemini guard")


def _request(provider, prompt, directory, session):
    text = _GUARD + prompt
    if provider == "codex":
        args = ["codex", "exec", "--json", "--ignore-user-config", "--ignore-rules",
                "--skip-git-repo-check", "--sandbox", "read-only", "--web-search", "disabled",
                "-c", 'approval_policy="never"', "-c", "project_doc_max_bytes=0"]
        for feature in ("shell_tool", "unified_exec", "apps", "hooks", "plugins", "view_image",
                        "image_generation", "browser_use", "computer_use", "memories",
                        "multi_agent_v2", "goals", "shell_snapshot"):
            args.extend(["--disable", feature])
        # Fresh-only switches are rejected by exec resume. The thread retains them.
        args.extend(["resume", session] if session else ["--no-read-memories", "--no-subagents"])
        args.append("-")
    elif provider == "gemini":
        _gemini_guards(directory, session is None)
        # --disable-slash-commands disables plan mode too. Start every packet
        # with a fixed non-command prefix and encode one input event on stdin.
        args = ["agy", "--model", _GEMINI, "--no-server", "--mode", "plan", "--sandbox",
                "--disable-memory", "--settings", json.dumps(_SETTINGS),
                "--output-format", "stream-json", "--input-format", "stream-json"]
        args.extend(["--conversation", session] if session else ["--agent", "arcloop-text"])
        args.extend(["-p", ""])
        text = json.dumps({"event": "user", "message": {"content": text}}) + "\n"
    else:
        # --bare disables keychain/OAuth authentication. Safe mode preserves it.
        args = ["claude", "-p", "--tools", "", "--strict-mcp-config", "--safe-mode",
                "--restricted", "--setting-sources", "project", "--no-chrome",
                "--permission-mode", "dontAsk", "--permission-prompts", "none",
                "--disable-slash-commands", "--prompt-suggestions", "false",
                "--verbose", "--output-format", "stream-json"]
        if session:
            args.extend(["--resume", session])
    return args, text.encode("utf-8")


def _execute(args, data, directory):
    # A global skill can point at a removable volume. From launchd that can
    # block startup on a privacy prompt before the CLI accepts any input.
    # Keep the normal signed-in client store, without inheriting global skills.
    with tempfile.TemporaryDirectory(prefix="client-home-", dir=directory.parent) as tmp:
        client = Path(tmp)
        env = {"HOME": tmp, "PATH": os.environ["PATH"]}
        if args[0] == "codex":
            env["CODEX_HOME"] = str(Path.home() / ".codex")
        elif args[0] == "claude":
            env["CLAUDE_CONFIG_DIR"] = str(Path.home() / ".claude")
        elif args[0] == "agy":
            store = Path.home() / ".gemini/antigravity-cli"
            _require(store.is_dir() and not store.is_symlink(), "missing local Gemini store")
            (client / ".gemini").mkdir(mode=0o700)
            (client / ".gemini/antigravity-cli").symlink_to(store, target_is_directory=True)
        return _communicate(args, data, directory, env)


def _communicate(args, data, directory, env):
    # Never forward API keys, provider overrides or the host's own thread ID.
    proc = subprocess.Popen(args, cwd=directory, env=env, start_new_session=True,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        output, _ = proc.communicate(data, timeout=_TIMEOUT)
        _require(proc.returncode == 0, "provider command failed")
        return output
    finally:
        # A helper may retain an open pipe even if the leader has exited.
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.stdin.close()
        proc.stdout.close()
        proc.wait(timeout=2)


def _codex(events):
    first, start, *items, end = events
    _require(first["type"] == "thread.started" and start["type"] == "turn.started")
    _require(end["type"] == "turn.completed")
    answers = []
    for event in items:
        _require(event["type"] in ("item.started", "item.completed"))
        item = event["item"]
        _require(item["type"] in ("agent_message", "reasoning"), "unexpected Codex tool")
        if event["type"] == "item.completed" and item["type"] == "agent_message":
            if item.get("phase") in (None, "final_answer"):
                answers.append(item["text"])
    _require(len(answers) == 1)
    return first["thread_id"], first.get("model", "unknown"), answers[0], end


def _gemini(events, directory, fresh):
    first, *steps, last = events
    _require(first["event"] == "init" and last["event"] == "result")
    info, result = first["init"], last["result"]
    _require(info["model"] == _GEMINI and Path(info["cwd"]).resolve() == directory)
    _require(info.get("agent", None if fresh else "arcloop-text") == "arcloop-text")
    _require(info["permission_mode"] == "request-review")
    sid = first["conversation_id"]
    for event in steps:
        _require(event["event"] == "step_update")
        step = event["step_update"]
        _require(step["conversation_id"] == sid and step["state"] in ("ACTIVE", "DONE"))
        _require(step["step_type"] in ("user_input", "system_message", "agent_response"),
                 "unexpected Gemini tool")
    _require(result["conversation_id"] == sid and result["status"] == "SUCCESS")
    _require(not result.get("error") and result.get("finished_reason") in (None, "stop"))
    return sid, info["model"], result["response"], result


def _claude(events):
    init, *messages, result = events
    _require(init["type"] == "system" and init["subtype"] == "init")
    _require(init["tools"] == [] and not init.get("mcp_servers"), "Claude tools enabled")
    sid = init["session_id"]
    model = init.get("model", "unknown")
    for event in messages:
        _require(event.get("session_id", sid) == sid)
        if event["type"] == "rate_limit_event":
            _require(event["rate_limit_info"]["status"] in ("allowed", "allowed_warning"))
            continue
        _require(event["type"] == "assistant")
        message = event["message"]
        model = message.get("model", model)
        for block in message["content"]:
            _require(block["type"] in ("text", "thinking", "redacted_thinking"),
                     "unexpected Claude tool")
    _require(result["type"] == "result" and result["subtype"] == "success")
    _require(result["session_id"] == sid and result["is_error"] is False)
    _require(not result.get("permission_denials") and result.get("stop_reason") in (None, "end_turn"))
    return sid, model, result["result"], result


def invoke(provider: str, prompt: str, directory: Path, session: str = None) -> dict:
    """Call once in a private directory dedicated to this role and conversation."""
    started = time.monotonic()
    _require(provider in ("codex", "gemini", "claude"), "unknown provider")
    _require(isinstance(prompt, str) and prompt.strip(), "empty provider prompt")
    try:
        directory = directory.resolve(strict=True)
        marker = directory / ".arcloop-session"
        _require(not marker.is_symlink(), "unsafe session marker")
        if session is None:
            _require(not marker.exists(), "provider directory already in use")
        else:
            _require(marker.is_file() and marker.read_text() == provider + " " + _session(session),
                     "wrong provider session")
        args, body = _request(provider, prompt, directory, session)
        output = _execute(args, body, directory)
        events = [json.loads(line) for line in output.splitlines() if line.strip()]
        for event in events:
            _require(isinstance(event, dict) and not event.get("error") and not event.get("is_error"))
        if provider == "codex":
            sid, model, text, end = _codex(events)
        elif provider == "gemini":
            sid, model, text, end = _gemini(events, directory, session is None)
        else:
            sid, model, text, end = _claude(events)
        _session(sid)
        _require(session is None or sid == session, "provider resumed a different session")
        _require(isinstance(text, str) and text.strip(), "empty provider response")
        _require(isinstance(model, str) and model.strip())
        answer = {"provider": provider, "session": sid, "model": model, "text": text,
                  "seconds": time.monotonic() - started}
        usage = {k: v for k, v in end.get("usage", {}).items()
                 if k.endswith("_tokens") and type(v) is int and v >= 0}
        if usage:
            answer["usage"] = usage
        if session is None:
            with marker.open("x", encoding="ascii") as stream:
                stream.write(provider + " " + sid)
        return answer
    except subprocess.TimeoutExpired:
        raise Unavailable("provider timed out") from None
    except OSError:
        raise Unavailable("provider command or directory unavailable") from None
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        raise Unavailable("invalid provider response") from None
