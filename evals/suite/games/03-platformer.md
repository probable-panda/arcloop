# Platformer

Benchmark ID: `03-platformer`
Status: v1 core contract (frozen)
Track: Classic calibration

## Player goal
Reach the exit of a short side-scrolling level.

## Required behavior
1. Player can move left/right and jump under gravity.
2. Solid platforms stop falling; at least one platform moves.
3. Camera follows the player through a level wider than one screen.
4. Falling out of the level returns the player to a checkpoint.
5. Touching the exit triggers a completion state.

## Primary engineering pressure
Physics, camera, geometry

## Evaluation rules
- Each numbered behavior must have an independently checkable pass/fail test.
- Capture a playable artifact and objective test output.
- Separately record human playtest findings and subjective quality.
- Do not require a particular engine, language, or architecture.
- Any interpretation choices must be recorded before the run and held constant across comparisons.

## Agreed refinement
Include hazards, forgiving jump timing and a satisfying finish. Pixel art, vector, 2.5D or other rendering approaches are free choices.
Apply the shared rubric in `docs/RUBRIC.md`. Finalize exact rules and fixtures before execution.
