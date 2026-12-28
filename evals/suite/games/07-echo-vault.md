# Echo Vault

Benchmark ID: `07-echo-vault`
Status: v1 core contract (frozen)
Track: Original systems challenge

## Player goal
Explore a procedurally generated ruin and recover an artifact.

## Required behavior
1. A supplied seed reproduces the same map and item placements.
2. Every generated map has a traversable path from entrance to artifact.
3. Inventory supports acquiring and using at least two item types.
4. Save/load restores player, inventory, and generated world state.
5. Artifact retrieval and return to entrance completes the game.

## Primary engineering pressure
Procedural generation, persistence

## Evaluation rules
- Each numbered behavior must have an independently checkable pass/fail test.
- Capture a playable artifact and objective test output.
- Separately record human playtest findings and subjective quality.
- Do not require a particular engine, language, or architecture.
- Any interpretation choices must be recorded before the run and held constant across comparisons.

## Agreed refinement
Authored vision: mysterious echo-haunted shifting ruins. A resonance tool or equivalent reveals hidden paths or mechanisms; meaningful inventory and exploration choices. Agent chooses concrete echo mechanics and visual language.
Apply the shared rubric in `docs/RUBRIC.md`. Finalize exact rules and fixtures before execution.
