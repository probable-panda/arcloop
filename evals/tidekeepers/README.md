# Tidekeepers checks

Use the [three scenarios](../suite/games/06-tidekeepers.md) and [common procedure](../suite/README.md). Freeze the build's maps, units, threshold, operations, costs and starting resources before testing. Use identical starts when changing one condition. Compare the same build across targets, since different games can use different maps and water units.

| Core | Exercise | Pass condition |
| --- | --- | --- |
| 1 · Simulation | Replay a defense plan twice, including a run at a different rendering rate. Compare water, terrain, resources and sites after the same update numbers. | The same actions produce the same game state and outcome. Water reaches connected lower ground according to the documented rules. Rendering speed cannot change the verdict. |
| 2 · Barriers | From the same First tide state, compare an open channel with a barrier in its path. Track cells on both sides. Remove the barrier while water remains. | The wet area or downstream depth changes as predicted. Removal changes subsequent flow under the documented rules. |
| 3 · Pumps | Compare a flooded basin with an active and an inactive pump. Continue spending until another powered action is unaffordable. | Pumping removes water and charges the declared amount. After exhaustion the pump provides no free removal. Energy stays nonnegative. |
| 4 · Resources | Place and remove a defense, try an invalid placement, then attempt one beyond the available budget. | Legal actions update the map and balance once. Rejected actions change neither. Repeated removal cannot mint resources. |
| 5 · Survival | For each scenario run the unattended start and the ordinary winning plan. Replay the site histories through the independent rule below. | All three unattended runs lose and all three defended runs win. The game reports the correct sites and terminal update in every run. |

## Independent survival calculation

Start with three intact sites, each with counter zero. Read post-update site depths, ignoring any already lost site. Increment its counter at or above the declared threshold, otherwise reset to zero. Permanently mark a site lost at three. Process all three sites before counting survivors. Fewer than two means immediate defeat. Otherwise update 60 ends in survival.

Exercise these boundaries on traces or through a labeled setup using the real simulation.

| Flooded updates, all other readings below threshold | Expected result |
| --- | --- |
| A on 1–2 and 4–5 | Three survive. The gap breaks the streak. |
| A on 1–3, B on 59–60 | Two survive. A stays lost after draining. |
| A on 1–3, B on 58–60 | Defeat on 60, before awarding survival. |
| A and B on 10–12 | Defeat on 12, even if both drain later. |

## Authored world

Inspect the inlet transitions and the quiet interval between surges. Compare early and late channel geometry at the fork and trace a later change in downstream exposure to erosion. In matched terrain and water conditions, vary only the biome and check absorption or erosion. A texture change alone supplies no evidence of a mechanical effect.

Ask reviewers which threatened site they noticed first, how they predicted a diversion and whether the second surge made them rethink an earlier choice. Preserve their account of the community alongside the measured outcomes.
