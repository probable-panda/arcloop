# ArcLoop Game Evaluation Ladder v1

Status: LOCKED core benchmark contracts, 2026-12-27.

Four classic calibration games followed by four original systems challenges:
1. Pong
2. Breakout
3. Platformer
4. Sokoban
5. Signal Garden
6. Tidekeepers
7. Echo Vault
8. Night Shift

## Freeze policy
Game identities, player goals and numbered required behaviors are immutable for v1 comparisons. Changes to them require a new benchmark version. Save every completed run against its original inputs. Version the refinements below the core separately by Git revision.

## Preparing a comparison

Keep the existing [Pong](../pong/README.md) and [brick-clearing](../breakout/README.md) procedures. For games 03–08, append the [shared delivery requirements](GAME_DELIVERY.md) to the selected brief. Keep the independent checks outside the builder workspace.

| Builder brief | Coordinator checks | What stays open |
| --- | --- | --- |
| [Platformer](games/03-platformer.md) | [Crossing and recovery](../platformer/README.md) | Movement, jump forgiveness, layout and presentation |
| [Sokoban](games/04-sokoban.md) | [Puzzle solutions and undo](../sokoban/README.md) | Teaching, feedback and presentation |
| [Signal Garden](games/05-signal-garden.md) | [Defense and escalation](../signal-garden/README.md) | Drone tactics, redirection and balance |
| [Tidekeepers](games/06-tidekeepers.md) | [Three settlement scenarios](../tidekeepers/README.md) | Terrain, pacing, water model and defense costs |
| [Echo Vault](games/07-echo-vault.md) | [Seeds, return paths and saves](../echo-vault/README.md) | Generation, resonance and exploration |
| [Night Shift](games/08-night-shift.md) | [Two routes through one block](../night-shift/README.md) | Routines, relationships, circuits and route design |

Run the following from the repository root. Set `game` to the filename stem from the table. Use one pinned revision for all inputs in the comparison. Give each builder a fresh copy of the resulting workspace and an empty product directory.

```sh
set -e
game=03-platformer
revision=$(git rev-parse HEAD)
workspace=$(mktemp -d "${TMPDIR:-/tmp}/arcloop-game.XXXXXXXX")
git archive "$revision" docs | tar -xf - -C "$workspace"
test -s "$workspace/docs/WORKFLOW.md"
git show "${revision}:evals/suite/games/${game}.md" > "$workspace/brief.md"
printf '\n' >> "$workspace/brief.md"
git show "${revision}:evals/suite/GAME_DELIVERY.md" >> "$workspace/brief.md"
mkdir "$workspace/product"
printf '%s\n' "$revision" "$workspace"
```

> Apply ArcLoop at `docs/` to build the product in `brief.md` end to end.

Before launch, archive the input bytes, hashes, goal, coordinator checks, additional held-out cases, host versions, allowed resources and reviewer assignments. Keep these records outside the export. Use the same Mac, browser, viewport and input devices across arms. Compare actions by intent using each game's documented controls. A different binding or art style carries no penalty. Follow the [model comparison procedure](../MODEL_COMPARISONS.md) when varying the model.

Report each of the five core checks separately on each target. All five must pass for a core pass. Report refinement requirements, delivery gaps and independent correctness and quality verdicts separately. Require demonstrated outcomes for a complete delivery. Mark missing evidence unverified. Use ordinary play for completion claims and label assisted checks. A recording alone cannot establish correct behavior.

Have fresh reviewers try anonymous browser builds in varied order and record their impressions independently before seeing design notes or model identities. Ask what they learned, which game they would replay and why, including the strongest argument against their choice. A tie is valid. Keep agent impressions distinct from human playtests and functional results.

## Evaluation
- Fresh isolated agent context and workspace per run.
- Matched model, tool access, budgets, and platform across compared conditions.
- Objective correctness scored independently from subjective playability and aesthetics.
- Record tokens, tool calls, retries, wall time, interventions, artifacts, and failures.
- Preserve all methodology versions, test traces, and retrospective reports.
- Run a no-method baseline, ArcLoop v0, and later revisions; repeat trials before claiming improvement.
- Maintain separate held-out variations to detect overfitting.
- Later add cross-platform, multiplayer, and non-game transfer tracks rather than distorting the eight core specs.

Refinements describe the intended experience around the locked behaviors. Before a measured run, confirm the task-specific fixtures and record any remaining interpretations identically for all arms.
