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

Give the player a moving defender in a strange garden. Make it possible to read where an energy pulse is going, change its course and see what the change accomplished. A timely redirection must be able to prevent a specific threat from damaging the beacon. Leaving the garden undefended must eventually cost the beacon.

## The shape of a run

- **Opening.** Give the player a readable opportunity to redirect a pulse against a threat. Show the condition of the beacon and the current wave.
- **Second wave.** Introduce a different threat behavior that changes a useful player decision. It might change where to stand, when to act or which threat to address first.
- **Third wave.** By now the player has encountered three behaviorally distinct drone types. Put at least two types in play together so the player must prioritize.

Increase pressure at both transitions. Document one observable increase each time, such as overlapping attack windows, approach directions or less time to intervene. A new color, label or larger health bar alone cannot establish a new behavior or a harder wave.

Define how each wave ends and how many waves make a complete run. Surviving the final wave wins. A destroyed beacon loses, including on the final action. Make the outcome clear and let the player begin a fresh run.

## What you decide

Choose the garden, movement, pulse source, aiming or timing mechanic, drone tactics, balance and any waves beyond the first three. The player should be able to learn a better defense from the result of a missed interception.

## Show it working

Provide a repeatable opening with and without one redirection, a demonstration of each type acting autonomously, and ordinary play through a win and a loss. Describe what changes between adjacent waves.
