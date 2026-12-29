"""Fixed local game builder choices. The catalog and products cannot supply CLI options."""
from contextlib import ExitStack
import json
from pathlib import Path
import re
import tempfile

from . import providers

NEON_HIGH = 'gemini-4-neon-high'
NEON = 'gemini-4-neon-xhigh'
OPUS = 'claude-opus-5-6'
CODEX = ('gpt-6.2-sol', 'gpt-6.1-terra', 'gpt-6.3-astra')
GEMINI = (NEON, NEON_HIGH)
LABELS = {NEON_HIGH: 'Gemini 4 Neon High', NEON: 'Gemini 4 Neon XHigh',
          OPUS: 'Claude Opus 5.6', 'gpt-6.2-sol': 'GPT-6.2 Sol',
          'gpt-6.1-terra': 'GPT-6.1 Terra', 'gpt-6.3-astra': 'GPT-6.3 Astra'}
# One first choice per provider each round. Only Codex changes models between rounds.
ROTATION = tuple(model for gpt in CODEX for model in (NEON, gpt, OPUS))
LEGACY = (NEON_HIGH, *CODEX)


def order(turn):
    first = turn % len(ROTATION)
    return tuple(dict.fromkeys(ROTATION[first:] + ROTATION[:first]))


def valid_order(choices):
    """Earlier signed plans remain verifiable, including their exact failover order."""
    return (any(choices == list(order(i)) for i in range(len(ROTATION)))
            or any(choices == list(LEGACY[i:] + LEGACY[:i]) for i in range(len(LEGACY))))


def advance(turn, model):
    """Advance from the actual occurrence of the builder, including after failover."""
    if model == NEON_HIGH:
        model = NEON
    for i in range(turn, turn + len(ROTATION)):
        if ROTATION[i % len(ROTATION)] == model:
            return (i + 1) % len(ROTATION)
    raise ValueError('Unknown game builder')


DIRECTION = """
Design the playable screen around the action. Decide what the player should notice first.
Use the world, motion, sound, silhouettes and changes in state to show cause and effect.
Avoid landing-page layouts, ornamental dashboards, slogans and text explaining the build.
Keep text that helps the player decide or belongs to the fiction. Make controls discoverable
and accessible. Keep diagnostics, benchmark prose and test controls out of ordinary play.
Inspect a real frame at play size and revise anything that competes with the action.
Choose the visual identity, camera, dimensionality, medium and controls yourself.
"""

# The installed client uses different display and tool names in its event stream.
_TOOLS = ('view_file', 'list_dir', 'write_to_file', 'replace_file_content',
          'multi_replace_file_content', 'grep_search', 'find_by_name', 'run_command', 'command_status')
_EVENTS = {*_TOOLS, 'read_file', 'write_file', 'edit_file', 'search_files', 'list_files', 'manage_task'}
_AGENT = """---
name: arcloop-game
description: Implement a local game
mainAgent: true
subagent: false
inheritMcp: false
tools: %s
---

# Instructions
Work only in the current project. No network, external tools, elevated access, other directories,
subagents, scheduling or edits to tool configuration. Keep scratch files inside scratch/.
Use synchronous run_command for builds and tests. Do not leave background jobs.
"""


def neon_command(work, session, reflect, model=NEON):
    """Use a private new directory for every turn, including a tool-free reflection."""
    agent = work / '.agents/agents/arcloop-game'
    agent.mkdir(parents=True, mode=0o700)
    (agent / 'agent.md').write_text(_AGENT % json.dumps([] if reflect else _TOOLS))
    settings = {'allowNonWorkspaceAccess': False, 'permissions': {'deny': ['read_url(*)', 'mcp(*)']}}
    if reflect:
        settings = providers._SETTINGS
        (work / '.agents/hooks.json').write_text(json.dumps(providers._HOOK))
    args = ['agy', '--no-server', '--disable-memory', '--sandbox',
            '--mode', 'plan' if reflect else 'auto', '--settings', json.dumps(settings),
            '--model', model, '--output-format', 'stream-json', '--input-format', 'stream-json']
    if not reflect:
        args.append('--disable-slash-commands')
    args += ['--conversation', providers._session(session)] if session else ['--agent', 'arcloop-game']
    return args + ['-p', '']


