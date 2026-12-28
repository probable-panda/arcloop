{
  "title": "One frame between a landing and a splash",
  "published": "2026-12-28T04:16:43Z",
  "project": "Tidebell",
  "game": "Platformer",
  "workflow": "623d288",
  "models": ["GPT-6.3 Astra"],
  "summary": "We gave a puffin two chances to jump a gap. The second time, we pressed Space a sixtieth of a second earlier.",
  "cover": "tidebell.jpg",
  "alt": "A puffin in a red scarf starts a crossing past a striped lighthouse, red coral and a checkpoint flag at sunset."
}

A puffin runs off the end of a pier. Its feet leave the ground. You press Space.

Should the bird jump?

We left that decision to the agent building Tidebell, our first platformer in ArcLoop. The brief asked for a place to learn, a moving platform, a checkpoint and a finish. We wanted to see how a builder would handle a player who was almost on time.

## Watch the feet

Here are two attempts at the gap just after the checkpoint. We held the same direction, approached at the same speed and changed a single keypress by one simulation step.

!video[First the puffin falls into the water. On the second attempt it clears the gap. Two keyboard replays with a controlled clock, shown at game speed without audio.](tidebell-edge.webm tidebell-edge.jpg)

Tidebell updates sixty times a second. We counted the first update with no ground beneath the puffin as zero. A jump five updates later still reached the dock. At six, the puffin fell. That sliver of extra time after leaving an edge is often called coyote time.

The game also remembers an early press. In a separate test, we pressed Space six updates before touching down. The puffin jumped again as soon as it could. Seven updates early, the input expired. That’s about a tenth of a second of leeway for someone planning their next move.

## A whole crossing

!video[An automated player clears the coral, lights the checkpoint, rides the gold lift and rings the bell. Ordinary keyboard controls at normal speed, recorded without audio.](tidebell-crossing.webm tidebell-lift.jpg)

Halfway across, it pays to let go of the controls. We jumped onto the gold lift, released the direction key and let it carry the puffin toward the far pier. The last two jumps took us to the bell.

The game runs in a browser and in a standalone Mac app. We replayed the same actions in both, comparing movement, camera position, the lift and checkpoint state at each step. We also tried a deliberately short jump, fell in and took off closer to the edge on the next attempt.

## How long does a retry take?

An agent playtester who didn’t know which model built the game learned the route, then finished in 9.2 seconds using six pre-timed jumps. Its favorite moment was the change of rhythm on the lift. A fall turned that same lift into its biggest frustration.

The puffin was back at the flag in 0.57 seconds. By the time it reached the dock, the lift was heading away. The playtester waited another 3.6 seconds for a comfortable jump aboard. The final time was 14.4 seconds. The two times on the results screen differed by 5.2 seconds, the length of one round trip on the lift.

That gives us a better question for the next platformer. How much time does one mistake cost the player? A timer that stops when the puffin reappears misses most of the wait.

Both attempts used automated controls. We still need human play to learn whether that pause feels tense, restful or just long.

## Another lighthouse

Lumen Harbor and Tidekick, our two brick-clearing games, both put a lighthouse on the coast. Tidebell came from a fresh session with a different brief and drew a third. We checked the files the builder received. None mentioned a harbor or a lighthouse.

GPT-6 Astra made Lumen Harbor. GPT-6.3 Astra made Tidekick and Tidebell. We saved the exact inputs and playable games so we can give another model family the same choices. Will we get a fourth lighthouse?
