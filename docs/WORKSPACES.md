# Starting a game in a fresh workspace

Give each game its own directory and history. Use the ArcLoop checkout for the method, evaluator and run records. Start the builder in a new conversation rooted in the game directory. A new conversation clears chat history. A new directory controls the files in view. Neither by itself restricts filesystem permissions.

For day-to-day work a symlink to a specific workflow or skill can follow edits as the method evolves. For measured work, export the selected files from a single commit. A live symlink could change mid-run, lead back to the evaluator or break on another machine. A worktree of the ArcLoop repository would still expose its history.

## Example for a repeat of the open pilot

From the ArcLoop checkout, record the revision and create an empty directory outside it. The following commands copy the four builder inputs without any prior runs or Git history.

```sh
revision=$(git rev-parse HEAD)
game_dir=$(mktemp -d "${TMPDIR:-/tmp}/arcloop-game.XXXXXXXX")
git show "${revision}:evals/suite/games/01-pong.md" > "$game_dir/01-pong.md"
git show "${revision}:evals/pong/CONTRACT.md" > "$game_dir/CONTRACT.md"
git show "${revision}:evals/pong/PILOT.md" > "$game_dir/PILOT.md"
git show "${revision}:docs/STACK_DECISION.md" > "$game_dir/STACK_DECISION.md"
git -C "$game_dir" init -q
printf '%s\n' "$revision" "$game_dir"
```

Use a durable directory for a game that will live beyond the run. Record the revision, input hashes, initial prompt and allowed tools on the evaluator side. Keep the exported files fixed. Preserve source, builds, evidence and changes to the decision record at handoff.

For comparisons, prepare a separate export per arm. The baseline gets the brief and common contract. Add only the assigned method and task-specific skills to the other arms. Include any required skill references at their original relative paths. Review for missing files, live links, inherited instructions and history before launching. Keep the fixtures, other builds and condition mapping outside the builder's accessible files.

## T3 Code on a local host

Use a fresh project rooted at the exported game directory for each measured builder. T3's ArcLoop project is for work on the method itself. Scope the builder's file access to the game directory and record any limitations. Keep model choice separate from stack choice and hold provider, model and settings constant within a methodology comparison.

The [T3 CLI](https://t3.codes/docs/outside-agents) can register the game directory with `t3 project add` and start a new thread with `t3 thread start`. Specify the provider, model and options, use `--local` in the exported directory and pass the exact prompt on stdin. Save the thread ID and usage evidence outside the game project. Check provider memory and globally installed skills before treating a thread as isolated. A new thread does not guarantee an empty provider profile.
