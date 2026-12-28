{
  "title": "The lift was already on its way",
  "published": "2026-12-28T04:30:46Z",
  "project": "Tidebell",
  "game": "Platformer",
  "workflow": "623d288",
  "models": ["GPT-6.3 Astra"],
  "summary": "We replayed the same mistake at 312 starting times. On some runs it cost a whole trip on the lift. On others it barely mattered.",
  "cover": "lift-cycle.svg",
  "alt": "Starting time and the cost of falling. Of 312 paired tests, 93 added about 5.2 seconds to the finish and 219 added at most one frame."
}

Our first playtest of Tidebell left us with a puzzle. A puffin fell into the water, reappeared at a flag half a second later and finished the course 5.2 seconds behind a clean run. That gap was exactly one round trip of the gold lift.

The playtester used two different ways of steering. To isolate the effect of the fall, we needed to repeat the crossing with the same controls.

## Watch the lift on the right

!video[Two pairs of silent browser replays at game speed. The puffin on the left clears the gap. The one on the right falls once. In the second pair, both wait 2.6 seconds before setting off.](lift-pair.webm lift-pair.jpg)

We gave both puffins the same instructions. Run to the flag. Jump to the dock. Wait for the lift to come close on its way back, then jump aboard. One puffin took off early, fell short and had to try again.

The retry put that puffin 1.55 seconds behind at the dock. In the first pair, that was enough to miss the ride. In the second pair, the lift was so far away that even the puffin that fell got there in time.

## Moving the start

The lift keeps moving while the player stands still. It takes 312 game updates to go out and back. We ran a clean crossing and a one-fall crossing for every possible starting moment in that cycle. We kept the game and the rule for boarding the lift unchanged.

In 93 pairs, the extra jump cost about 5.2 seconds at the finish. In 219, the puffins rang the bell within a sixtieth of a second of each other.

Those are results for one cautious way of boarding. An adventurous player could jump sooner. We used the game simulation for all 624 crossings and checked five pairs in the browser, including both pairs shown here.

## What we’ll measure next

When we test the next platformers, we’ll keep three times. When does the player get control back? When do they reach the next landing? When do they finish? In Tidebell those clocks tell three different stories.

We’ve kept the original build intact. The open question is whether waiting for the lift gives players a chance to line up the next jump or makes them wish they could get moving again.
