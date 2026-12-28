# Exporting a Pong pilot workspace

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
