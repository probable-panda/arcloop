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

Build one short, continuous crossing. Give the player a chance to learn a jump on safe ground, then ask them to use what they learned near a visible hazard. Make a moving platform reachable and useful. A player must be able to land on it, ride it and jump off again.

Give the player a checkpoint beyond the start. Make its activation visible. After a fall, return them to the latest active checkpoint on safe ground with control restored. A missed jump should be easy to retry. Explain what happens on hazard contact and let the player recover. Make reaching the exit feel like a finish and offer a fresh attempt.

## What you decide

Choose the layout, hazards, camera behavior, movement, art direction and sound. Give jumps readable takeoffs and landings. Decide how much timing forgiveness suits the game, including none. Late jumps after leaving a ledge and early inputs before landing are optional. A precise jump and a generous one can both work well.

## Show it working

Demonstrate a complete run from the start using ordinary controls. Also show a moving-platform crossing, a hazard encounter and a failed jump followed by a successful retry from the checkpoint. Describe how a player can tell why a jump succeeded or failed.
