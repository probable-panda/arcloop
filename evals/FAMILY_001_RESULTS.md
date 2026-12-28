# Two briefs, six new games

28 December 2026 UTC · [Frozen protocol](FAMILY_001.md) · [Board footage](https://probable-panda.github.io/arcloop/moonlit-lanterns/) · [Crossing footage](https://probable-panda.github.io/arcloop/when-the-ferry-leaves/)

Six assignments produced six playable games. Each met all five gameplay checks on both hosts. **Zero of six first submissions passed both technical reviews. Two of six passed after revision by the assigned builder.** We could play a finished-looking game even when its verification tools could give a false result or damage earlier evidence.

## What counted as delivery

We unpacked the same ten pinned inputs per task into separate workspaces. The three model options ran at high effort through Antigravity CLI 1.6.4 on one Apple silicon Mac with macOS 26.6.2. The returned model labels were `claude-opus-5-5-high`, `claude-sonnet-5-5-high` and `gemini-4-neon-high`. Some builder environments could run WebKit but lacked access to Chrome or the windowed app. Independent checks used the shipped macOS apps and Chrome for Testing 159.0.8154.6. We did no human testing.

Each revision had a retrospective with its builder and an independent fresh review. The table identifies the last submitted archive for each assignment by revision and ZIP SHA-256 prefix. The counts show [crossing](platformer/README.md) or [board](breakout/README.md) requirements met on that revision. A delivery also needed reproducible verification and passes on both correctness and code quality.

| Game | Builder | Revision | ZIP | Mac | Web | Delivery and example review finding |
| --- | --- | ---: | --- | ---: | ---: | --- |
| Wickhop | Claude Opus 5.5 | 1 | `60be91695f` | 5/5 | 5/5 | Changes required. Backtracking could contradict the active checkpoint. A capture could delete existing output. |
| Wicklight | Claude Sonnet 5.5 | 2 | `fd1f7b48ce` | 5/5 | 5/5 | Changes required. Failed report writes could leave a success summary. A failed directory read could cost the operator a file. |
| EmberSpan | Gemini Neon | 5 | `d41317f86d` | 5/5 | 5/5 | Passed. Earlier replays omitted title-screen waiting, enough to turn a three-fall run into a clean win. |
| Emberwake | Claude Opus 5.5 | 1 | `b9a6f7486d` | 5/5 | 5/5 | Changes required. Browser shutdown could break the check and interrupted recordings could claim success. |
| Lanternfall | Claude Sonnet 5.5 | 2 | `0bcf795dc9` | 5/5 | 5/5 | Changes required. The Mac export failed on the temporary file suffix. A separate check counted timing buffers as frames. Manual clock stepping could set an ordinary best score. |
| Kilnspark | Gemini Neon | 2 | `7c6cecd3fd` | 5/5 | 5/5 | Passed. The first revision had conflicting Enter actions on focused controls, a timing fault in its assisted straight serve and inconsistent deployment metadata. |

A service limit interrupted the Claude sessions. The original sessions resumed once, then a second limit prevented further repairs. We kept incomplete work separate and froze the latest reviewed submissions, including all four with changes required on both dimensions. Every game remained eligible for ordinary play. Subsequent maintenance by other agents uses new copies and cannot change these results. The providers had unequal opportunities for correction. The [earlier board pair](breakout/PAIR_001.md) and [Tidebell](platformer/PILOT_001.md) also used a different client. One product per combination cannot establish a model ranking.

We found [inconsistent macOS minimum versions](macos/PILOT_001.md) in four first submissions. An app running here tells us little about older Macs. The workspaces had separate instructions and directories on a shared host. The Wickhop builder issued a command to clear a fixed temporary path without checking for existing contents. We observed no loss and do not know its previous state. Subsequent work used private scratch directories.

## Blind play

Each task had two new agent reviewers. One played in the order below and the other in reverse. They could see game titles and controls. We withheld model identities, previous findings and the other reviewer’s opinions. Each tried every game from a fresh start, could practice between runs, then made one scored learned attempt. We kept every valid timeout. Time includes observation, input decisions and host delays. We used normal browser time at 1280 × 860 and separate deterministic runs for the timing probes below.

The tables give elapsed seconds to completion, or a timeout, with **retries in parentheses**. A retry is a life lost or a return to a checkpoint or start after a fall or hazard. None of the replays, timed probes or assisted setups contributes to these totals.

### Brick clearing

The first order was Tidekick, Kilnspark, Lumen Harbor, Lanternfall, Emberwake. Both reviewers read the ball position, aimed with pointer offsets and served with Space. Both used the normal clock with state-guided control. Neither needed a fixed replay or a last-brick setup to finish. They cleared all 10 first attempts and all 10 learned attempts within 120 seconds. No scored lives were lost. There were no invalid attempts. Each reviewer also ran a separate last-target setup and a deliberate miss on each game, 20 unscored exercises in all.

| Product | Reviewer 1 first | Learned | Reviewer 2 first | Learned | Finished |
| --- | ---: | ---: | ---: | ---: | ---: |
| Emberwake | 39.7 s (0) | 40.8 s (0) | 45.8 s (0) | 40.6 s (0) | 4/4 |
| Lanternfall | 30.8 s (0) | 27.8 s (0) | 33.2 s (0) | 35.6 s (0) | 4/4 |
| Kilnspark | 43.9 s (0) | 37.7 s (0) | 36.5 s (0) | 36.2 s (0) | 4/4 |
| Lumen Harbor | 59.2 s (0) | 60.1 s (0) | 62.5 s (0) | 61.2 s (0) | 4/4 |
| Tidekick | 41.8 s (0) | 46.2 s (0) | 48.6 s (0) | 52.0 s (0) | 4/4 |

Reviewer 1 wanted to replay Emberwake to try the opposite launch angle after a five-hit run. Lanternfall’s nine-hit chain and clear points were a close alternative. Reviewer 2 chose Kilnspark for a bank off the left side that led to five hits, with Emberwake second. That exact sequence occurred once, so the contribution of luck is unclear. Aiming from the game state gave both agents an advantage over someone following the ball by eye.

### Platformer

The first order was EmberSpan, Wicklight, Wickhop, Tidebell. Both observers used ordinary keys with feedback from screenshots and read-only state. The clock kept running while they considered their next action. One reviewer spent roughly 26 seconds at a checkpoint between observations and the next action in Wickhop. Its 60-second timeout is real but weak evidence of difficulty. We retained a separate failed launch where an observer’s own logger crashed 96 milliseconds in, before movement. The corrected logger ran the replacement discovery attempt.

| Product | Reviewer 1 first | Learned | Reviewer 2 first | Learned | Finished |
| --- | ---: | ---: | ---: | ---: | ---: |
| Wickhop | Timeout (15) | 22.9 s (0) | Timeout (3) | 23.0 s (0) | 2/4 |
| Wicklight | Timeout (7) | 23.5 s (0) | Timeout (3) | 23.6 s (0) | 2/4 |
| EmberSpan | Timeout (13) | 46.6 s (1) | Timeout (9) | 12.7 s (0) | 2/4 |
| Tidebell | Timeout (13) | 9.2 s (0) | 29.3 s (0) | 9.0 s (0) | 3/4 |

The reviewers finished 1/8 first attempts and 8/8 learned attempts within 60 seconds. Overall 9/16 crossings finished. Only one learned attempt included a retry. We excluded eight practice runs and four passive title previews. No scored result disagreed with the terminal state. Repeated early jumps in Tidebell and holding movement through respawns in EmberSpan inflated the retry counts. These observations mix route learning, controller design and decision latency.

Reviewer 1 picked Wickhop for the ferry, vertical lift and pond posts. The flat approach to the lighthouse and waits between rides weighed against it. Reviewer 2 preferred Wicklight’s closely spaced stones and the prospect of making all 16 jumps without breaking stride, despite confusing advice after a ferry miss. Both praised Wickhop’s recovery guidance. The second reviewer would pick it for learning. Both found Tidebell the most memorable scene.

## What a missed jump cost

We ran a separate pair of routes from the same checkpoint in each game at 60 steps per second. In one we fell on purpose. The first column measures the interval from the fall to regained control. The next columns give **extra** time relative to the clean route, measured from the common checkpoint. The last two columns show the furthest successful input offsets we observed when varying a single jump. None of these timings was prescribed.

| Platformer | Control back | Board ride | Land across gap | Finish | Late after edge | Early before landing |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Wickhop | 40 | +48 | 0 | −1 | 5 | 4 |
| Wicklight | 26 | 0 | +1 | +1 | 5 | 4 |
| EmberSpan | 0 | +404 | +410 | +411 | 6 | 5 |
| Tidebell, historical | 34 | +312 | +312 | +312 | 5 | 6 |

Wickhop caught the same ride. Both Wicklight routes waited for the ferry to return. The clean player stopped on step 581, jumped on 1056 and boarded on 1087. The retry reached the dock on 731, using up some of that wait. EmberSpan returned control immediately but missed the departing gondola. In Tidebell the first safe dock **before** boarding took an extra 93 steps. We repeated that fall over all 312 lift positions. The finish took 312 extra steps in 92 cases, 311 in one, one in two and none in 217. Five sampled starting positions also agreed with browser replays. The three other games have one paired route each. A different approach can change which ride is within reach.

## What a missed return cost

We aimed with the paddle on a clean opening. On the paired route we deliberately missed after the first target and requested the next serve immediately. The time to the next target includes the miss, serve and flight, in 60 Hz steps from the first hit. The ball entered the serving state on the loss step in all five games. In Emberwake the new ball waited on the raft for 36 steps. In the other four it was moving on the next step.

| Board | Clean | One miss | Extra steps |
| --- | ---: | ---: | ---: |
| Emberwake | 100 | 175 | 75 |
| Lanternfall | 94 | 99 | 5 |
| Kilnspark | 83 | 96 | 13 |
| Lumen Harbor, historical | 162 | 175 | 13 |
| Tidekick, historical | 113 | 120 | 7 |

Every pair reached a second hit. We also used separate assisted setups to inspect final targets. We excluded all of these probes from the ordinary play results.

## What the agents chose

The agents described the rendered games before seeing model identities. We counted games with a visible feature once each. We checked those descriptions against the rendered scenes. We counted a built waterfront separately from navigation lights. A platform called a ferry, a raft or a sunset alone did not establish a harbor.

| Feature | Three earlier games | Six new games |
| --- | ---: | ---: |
| Visible harbor infrastructure beyond a light, such as a built waterfront with moorings | 1/3 | 0/6 |
| Visible lighthouse | 3/3 | 1/6 |
| Visible bell | 1/3 | 0/6 |

All three earlier games show coastal navigation lights. Counting those structures as harbor infrastructure would make the first figure 3/3. Tidebell alone shows the built dock and gives its red-scarved puffin a bell to ring. The brief specified neither. Its two predecessors put the paddle below a teal signal chart in Lumen Harbor and a pink sunset over a bay in Tidekick.

Wickhop ends at a red-and-white lighthouse above a city. The game calls it a beacon. We counted the visible tower and beam, with no clear port below it. Wicklight ends at a luminous diamond. EmberSpan ignites a summit beacon. Neither showed a recognizable lighthouse.

The new games converged on a different set of images. Five of six show a moon. All three platformers carry a light toward a beacon. Wickhop has a little orange flame on tiled roofs. Wicklight gives a square paper lantern eyes and feet against violet mountains. EmberSpan sends a pale figure with an orange scarf across broken stone arches. In the board games a raft launches an ember at lanterns over water in Emberwake, a green tray bounces a winged light at hanging lamps in Lanternfall, and a bronze paddle sends a spark through colored ceramics in Kilnspark. These were open choices. We noticed the light and moon pattern after seeing the games. It earned no points.

## What to change

Keep Tidebell unchanged. Its delay depends on lift position, and neither reviewer asked to shorten that wait. One finished both scored attempts without falling. The other repeatedly missed the jump after the flag when its controller mistook the respawn for a blocked step. It chose Tidebell for a quick repeat. This does not meet the threshold for a separate tuning experiment. Both called the puffin a penguin, which illustrates how an intended character can read differently in play.

Carry the recording failures into [the existing publishing exercise](publish/README.md#when-a-directory-cannot-be-listed). A writer that promises a fresh output folder and a writer that owns a named archive can behave differently under the same permissions. Both must preserve the operator's files. Keep the new tests with the evaluator. The two original game briefs and the portable method remain unchanged.
