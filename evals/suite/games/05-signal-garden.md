# Signal Garden

Benchmark ID: `05-signal-garden`
Status: v1 core contract (frozen)
Track: Original systems challenge

## Player goal
Defend a central beacon from roaming drones by redirecting energy pulses.

## Required behavior
1. Player controls a mobile defender and can redirect pulses.
2. Three enemy types have distinct observable behavior.
3. Enemies pursue or attack the beacon without direct player control.
4. At least three escalating waves occur.
5. Beacon survival wins; destruction loses.

## Primary engineering pressure
Autonomous behavior, navigation, combat

## Evaluation rules
- Each numbered behavior must have an independently checkable pass/fail test.
- Capture a playable artifact and objective test output.
- Separately record human playtest findings and subjective quality.
- Do not require a particular engine, language, or architecture.
- Any interpretation choices must be recorded before the run and held constant across comparisons.

## Agreed refinement
Open creative direction. A strange garden and central beacon, autonomous threats and a meaningful pulse-redirection ability.
Apply the shared rubric in `docs/RUBRIC.md`. Finalize exact rules and fixtures before execution.
