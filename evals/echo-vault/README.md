# Echo Vault checks

Use the [brief](../suite/games/07-echo-vault.md) and [common procedure](../suite/README.md). Freeze a list of additional in-range seeds before launch and hold it outside the builder packet. Run the same list for each build. Archive the list and any failing seed with the game version.

| Core | Exercise | Pass condition |
| --- | --- | --- |
| 1 · Seed | Start each public and held-out seed in two clean sessions on each target, with a different seed between repetitions. Compare logical snapshots. | Each seed reproduces its map and item placements within the build and across targets. At least two public seeds differ in traversable layout. Games by different builders need not share maps. |
| 2 · Reachability | Inspect the generation guarantee. For each sample, verify an outbound and return route using the game's actual movement, locks, item costs and shifts. | Each sampled journey is legal in both directions, including any required item acquisition. A key behind its own lock or an irreversible shift stranding the artifact fails. |
| 3 · Inventory | Acquire two types, use each and observe the world and inventory before and after. Revisit the pickup locations. | Each use has a distinct gameplay consequence and follows the declared consumption or reuse rules. Used or collected items do not reappear unexpectedly. |
| 4 · Persistence | Perform both cold resumes described below. | Logical state and subsequent action outcomes match the uninterrupted expedition on each target. |
| 5 · Return | Revisit the entrance without the artifact. Retrieve the artifact and stop away from the entrance. Then return carrying it. | Only returning with the artifact completes the expedition. Completion is clearly signaled and occurs once. |

## What to compare

Normalize locations, connectivity, terrain affecting travel, item types and positions, entrance, artifact and mechanisms into a stable order. Include player position, inventory, consumed charges, discoveries, changed passages and progression in save comparisons. Ignore presentation details such as particles and incidental identifiers. Avoid comparing opaque save bytes.

For a shifting ruin, a path through an idealized static map can be impossible during play. Verify routes by replaying legal actions or searching states that include relevant possessions and passage changes. Inspect how generation constructs or validates solvable worlds and handles failed generation. Report sample coverage separately from the all-seeds guarantee. Passing a seed sample alone cannot prove that guarantee.

## Two cold resumes

1. **Before pickup of the artifact.** Reveal a hidden route, use an item and change a passage. Save. Continue long enough to observe the next relevant interaction or shift. Record inputs and simulation timing.
2. **On the way home.** Save away from the entrance with the artifact in inventory. Record the return journey, including completion.

For each branch, retain the save at that point. Close the process or browser session, then reopen the same app or browser origin with the same persistent storage. Load, compare the pre-action snapshot and replay the recorded continuation. If an autosave would replace the branch, use a separate control run from the same seed and actions. Check both targets independently.

Ask blind reviewers how the echo changed a decision, what made a passage shift understandable and what they remembered about the ruin on the way home.
