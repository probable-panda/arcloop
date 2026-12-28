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

Make a mysterious ruin that answers the player. A resonance tool or equivalent reveals a path or mechanism that was hidden. Give the player a reason to act on that discovery. Let something in the ruin shift in a way that changes a traversal or exploration decision. Keep the trip home part of the adventure.

## Repeatable expeditions

Accept decimal seeds from `0` through `2147483647`. Use `0`, `17`, `104729` and `2147483647` as public examples. Starting fresh with the same seed and game version must reproduce the playable map, entrance, artifact, mechanisms and item types and locations on both platforms. At least two example seeds must produce different traversable layouts. Cosmetic variation alone is insufficient.

Every generated starting state must admit a legal journey to the artifact and back to the entrance. Account for locked paths, consumed items and changing passages. The player must be able to recover from a required shift without losing the only route home. Explain how generation guarantees a viable journey beyond the four examples.

Place at least two types of usable inventory item. Each must have a distinct effect that matters to exploration. Show what the player has, what using an item changed and how to recognize the route back. Reaching the entrance empty-handed or collecting the artifact alone does not finish the game.

## Leaving and returning

Allow the player to save, quit the application or close the browser, reopen it on the same device and resume. Preserve position, inventory and charges, collected and remaining items, artifact ownership, discoveries, changed passages and any state governing the next shift. A resumed expedition must continue from that point without duplicating pickups or undoing choices. Save transfer between platforms is optional.

## What you decide

Choose the ruin's structure, presentation, items, resonance effects, shift rules, pacing and how players save. Provide a reproducible way to supply a seed and observe the logical world state without revealing hidden information in ordinary play.

## Show it working

Demonstrate one complete expedition with ordinary controls. Show a reveal, a shift, two distinct item uses and two cold resumes, one after changing the world and one while carrying the artifact. Compare the next action after loading with the same action in uninterrupted play.
