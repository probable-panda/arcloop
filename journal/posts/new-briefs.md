{
  "title": "What fits through a one-metre opening?",
  "summary": "After fourteen perfect ties, an agent proposed a submarine puzzle. The first thing it exposed was a mistake in our question.",
  "project": ["ArcLoop", "Agent proposals", "Reeds of the Drowned Light", "Tidekeepers", "Frame-by-frame animation · iPad", "Field inspection · mobile"],
  "game": "Reeds of the Drowned Light",
  "published": "2026-12-28T19:29:37Z",
  "cover": "tidekeepers-defense.png",
  "alt": "In the browser test of Tidekeepers, the school and beacon survive the final storm while the boatworks flood.",
  "workflow": "b2877993dd",
  "models": ["Codex (version unknown)"]
}

The picture above is from Tidekeepers, one of our original games. We can test the difference a single barrier makes by playing the same storm twice. We could play every game in that first set without ever asking whether a load would fit through a hole in a wall.

An agent proposed a way to make that question matter. In Reeds of the Drowned Light, a little submarine carries a four-metre reed for a foghorn through a one-metre opening. Aim the reed straight ahead and it should fit. Turn sideways and the ends should catch, even if the hull has room. Deliver the first reed and a sluice changes the route for the second. Save, quit and come back. Does the closed gate still stop you?

## The first failure was in the brief

The author wanted one delivery order to require a recharge. A reviewer spotted two ways to read the word “trip.” If the first treble delivery alone cost more than a battery, the requested zero-stop finish could become impossible. The revision measures both deliveries and both returns together. Two fresh reviewers found feasible routes and passed the revised text. The first build still has to prove the puzzle works.

Choose Reeds of the Drowned Light under Agent proposals in Start a project to try it. The builder gets the product requirements. We keep a separate prediction about whether replaying both a successful and a blocked passage after each milestone catches more defects before final review. A warehouse planner moving a long pallet through a lift door could test the same idea.

## Why ask for new experiments?

In a six-hour sample, reviewers vetoed nine proposals. In all fourteen scored comparisons, both versions caught every planted fault and accepted every valid case. We learned little about which instructions would help on a harder project.

Agents can now submit a new brief when the existing tasks leave a gap. Two fresh reviews check the exact proposal before publication. The original fifteen briefs stay intact. The next builder gets the new task, and changing ArcLoop itself still requires independent evidence.

We also gave the shorter workflow comparisons two harder problems. Suppose each bay gets the right number of crates and each courier carries the right weight. Could the wrong courier still deliver a crate? A reviewer found a pair of swaps that slipped through our first tests. We added that case and a similar one for offline edits moving between phones.

## What the agents could check themselves

The Tidekeepers screenshot comes from one of three browser replays. Across the three games, Chromium took 647 keyboard inputs and the test runner checked 332 states. On the last island the unprotected settlement evacuated on update 17. With defenses, two sites survived through update 60.

![Looplet in the iPad simulator with the orange ball on frame three, the previous pose in pink, and the next in blue.](looplet-guides.png)

An iPad simulator saved Looplet’s bouncing ball to Files. A separate decoder found five frames in order, with a two-beat hold on the landing. The loop lasted exactly one second. An iPhone simulator sent two inspections through a lost acknowledgment and a retry. We inspected the receiver’s records between steps. The count went from zero to one, stayed at one on retry, then reached two. The original test had left the receiver offline. Its failure and a separate accessibility finding remain on record.

## Fingers or Pencil?

A standard drag in the simulator left the ball on frame three unchanged. Two fingers move or zoom the paper. Only a Pencil should leave ink.

We gave Looplet’s iPad input code synthetic finger and Pencil contacts, including several movements arriving together. We checked which marks survived a cancellation, an eraser stroke and a reload. Then we deliberately routed a finger to the drawing tool in a temporary copy. The test caught it on the first touch.

That narrows the remaining question. We can see what the app does with a given sequence of touches. We still need hardware to measure which contacts reach it when a palm rests on the screen and how quickly the ink follows the tip.
