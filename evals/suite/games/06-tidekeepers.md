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

Make the settlement feel worth protecting. Show a hopeful coastal community, the places at risk and how a decision upstream affects the people downstream. Let the player see where water came from, where it is moving and how much pump energy remains.

Water follows terrain. Flow must be able to erode ground and change a later flow path, forming or reshaping a channel or delta. At least two biomes differ in absorption or erosion under comparable conditions. Make the effect of a pump or barrier visible in the water itself. Choose a legible game-scale model. Scientific accuracy is outside the brief.

## A common survival rule

Each scenario starts fresh with three marked community sites, finite building resources and a finite supply of pump energy. Protect at least two sites through 60 settlement updates. These updates measure the simulation independently of rendering speed. The game may run continuously or in turns.

Declare a visible flood threshold for a site. At the end of each update, after water and defenses have acted, count consecutive updates at or above that threshold. A dry or below-threshold update clears the count. Three consecutive flooded updates permanently lose that site for this scenario. Losing a second site ends the attempt immediately, including on update 60. Otherwise, resolve survival after update 60. Show the surviving sites and why any were lost.

## Three fixed challenges

Each range includes both endpoints. The schedule controls incoming water. Water already on the map continues to move between surges.

| Scenario | Incoming water | What the player faces |
| --- | --- | --- |
| First tide | One inlet on updates 1–20 | A low channel leads toward the settlement. Make it possible to redirect the flow with a barrier and see where the diverted water goes. |
| The second surge | The same inlet on 1–15 and 36–50 | Water collects in a basin. Give the player a useful choice between pumping now and saving energy for the second surge. |
| A river changes course | One inlet on 1–40 and a second on 21–50 | Two biomes meet near a fork. Erosion changes a channel during play, changing which sites are threatened. The player can respond to the new route. |

Each scenario must be winnable through ordinary play and must lose at least two sites if left undefended. Keep each starting map, water schedule and resource allowance repeatable across attempts. Use the same simulation and loss rules throughout.

## What you decide

Choose the maps, water volumes, art, settlement stories, pace, defenses and prices. Explain the order of simulation operations, spending and removal rules, what happens when energy runs out and what counts as flooding. The player must be able to place and remove defenses without exceeding the available resources.

## Show it working

Supply a repeatable defense plan and an unattended comparison for each scenario. Record actions by update, the changing water and terrain, the energy spent, when each site was lost and the final outcome. Show one flow change caused by erosion and one caused by the player.
