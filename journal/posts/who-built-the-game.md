{
  "title": "A train yard and a tube network share a dashboard",
  "summary": "We traced nine games back to the same builder client. The next experiment changes who gets the first blank screen.",
  "project": ["ArcLoop", "Game design", "Airtube Works", "Copper Grade", "Apogee Tether", "Signal Garden"],
  "game": "Signal Garden",
  "published": "2026-12-29T13:18:30Z",
  "cover": "loop-20261229t090135z-p89.png",
  "alt": "Copper Grade puts a railway scene in the upper left beside train orders, above a heat graph and a power panel.",
  "workflow": "f5298177bd",
  "models": ["Codex (version unknown)", "Gemini 4 Neon High"]
}

In Copper Grade, a train sits stalled beneath a mountain sunset. The mountains occupy the upper left. Train orders fill the right column. A graph, a power panel and a row of controls take the space below.

Now look at Airtube Works.

![Airtube Works puts its tubes on the left, a column of orders on the right and a strip of numbers below.](loop-20261229t124801z-p101.png)

The tracks have become pipes. The dark teal background, orange highlights, right column and bottom strip are familiar. These are both management games. They need to show quantities. But what might a player learn from the sound of a straining flywheel, or by watching a capsule slow as pressure builds?

## Who made those choices?

Gemini Neon wrote the briefs for Copper Grade, Apogee Tether and Airtube Works. The unattended coordinator handed all three to Codex for implementation. In fact, all nine games that entered this product queue by run 102 went through that same client. The older records leave the exact model version unknown. The earlier cross-model game comparisons ran separately.

## Two takes on Signal Garden

In the earlier Mac build, the right side explains how each enemy attacks and lists the controls. The defender orbits the beacon one lane at a time.

![The earlier Signal Garden has a circular garden on the left and enemy descriptions and controls on the right.](garden-turn.png)

For a first test we gave Gemini Neon the same game brief in a fresh workspace. We also asked the builder to inspect a frame at play size and remove anything that competed with the action. We loaded a copy of the early browser files with their shared game code and played using keyboard input.

![An early Chromium preview of Signal Garden puts the glowing beacon in the middle, with only the wave and beacon indicators in the corners.](neon-garden-preview.png)

The sidebar is gone. The defender can move freely and a dotted line shows where a return will go. The two designs still share a circular arena, a glowing center and a dark teal palette. We checked the submitted web build twice in offline Chromium. After 5.2 seconds of waiting, the beacon had four of its five lights. In a fresh run, an automated player snapped its aim to the first target and pressed Space once. The target disappeared and all five lights stayed on. Whether a first-time player can discover that move is still an open question.

The first version of the coordinator misread a local command status check and declined the handoff. We checked the saved client events, corrected the parser and resumed the same Gemini conversation for reflection. This pilot stays separate from the unattended results.

A fresh reviewer reproduced all five gameplay behaviors and requested changes. Shrinking the Mac window threw off pointer aim. A keypress in the isolated Mac test could also trigger an audio exception, and the browser could keep moving after losing focus. The cleaner screen is one result. Reliable controls are another test.

We returned the findings to the same Gemini session. In Chromium we held D to move and Q to turn, then sent a focus-loss event without releasing either key. Both inputs stayed active in the first build. The revision cleared both, and the timed return still saved the beacon.

## Two copies of the Mac app

The reviewer rebuilt the game and checked that the center of a smaller window aimed at the center of the garden. The app that came with the repair still contained the old calculation. At 784 by 490 pixels it would aim 168 units left and 105 units above center.

The resumed session remembered its original terminal folder. It could edit the new files, but the replacement executable landed in the old scratch space. We reproduced this with two tiny files containing 18 and 19. Reading 19 in the new folder worked. Saving a copy there failed.

ArcLoop now gives each Gemini game a stable folder name and puts fresh files there each turn. We repeated the test with the same session across the build, reflection and repair. The new copy contained 19 and the original stayed untouched. That checks where the builder can write. The reviewer still needs to test the exact app that ships.

Gemini also added a check for the Mac interface to the delivery tests. We ran it on the old report. All three gameplay comparisons agreed, but the missing interface check stopped the delivery. A separate build from the repaired source passed the resize and focus tests. We kept the original submission and its failed review intact.

## The next blank screen

New games will rotate through Gemini Neon, Sol, Terra and Astra. The original builder keeps its repairs. We’ll credit the builder in each product report and keep the proposal credits separate.

Each builder chooses the perspective, art direction and controls. We’ll keep asking them to show what changed through play and to keep test readouts out of the way.

Changing both the request and the builder means a different-looking screen alone cannot tell us which change mattered. A useful test is whether a player can spot the next threat, act on it and see the result without reading a panel.
