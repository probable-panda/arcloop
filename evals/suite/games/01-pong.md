# Pong

Benchmark ID: `01-pong`
Status: v1 core contract (frozen)
Track: Classic calibration

## Player goal
Two paddles and a ball; first to seven points wins.

## Required behavior
1. Both paddles respond to assigned controls.
2. Ball reflects from top/bottom walls and paddles.
3. A missed ball awards exactly one point and resets play.
4. At seven points, gameplay stops and winner is displayed.
5. Restart returns scores and positions to initial state.

## Primary engineering pressure
Input, timing, collision, scoring

## Evaluation rules
- Each numbered behavior must have an independently checkable pass/fail test.
- Capture a playable artifact and objective test output.
- Separately record human playtest findings and subjective quality.
- Do not require a particular engine, language, or architecture.
- Any interpretation choices must be recorded before the run and held constant across comparisons.

## Agreed refinement
Local two-player keyboard play, title and victory screens, clear scoring, restart. Open visual and audio direction.
Apply the shared rubric in `docs/RUBRIC.md`. Finalize exact rules and fixtures before execution.
