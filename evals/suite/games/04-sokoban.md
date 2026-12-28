# Sokoban

Benchmark ID: `04-sokoban`
Status: v1 core contract (frozen)
Track: Classic calibration

## Player goal
Push crates onto targets in three fixed puzzles.

## Required behavior
1. Grid movement occurs one tile at a time.
2. Crates can be pushed but not pulled or pushed through walls/crates.
3. Undo reverses the last legal move, including crate positions.
4. All crates on targets triggers victory.
5. Three supplied puzzles are solvable and can be reset.

## Primary engineering pressure
Determinism, exact state, undo

## Evaluation rules
- Each numbered behavior must have an independently checkable pass/fail test.
- Capture a playable artifact and objective test output.
- Separately record human playtest findings and subjective quality.
- Do not require a particular engine, language, or architecture.
- Any interpretation choices must be recorded before the run and held constant across comparisons.

## Agreed refinement
Clear state and mistake feedback; open presentation.
Apply the shared rubric in `docs/RUBRIC.md`. Finalize exact rules and fixtures before execution.
