# Tidekeepers

Benchmark ID: `06-tidekeepers`
Status: v1 core contract (frozen)
Track: Original systems challenge

## Player goal
Protect a coastal settlement from spreading water using pumps and barriers.

## Required behavior
1. Water propagates across a discrete map in repeatable simulation steps.
2. Barriers block or redirect water according to documented rules.
3. Pumps remove water and consume a limited energy budget.
4. Player can place or remove defenses subject to resource limits.
5. Three scenarios have measurable survival outcomes.

## Primary engineering pressure
Resource management, systemic interactions

## Evaluation rules
- Each numbered behavior must have an independently checkable pass/fail test.
- Capture a playable artifact and objective test output.
- Separately record human playtest findings and subjective quality.
- Do not require a particular engine, language, or architecture.
- Any interpretation choices must be recorded before the run and held constant across comparisons.

## Agreed refinement
Authored vision: hopeful coastal community. Require terrain-driven water flow, erosion and evolving channels/deltas, and distinct biome effects on absorption or erosion. Pumps and barriers visibly alter the simulation. Game-scale plausibility, not scientific accuracy.
Apply the shared rubric in `docs/RUBRIC.md`. Finalize exact rules and fixtures before execution.
