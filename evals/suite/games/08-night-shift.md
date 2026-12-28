# Night Shift

Benchmark ID: `08-night-shift`
Status: v1 core contract (frozen)
Track: Original systems challenge

## Player goal
Retrieve a document from a guarded facility using different approaches.

## Required behavior
1. A small facility contains doors, guards, cameras, and power circuits.
2. Guards and cameras generate traceable detection events.
3. At least two distinct viable routes exist: stealth and power disruption.
4. Power interruption affects connected security devices consistently.
5. Document extraction wins; capture produces a failure state.

## Primary engineering pressure
Interacting simulation systems, emergent solutions

## Evaluation rules
- Each numbered behavior must have an independently checkable pass/fail test.
- Capture a playable artifact and objective test output.
- Separately record human playtest findings and subjective quality.
- Do not require a particular engine, language, or architecture.
- Any interpretation choices must be recorded before the run and held constant across comparisons.

## Agreed refinement
Authored vision: quiet tension in a living city block, not just one building. Museum, café, hardware store and optional fourth location; bounded day cycle and handful of NPCs with routines, including museum employees visiting other businesses. At least two cross-location relationships affect the heist. Shared systems and multiple viable solutions; no prescribed architecture.
Apply the shared rubric in `docs/RUBRIC.md`. Finalize exact rules and fixtures before execution.
