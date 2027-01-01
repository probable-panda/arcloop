# Optional local session commands

Use these commands when running the [review procedure](../docs/REVIEW.md) on a machine with these clients. Record actual versions and model names with the run. Keep the portable method independent of the client.

## Direct command-line sessions

The Sunwake pilot used Claude Code 2.1.358 and Antigravity CLI 1.6.4 for static second opinions. Each received the same task and selected source in a separate temporary directory with no other project files. Check what the provider may receive and exclude secrets, personal data, unrelated files and earlier verdicts. Scope access on the host. Prompt instructions alone cannot enforce isolation.

For a fresh review, put the task, acceptance criteria and relevant source in `packet.txt`. Run each example from its own directory. Save standard output outside the candidate and check the returned status, content, usage and session identifier. A successful CLI exit can still contain a failed review.

### Claude Code

The [Claude Code CLI](https://code.claude.com/docs/en/cli-reference) supports a single prompt from standard input. This example disables tools and session persistence for a source-only review.

```sh
claude -p --model sonnet --tools "" --permission-mode dontAsk \
  --strict-mcp-config --setting-sources project --no-session-persistence \
  --disable-slash-commands --output-format json < packet.txt
```

### Antigravity

The [Antigravity CLI](https://antigravity.google/docs/cli/headless/) returned a review in print mode with the packet available to the file reader. This uses a different tool configuration from Claude. Record the model requested if the response omits the resolved model.

```sh
agy --model gemini-4-neon-high --mode plan --sandbox --output-format json \
  -p "Read only packet.txt in this temporary directory using the file reader. It contains the complete static review task and input. Answer it directly without further tool calls, editing files, or running any commands."
```

### Builder sessions and retrospectives

For implementation, run a new persistent session in the isolated project with the tools needed for the task. Preserve its ID. The following are proposed session mappings for a follow-up in that same workspace. The pilot exercised builder continuity in Codex. The direct CLI trials covered fresh reviews only.

| Client | Capture from the implementation result | Send the follow-up |
| --- | --- | --- |
| Claude Code | `session_id` from `claude -p --output-format json` with persistence enabled | `claude --resume "$session_id" -p --output-format json < retrospective.txt` |
| Antigravity | `conversation_id` from `agy --output-format json -p "$task"` | `agy --conversation "$conversation_id" --output-format json -p "$retrospective"` |

Use the same model and tool restrictions for the follow-up. Verify the returned ID and continuity. Avoid resuming the most recent conversation by default when multiple tasks run. Start every reviewer without a resume option in a clean copy. Record any provider memory or unverified isolation separately.

## T3 Code on a local host

Read the [cross-machine handoff](../handoffs/T3.md) before choosing a task.

Use a fresh project rooted at the exported project directory for each measured builder. T3's ArcLoop project is for work on the method itself. Scope the builder's file access to the project directory and record any limitations. Keep model choice separate from stack choice and hold provider, model and settings constant within a methodology comparison.

The [T3 CLI](https://t3.codes/docs/outside-agents) can register the project directory with `t3 project add` and start a new thread with `t3 thread start`. Specify the provider, model and options, use `--local` in the exported directory and pass the exact prompt on stdin. Save the thread ID and usage evidence outside the project. Check provider memory and globally installed skills before treating a thread as isolated. A new thread does not guarantee an empty provider profile.

After the work turn finishes, use `t3 thread send` with that thread ID and the [retrospective prompt](../docs/REVIEW.md). Keep the same provider and session. Omit `--fresh` for this follow-up because it clears the context needed for reflection. Start a separate thread from a clean snapshot for each code review, including the pass that verifies a fix.
