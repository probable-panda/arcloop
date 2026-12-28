# Comparing original brick-clearing games

The [first pair report](PAIR_001.md) records the two implementations, independent checks and blind replay preferences. Keep it outside the builder export.

The [second game brief](../suite/games/02-breakout.md) keeps five fixed outcomes. Append the [creative supplement](CONTRACT.md) for a builder. Keep the checks below with the evaluator. Aiming, pacing, scoring values and presentation are intentional design choices for each model. Never show a candidate the earlier games or the reviewers' preferred solutions.

## Save one reusable input

Run from a checkout of the selected ArcLoop revision. Keep the same archive for future versions. The two parts form one brief, and the portable workflow supplies the shared rubric.

```sh
set -e
revision=$(git rev-parse HEAD)
workspace=$(mktemp -d "${TMPDIR:-/tmp}/arcloop-bricks.XXXXXXXX")
git archive "$revision" docs | tar -x -C "$workspace"
git show "${revision}:evals/suite/games/02-breakout.md" > "$workspace/brief.md"
printf '\n' >> "$workspace/brief.md"
git show "${revision}:evals/breakout/CONTRACT.md" >> "$workspace/brief.md"
printf '%s\n' "$revision" "$workspace"
```

Give each fresh builder a copy and an empty product directory. Use the same goal each time.

> Apply ArcLoop at `docs/` to build the product in `brief.md` end to end.

## Independent functional checks

Inspect the actual build as well as its test interface. Record how to observe the state on each build. An evaluator can translate the same check to different controls and coordinate systems. Verify that a diagnostic mode uses the shipped simulation. Preserve inputs and observations.

| Core behavior | Exercise | Required observation |
| --- | --- | --- |
| Fixed field | Begin twice. Capture all initial positions. | The same 24 destructible bricks are present in four rows on each start. |
| One hit point | Strike a single isolated brick and revisit its former position. Repeat at an edge. | One contact removes the struck brick. It cannot take a second hit. Record how simultaneous contacts work. |
| Three lives | Clear a brick and let one ball go out. Inspect the state before the next miss. | The game begins with three lives. One loss costs exactly one life. |
| Both endings | Start with one brick and one life. Separately hit the brick and lose the ball. Continue sending gameplay inputs. | Clearing the last brick wins. Losing the last life ends play. Each outcome is recognizable and remains final until a new round. |
| Restart | Restart during play and after each ending. | Initial positions, 24 bricks, three lives and starting score return. |

Read the score during play and check that scoring follows the game's documented rules. Check that a player can discover the controls and distinguish both endings. Preserve rendering, input and play evidence for each active platform. Record missing coverage explicitly.

## What makes another round appealing?

First use the anonymous playable build without design notes. Give reviewers equal play opportunities on the same target. Include ordinary play from a fresh start and a late-game attempt with a single brick remaining. Keep assisted setups separate from unaided play. Record the reviewer's input method, attempts and outcomes.

- **Agency.** What could the player do deliberately? Describe an attempted shot, what happened and whether the player could learn from it. Aiming by contact point has no special standing.
- **Pacing.** When did a quiet stretch turn into anticipation or frustration? Record an example from the opening and the last few targets.
- **Feedback.** Could the player connect an action to a hit, miss or lost life? Note whether effects helped or obscured the action.
- **Replay appeal.** Which version would the reviewer play again, if either? Give a concrete reason and the strongest counterexample. A tie or no preference is useful evidence.

Record each judgment independently before discussion. Apply the [shared rubric](../../docs/RUBRIC.md). Keep factual observations, subjective impressions and human feedback distinct. Return counts, time to clear and automated success provide context. None is a substitute for enjoyment. An agent can assess the experience without a human review stop. Label its impressions as agent observations.

## Compare releases

Follow the [model comparison procedure](../MODEL_COMPARISONS.md). Preserve a short clip of the same situations for every game, including starting play, a deliberate attempt at a target, a miss and the endgame. Once blind judgments are saved, show which version made each game and explain the most noticeable differences in ordinary language.
