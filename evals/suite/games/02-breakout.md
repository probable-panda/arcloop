# Breakout

Benchmark ID: `02-breakout`
Status: v1 core contract (frozen)
Track: Classic calibration

## Player goal
Destroy all bricks using a bouncing ball and a paddle.

## Required behavior
1. A fixed level contains 24 bricks arranged in four rows.
2. Ball collision removes exactly one hit point from the struck brick; all bricks have one hit point.
3. Player begins with three lives; losing a ball consumes one life.
4. Clearing all bricks wins; losing all lives ends the game.
5. Restart recreates the initial brick layout and life count.

## Primary engineering pressure
Many-object collision, transitions

## Evaluation rules
- Each numbered behavior must have an independently checkable pass/fail test.
- Capture a playable artifact and objective test output.
- Separately record human playtest findings and subjective quality.
- Do not require a particular engine, language, or architecture.
- Any interpretation choices must be recorded before the run and held constant across comparisons.

## Agreed refinement
Require readable scoring, level clear and game-over feedback. Open creative direction.
Apply the shared rubric in `docs/RUBRIC.md`. Finalize exact rules and fixtures before execution.
