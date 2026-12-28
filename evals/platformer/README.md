# Platformer checks

Use the [brief](../suite/games/03-platformer.md) and [common procedure](../suite/README.md). Identify a takeoff edge, a moving surface, a hazard, the checkpoint and the exit in each build. Save positions and inputs so another reviewer can repeat the route.

| Core | Exercise | Pass condition |
| --- | --- | --- |
| 1 · Movement | Walk both ways on level ground. Jump from rest and while moving. | Horizontal travel follows input. A jump rises, peaks and falls back under gravity. |
| 2 · Surfaces | Land on a fixed platform, then on the moving one. Release movement while it travels and jump off. | Both support the player without falling through. The moving platform carries the rider and permits departure. |
| 3 · Camera | Capture the starting view. Advance to ground beyond its far edge, then backtrack where possible. | The world spans more than one viewport. The camera follows progress and keeps the player in view during traversal. |
| 4 · Recovery | Activate the later checkpoint. Fall beyond the level twice. Move and make a successful jump after returning. | Each fall returns the player safely to the active checkpoint with control, without an immediate repeat fall. |
| 5 · Finish | Travel from the start without shortcuts, stop short of the exit, then touch it. | Play continues before contact. Contact shows completion and ordinary movement cannot accidentally start a new run. |

Also check that the hazard is visible before contact, its stated effect occurs and recovery is possible. Start a fresh attempt after completion and verify the starting checkpoint is active.

## Comparing feel

Repeat a jump from the same approach. Vary the press just before and just after stepping off a ledge, then just before landing. Record the timing and what the game did. Compare consistency, readable feedback, time to retry, camera behavior and whether a second attempt felt informed. No timing window, specific technique or successful late jump is required. Assess the finish separately from the exit trigger.

The [Tidebell pilot](PILOT_001.md) records one builder’s choices. Keep the report and playtest evidence outside future builder inputs.
