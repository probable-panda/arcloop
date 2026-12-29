"""Use the signed-in Claude Code client only for local game work."""
import json
import os
from pathlib import Path

from . import providers
from .game_models import OPUS

TOOLS = ("Read", "Write", "Edit", "Grep", "Glob", "Bash")
REQUIRE = providers._require


def command(work, session, reflect):
    # --restricted confines file tools. Bash needs its own mandatory sandbox.
    settings = {
        "permissions": {"allow": [] if reflect else list(TOOLS[:-1])},
        "sandbox": {
            "enabled": True, "failIfUnavailable": True,
            "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False,
            "network": {"allowedDomains": [], "allowLocalBinding": False},
            "filesystem": {
                "denyRead": [str(Path.home().resolve()), "/Volumes", str(work.resolve().parent.parent)],
                "allowRead": [str(work.resolve())],
            },
        },
    }
    args = ["claude", "-p", "--model", OPUS, "--tools", "" if reflect else ",".join(TOOLS),
            "--strict-mcp-config", "--restricted", "--safe-mode", "--setting-sources", "project",
            "--no-chrome", "--permission-mode", "dontAsk", "--permission-prompts", "none",
            "--disable-slash-commands", "--prompt-suggestions", "false", "--verbose",
            "--output-format", "stream-json", "--settings", json.dumps(settings)]
    if session:
        args += ["--resume", providers._session(session)]
    return args


def extract(stream, work, session, reflect):
    """Count only completed foreground commands from the exact requested conversation."""
    sid = text = None
    commands = succeeded = 0
    pending, seen, denied = {}, set(), {}
    allowed = set() if reflect else set(TOOLS)
    answered = False
    # Reject oversized individual events before decoding them.
    limit = 8 * 1024 * 1024
    while True:
        line = stream.readline(limit + 1)
        if not line:
            break
        REQUIRE(len(line) <= limit)
        if not line.strip():
            continue
        event = json.loads(line)
        REQUIRE(text is None and not event.get("error") and not event.get("is_error")
                and event.get("parent_tool_use_id") is None)
        kind = event["type"]
        if kind == "system" and event["subtype"] == "ui_invalidate":
            continue
        if sid is None:
            REQUIRE(kind == "system" and event["subtype"] == "init")
            sid = providers._session(event["session_id"])
            REQUIRE((session is None or sid == session) and event["model"] == OPUS
                    and Path(event["cwd"]).resolve() == work.resolve()
                    and event["sandbox_enabled"] is True and event["permissionMode"] == "dontAsk"
                    and set(event["tools"]) == allowed and not event.get("mcp_servers")
                    and not event.get("additional_directories"))
            continue
        REQUIRE(event["session_id"] == sid)
        if kind == "system" and event["subtype"] == "thinking_tokens":
            continue
        if kind == "system" and event["subtype"] == "permission_denied":
            token = event["tool_use_id"]
            REQUIRE(token in pending and token not in denied and pending[token] == event["tool_name"])
            denied[token] = pending[token]
            continue
        if kind == "rate_limit_event":
            REQUIRE(event["rate_limit_info"]["status"] in ("allowed", "allowed_warning"))
        elif kind == "assistant":
            message = event["message"]
            REQUIRE(message["model"] == OPUS)
            for block in message["content"]:
                if block["type"] == "tool_use":
                    name, token = block["name"], block["id"]
                    REQUIRE(name in allowed and isinstance(token, str) and token and token not in seen)
                    if name == "Bash":
                        command_text = block["input"].get("command")
                        REQUIRE(isinstance(command_text, str) and command_text.strip()
                                and not block["input"].get("run_in_background")
                                and not block["input"].get("dangerouslyDisableSandbox"))
                    seen.add(token)
                    pending[token] = name
                elif block["type"] == "text":
                    answered = answered or bool(block["text"].strip())
                else:
                    REQUIRE(block["type"] in ("thinking", "redacted_thinking"))
        elif kind == "user":
            # A single tool_use_result cannot establish the exit status of a batch.
            blocks = event["message"]["content"]
            REQUIRE(len(blocks) == 1)
            block = blocks[0]
            token = block["tool_use_id"]
            REQUIRE(block["type"] == "tool_result" and token in pending)
            REQUIRE(token not in denied or block.get("is_error") is True)
            if pending.pop(token) == "Bash":
                commands += 1
                result = event.get("tool_use_result")
                if block.get("is_error") is False:
                    REQUIRE(isinstance(result, dict) and not result.get("backgroundTaskId")
                            and isinstance(result.get("stdout"), str) and isinstance(result.get("stderr"), str))
                    code = result.get("exitCode", 0)
                    REQUIRE(type(code) is int)
                    succeeded += int(result.get("interrupted") is False and code == 0)
        else:
            REQUIRE(kind == "result" and event["subtype"] == "success" and event["is_error"] is False
                    and event["stop_reason"] == "end_turn" and not pending and answered)
            failures = event.get("permission_denials", [])
            REQUIRE(len(failures) == len(denied)
                    and {f["tool_use_id"]: f["tool_name"] for f in failures} == denied)
            text = event["result"]
            REQUIRE(isinstance(text, str) and text.strip())
    REQUIRE(sid and text)
    return dict(session=sid, text=text, commands=commands, succeeded=succeeded, tools=len(seen))


def invoke(work, prompt, session, guard, reflect, run):
    # Claude Code needs the login account's normal home for its existing Max sign-in.
    # Never inherit API keys, provider overrides, or a parent session.
    env = {key: os.environ[key] for key in ("USER", "LOGNAME", "SHELL", "LANG", "TMPDIR") if key in os.environ}
    env["HOME"] = str(Path.home())
    if not reflect:
        prompt += "\nRun checks with foreground Bash commands only. Do not start background jobs."
    return run(work, command(work, session, reflect), prompt.encode(), work.parent, env, guard,
               lambda stream: extract(stream, work, session, reflect))
