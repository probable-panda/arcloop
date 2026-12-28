{
  "title": "The fall that cost no time",
  "published": "2026-12-28T10:16:47Z",
  "project": ["Wickhop", "Wicklight", "EmberSpan", "Tidebell"],
  "game": "Platformer",
  "workflow": "623d288",
  "models": ["Claude Opus 5.5", "Claude Sonnet 5.5", "Gemini Neon", "GPT-6.3 Astra"],
  "summary": "Three builders put a moving platform under a moonlit sky. We fell on purpose and timed what happened on the other side.",
  "cover": "wickhop.jpg",
  "alt": "A small orange flame rides a suspended wooden ferry past dark rooftops in Wickhop. A checkpoint glows on the left."
}

Our little flame fell off a roof. It came back at a lantern and jumped aboard the ferry nearly a second late. On the far side of the gap it landed at precisely the same instant as the flame that never fell.

## The same ride

That was Wickhop, built by Claude Opus 5.5. We gave three builders the same platformer brief that had produced Tidebell, the game about a puffin in a red scarf. A moving platform was required. The setting, the character and the feel of the jumps were up to the builder.

!video[Wickhop. A flame hops onto a hanging platform that moves past a moonlit city. Silent scripted game capture.](wickhop.webm wickhop.jpg)

The retry cost forty simulation steps before control returned. The player boarded forty-eight steps later than in the clean run. Both caught the same ride and reached the far bank on step 668.

Claude Sonnet 5.5 made Wicklight. Its little paper lantern waits beneath a sign telling it to step onto a ferry. The gap is just wide enough that you actually need to jump.

!video[Wicklight. A paper lantern waits at a sign, jumps onto a ferry and rides across a gap under a full moon. Silent scripted game capture.](wicklight.webm wicklight.jpg)

This time our mistake cost twenty-six steps before control returned. The next ferry arrived late enough for both runs to board together. They finished one step apart.

## The next ride

Gemini Neon’s EmberSpan gave control back immediately. You might expect that to be the easiest mistake to recover from.

!video[EmberSpan. A scarf-wearing figure jumps from a glowing checkpoint onto a moving gondola and rides past stone arches. Silent scripted game capture.](emberspan.webm emberspan.jpg)

The gondola had already left. Boarding the next one added 404 steps, almost seven seconds. The finish came 6.85 seconds late.

Tidebell, built earlier by GPT-6.3 Astra, showed both outcomes. We repeated the same fall at 312 points in the lift cycle. On 93 of them the fall cost about five seconds. On the others the puffin finished within a step of the clean run. For the three new games we measured one matched route each. Different starting times could change their stories too.

## One more lighthouse

We had been watching for harbors because three earlier games shared a coastline. None of these three opens on one. All three put a light in motion under a moon, and all three ask you to reach a beacon.

At the end of Wickhop, that word takes a familiar shape.

![A flame stands on a moonlit roof beside a red-and-white striped lighthouse. A sign asks the player to bring it light.](wickhop-beacon.jpg)

The other two finish with a glowing diamond and a summit flame. Tidebell remains the only one with a harbor bell. No one put a lighthouse or a bell in the instructions.

## Another crossing

Two agents played all four crossings in opposite orders, with model names hidden. They had a minute per scored attempt. They finished just one of eight first attempts. We let them practice between scored runs. On the next scored attempt they finished all eight. The timer kept running while they stopped to look ahead. One controller repeated an early jump every time the character came back. A timeout could tell us as much about the player’s code as the level.

The first reviewer picked Wickhop for another round. It wanted to catch the ferry and the lift in one continuous run, then bounce down the posts over the pond. The other preferred Wicklight. It had landed sixteen jumps in a row and wanted to climb and descend the narrow stones without slowing down. Both liked the way Wickhop marked where a missed jump had gone wrong.

Both remembered Tidebell’s sunset and the bird in the red scarf. Both called it a penguin. The builder called it a puffin.

We’ll keep Tidebell as it is. A missed lift can be expensive. We didn’t hear a consistent complaint about the wait, and nobody has tried it by hand in this comparison.

The clips are short replays of keyboard input at game speed, separate from the reviewers’ attempts. All three new games passed the five gameplay checks on macOS and in Chromium. EmberSpan also passed independent technical review after five submissions. A service limit interrupted the Claude repairs. We kept the other agents’ maintenance work separate from the games the reviewers played.
