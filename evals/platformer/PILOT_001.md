# Platformer pilot 001 · Tidebell

28 December 2026 UTC · [Watch the two jumps](https://probable-panda.github.io/arcloop/one-frame/)

We tested the [Platformer brief](../suite/games/03-platformer.md) and [delivery requirements](../suite/GAME_DELIVERY.md) from `623d288`. The owner left jump forgiveness open. The builder chose a scarf-wearing puffin, a coastal crossing and a bell at the finish.

## Conditions

One fresh Codex builder inherited GPT-6.3 Astra with extra-high reasoning effort from the parent session. Exact deployment and usage counts were unavailable. A new directory contained only the brief, nine workflow files and an empty product folder. The builder had scoped instructions on a shared Apple Silicon Mac. The evaluator and other games stayed outside the export. No package downloads, external services or separate paid runs were needed.

- Brief SHA-256 `662048ba01468c821ad3b99513bd6a77430bfb3b8a6a9d4141583499389c97db`
- Input ZIP SHA-256 `fd38513b31b5c4014f613c8c919885ea63de9db7e93ca9f27504874701038f11`
- Reviewed product ZIP SHA-256 `ca4eeb098f247a0b2cf196fe549c62749cff6292100221e858a354d2a5c47f89`

The game uses one 60 Hz JavaScript simulation, Canvas and Web Audio. An Objective-C AppKit shell runs the same local files in WKWebView. The builder verified the first training jump 114 seconds into the run in Chromium and 156 seconds in the Mac app. The standalone browser failed to load its language data. The installed Chrome for Testing bundle worked. A hidden WebKit window did not advance at normal speed. The live Mac check used a visible window without activating the app.

## Independent checks

The coordinator drove the browser and Mac app separately, using the same keyboard actions in each. For repeatable comparison the diagnostic clock stepped through four input traces. Position, velocity, camera, lift position, support, phase, checkpoint, jumps and deaths agreed with a direct run of the same simulation at each of 1,443 steps, using a numeric tolerance of one millionth. Normal-speed runs exercised the ordinary clock independently.

| Core | Observation on both targets |
| --- | --- |
| 1 · Movement | Left and right travel, a standing jump, a moving jump and a gravity-driven landing on the practice step. |
| 2 · Surfaces | Landed on stone and the lift. Releasing movement let the lift carry the puffin across the water. Jumping off reached the next pier. |
| 3 · Camera | Followed the player beyond the starting viewport and scrolled back on a return jump. |
| 4 · Recovery | Coral before the checkpoint returned the puffin to the start. After activation, a short jump and a second fall both returned it safely to the flag. A later takeoff reached the dock. |
| 5 · Finish | Stopped before the bell, then made contact. Completion held under directional input. Restart restored the starting state. |

## What the builder chose

We varied one jump input at a time. We counted the first unsupported update in a run without jumping as zero. A press at +5 still reached the dock. At +6 it missed. For an early press, we counted the landing update in a standing jump as zero. An input at −6 triggered another jump after landing. At −7 it expired. We checked 25 offsets per situation in the simulation, repeated each and replayed 12 per situation through each actual host. These values describe the game’s timing rules. We left jump timing out of the pass criteria. Measuring physical input latency would need a separate test.

## Learning the crossing

On an early build, our first automated attempt jumped too soon and hit the coral. A later press cleared it. The builder observed that the first platform left only about seven updates between landing on the lower path and reaching the hazard. Shortening that platform by 65 game units added roughly twelve updates at running speed.

A separate agent played with the model identity hidden. It reached the beacon on its first attempt. Once it knew the route, it finished in 9.2 seconds using six pre-timed jumps without reading game state during the crossing. It would play again to improve the time. The best moment was switching from running to standing still on the lift, then jumping twice in quick succession.

The main frustration was waiting for the lift after a mistake. On a separate route the agent deliberately fell, let go of movement and returned safely to the beacon in 34 updates. Holding right through a return can send the puffin off the edge again. Once back at the dock, the agent waited 215 updates for its chosen boarding position. An earlier jump might have shortened that wait. The one-fall finish took 14.4 seconds.

The anonymous playtest began during packaging. The submitted game stops the puffin at the bell, mutes active sounds, gives the lift instruction priority and fixes the singular retry count. The reviewer repeated both routes on the archived web build, saw the earlier prompt and confirmed the corrected result. The finish times and the wait for the lift were unchanged.

## Implementation and review

The builder delivered a clean package in 11 minutes 28 seconds. In the same session it identified cross-platform testing and recording as the largest source of friction. The installed video tool could encode a clip but rejected the requested output pipe for decoding. Decoding to individual images let the tests count every frame. The builder suggested checking both windows, key events and ten frames of video before the next project. We kept this proposal separate from the workflow used for this run.

A fresh reviewer passed all five behaviors and gave separate passes for correctness and code quality. The coordinator verified the ZIP against its extracted contents. The reviewer rebuilt the app from source and reproduced the entire bundle byte for byte. Removing the lift’s ability to carry the puffin in a disposable copy caused the corresponding test to fail.

The reviewer tried interrupted recordings, blocked paths, corrupt video and missing output on both targets. Each failed visibly without publishing a passing result. Decoding the four recordings from the reviewer’s rerun produced 138 distinct frames per crossing and 109 per recovery. The builder’s check currently counts decoded frames. A future test could also detect a recording stuck on one image. The reviewer suggested retaining the extra checks for a standing jump, backtracking, two successive falls and a stop just short of the bell.

## Evidence and limits

Local record `runs/platformer-001/` holds the exact inputs, builds, checks, evidence, retrospective and independent reviews. Keep these outside future builder workspaces. Extract the archive and open `web/index.html` or the locally signed Apple Silicon app. We did not test physical key response, audio quality or other operating systems. There was no human playtest. The game remains local and the Mac app is ad hoc signed without notarization.

The same harbor theme appeared in the [two brick games](../breakout/PAIR_001.md). None of the three briefs required a lighthouse. These observations concern a few builds from one model family. For a future comparison, reuse the same input bytes, hardware, tools and checks, verify actual provider model labels at launch, and collect anonymous reviews in varied order before disclosure.

## Follow-up · What the lift changes

The [cross-family protocol](../FAMILY_001.md) calls for a matched mistake. We revisited the unchanged build because the two original playtest routes used different steering. [Watch the synchronized runs](https://probable-panda.github.io/arcloop/the-lift/).

Both controllers reach the flag at update 161 after movement begins. The clean route takes off near X 1020. Its partner jumps early at update 165, returns to the flag after falling, then uses the clean route’s takeoff rule. Both stop near X 1320 and board when the lift is returning and its left edge is below X 1480. This is a conservative boarding strategy.

| Event | Clean route | One fall | Added time |
| --- | ---: | ---: | ---: |
| First landing on the dock | 219 | 312 | 1.55 s |
| Landing on the lift | 324 | 636 | 5.20 s |
| Reaching the bell | 597 | 909 | 5.20 s |

These are simulation updates for a start without an initial wait. As an exploratory check we varied that wait from 0 through 311 updates, covering the lift’s full cycle. All 624 simulated crossings finished. The following distribution describes all possible starting moments for these two controllers. It cannot estimate how frequently people will miss the lift.

| Extra updates to the bell | 0 | 1 | 311 | 312 |
| --- | ---: | ---: | ---: | ---: |
| Matched pairs | 217 | 2 | 1 | 92 |

Controlled browser replays at offsets 0, 45, 76, 156 and 277 reproduced the arrival times at the flag, dock, lift, far bank and bell. Local evidence is in `runs/comparison-001/replay/`. The phase sweep supplements the frozen checks and carries no pass threshold.