def neon_extract(stream, work, session, reflect, model=NEON):
    require = providers._require
    sid = text = None
    commands = succeeded = tools = 0
    done = set()
    pending = {}
    local_commands = set()
    for line in stream:
        if not line.strip():
            continue
        event = json.loads(line)
        require(text is None and not event.get('error') and not event.get('is_error'))
        if sid is None:
            require(event['event'] == 'init')
            sid = providers._session(event['conversation_id'])
            info = event['init']
            require((session is None or sid == session) and info['model'] == model
                    and Path(info['cwd']).resolve() == work.resolve()
                    and info.get('agent', 'arcloop-game' if session else None) == 'arcloop-game'
                    and info['permission_mode'] == 'request-review')
        elif event['event'] == 'step_update':
            step = event['step_update']
            require(step['conversation_id'] == sid)
            if step['step_type'] in ('user_input', 'system_message', 'agent_response'):
                require(step['state'] in ('ACTIVE', 'DONE'))
                continue
            require(not reflect and step['step_type'] == 'tool')
            name = step.get('tool_name')
            index = step['step_index']
            require(name in _EVENTS and index not in done and (index not in pending or pending[index][0] == name))
            if step['state'] == 'ERROR':
                # A resumed session can look for a scratch file from its previous turn.
                # Count the failed read only as tool use. Command evidence is separate.
                info = step.get('tool_info')
                require(name == 'read_file' and isinstance(info, dict) and info.get('name') == name
                        and info.get('error') == {'type': 'TOOL_ERROR', 'message': 'file does not exist'})
                params = info.get('parameters')
                require(isinstance(params, dict) and isinstance(params.get('Path'), str)
                        and pending.get(index) == (name, params))
                path = Path(params['Path'])
                require(path.is_absolute() and '..' not in path.parts and work.resolve() in path.parents)
                del pending[index]
                done.add(index)
                tools += 1
            elif step['state'] == 'DONE':
                pending.pop(index, None)
                done.add(index)
                tools += 1
                if name == 'run_command':
                    commands += 1
                    local_commands.add(f"{sid}/task-{index}")
                    output = step['tool_info']['output']
                    succeeded += int(bool(re.match(r'^(?:Duration: [0-9.]+s\n)?Command exited with code 0\.(?:\n|$)', output)))
                elif name in ('manage_task', 'command_status'):
                    # The client uses this event for checking a long-running local command.
                    # It is never another command success or permission to schedule work.
                    params = step['tool_info']['parameters']
                    require(isinstance(params, dict))
                    if name == 'command_status':
                        require((set(params) in ({'TaskId'}, {'Action', 'TaskId'})
                                 and params.get('Action', 'status') == 'status'
                                 and params['TaskId'] in local_commands)
                                or (set(params) == {'CommandId'} and params['CommandId'] in local_commands))
                    else:
                        require(params == {'Action': 'list'} or
                                (set(params) == {'Action', 'TaskId'} and params['Action'] in ('status', 'kill')
                                 and params['TaskId'] in local_commands))
            else:
                require(step['state'] == 'ACTIVE')
                pending[index] = (name, step.get('tool_info', {}).get('parameters'))
        else:
            require(event['event'] == 'result')
            result = event['result']
            require(result['conversation_id'] == sid and result['status'] == 'SUCCESS'
                    and not result.get('error') and result.get('finished_reason') in (None, 'stop'))
            text = result['response']
            require(isinstance(text, str) and text.strip())
    require(sid and text and not pending)
    return dict(session=sid, text=text, commands=commands, succeeded=succeeded, tools=tools)


def neon(work, prompt, session, guard, reflect, run, model):
    with ExitStack() as stack:
        try:
            client = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='game-client-', dir=work.parent)))
            if reflect:
                work = client / 'reflection'
                work.mkdir()
            private = client / 'home'
            store = Path.home() / '.gemini/antigravity-cli'
            providers._require(store.is_dir() and not store.is_symlink())
            (private / '.gemini').mkdir(parents=True)
            (private / '.gemini/antigravity-cli').symlink_to(store, target_is_directory=True)
            args = neon_command(work, session, reflect, model)
        except OSError as exc:
            raise providers.Unavailable("Game client setup failed") from exc
        data = json.dumps({'event': 'user', 'message': {'content': prompt}}) + '\n'
        return run(work, args, data.encode(), client, {'HOME': str(private)}, guard,
                   lambda stream: neon_extract(stream, work, session, reflect, model))
