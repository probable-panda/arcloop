# Signal Garden checks

Use the [brief](../suite/games/05-signal-garden.md) and [common procedure](../suite/README.md). Record a repeatable starting state, pulse path, player actions, drone behavior, beacon condition and wave boundaries. For randomness, replay a recorded sequence or the same seed within the build.

| Core | Exercise | Pass condition |
| --- | --- | --- |
| 1 · Redirection | Move the defender. Replay one incoming threat twice from identical conditions, changing only the decision that redirects a pulse. | Trace a pulse's changed path and its effect. The threatened hit damages the beacon in the control and is prevented in the other attempt. |
| 2 · Types | Observe each type approaching or attacking. Record the cue, its action and the response available to the player. | Three types can be distinguished by behavior even without their names or colors. Identify an observable difference for each pair. |
| 3 · Autonomy | Start a wave and give no further input. Observe each type in its own encounter as well. | Drones move toward or attack the beacon on their own. Without defense the beacon can be destroyed. |
| 4 · Escalation | Play the first three waves in sequence. Compare the declared pressure measure at each transition and record when different enemy actions overlap. | Both transitions increase a demonstrable pressure. Wave two changes a player decision. By wave three all three types have appeared and two types are active together. |
| 5 · Endings | Let the beacon fall before the end, then finish the entire declared run with it intact. Exercise a simultaneous final hit if possible. | Destruction loses even on the final action. Survival wins only after the final wave. Each result persists until the player starts again. |

Check the fresh run for the initial beacon condition and no leftover attacks. Keep ordinary wins and losses separate from staged encounters. Ask blind reviewers which cue let them anticipate a shot, when they first changed priorities and whether a missed interception taught them what to try next.
