# Repairs after the game comparison

28 December 2026 UTC · [Measured results](FAMILY_001_RESULTS.md) · [Two screen captures](https://probable-panda.github.io/arcloop/one-lantern/)

When Claude reached a usage limit, we copied the four unfinished deliveries into separate workspaces. Gemini Neon and Codex continued the repairs. The original scores and builder assignments stayed fixed. Each new builder received the brief, pinned workflow, a copy of the product and repair instructions. We resumed each implementation session for reflection. Fresh reviewers checked correctness and code quality.

## What came back

Revision numbers below restart at one for each maintenance copy. Archive identifiers are the first ten characters of the ZIP SHA-256. Each row represents a separate repair effort. The builders received the earlier findings, so these runs cannot be used to rank providers.

| Product | Maintenance agent | Revision | Archive | Example of a check |
| --- | --- | ---: | --- | --- |
| Wickhop | Gemini Neon | 5 | `6a6f6bd097` | An altered app must fail signature verification before a clean rebuild can replace it. |
| Wicklight | Codex | 1 | `24d60d6938` | Ten input plans yielded 6,599 matching states on the two hosts. An operator note survived an unreadable directory listing. |
| Emberwake | Gemini Neon | 4 | `f4791d29fd` | A blank slice of pixel data must fail even when a bright byte precedes it in the same buffer. The audio check must reject nonfinite samples. |
| Lanternfall | Gemini Neon | 3 | `b5b9f2c921` | A test of the final shot captured one lantern. A separate clean build checked both architectures. |

All four projects reached a fresh pass for correctness and code quality on the documented local setup. Wickhop first passed both at revision 4 (`599741e5a8`). The reviewer matched ten gameplay scenarios and seven timing probes across the two hosts. Two additional ways to misread the verification results prompted a separate check for unattended use.

In Lanternfall's final review, each host passed 49 supplied and 57 independent checks. A 41.4-second recording showed both endings and resets. In Emberwake we obtained identical results on both hosts with the same sequence of simulation steps. Its manual clock could advance one tick less for a single one-second call than for sixty smaller calls. This affects precise timing comparisons. Use the same steps when replaying a run. Wicklight's reviewer checked independently collected screenshots and state comparisons and reran the simulation.

We also found a workspace risk during the **original** Wickhop build. An icon experiment issued a recursive deletion at a fixed temporary path without checking ownership. We saw no evidence of lost user files and cannot establish whether anything was there before the command. The [coordinator instructions](../handoffs/SELF_IMPROVEMENT.md#keep-temporary-work-separate) now call for a fresh private scratch directory per job.

Independent browser checks used Chrome for Testing 159 on the same Apple silicon Mac as the comparison. The Mac checks used the packaged apps. Some reviewers could only run their own command-line checks in a sandbox. We supplied separate Mac and browser evidence for those reviews. Lanternfall's browser runner needed the installed Chrome path in a disposable copy. Wickhop's own browser test uses WebKit. Emberwake's native check runs the packaged app with an offscreen view. These were local engineering checks. We have no human playtest, Intel or older macOS runtime results, or independent assessment of audio by ear.

## A screenshot can disagree with a passing check

Lanternfall's first repair fixed an MP4 export failure. The ordinary recording held 995 video samples. The decoder produced an additional image during an empty opening interval of 35/600 seconds. Checking the track and presentation times accounted for all 995 recorded frames.

A reviewer also spotted a difference between a counter and a picture. In a separate assisted last-target test, the counter already said one while the board still displayed all 24 lanterns. In a second run with the same game we waited for two animation frames before taking the picture. The counter and the board then agreed. The same 20 checks passed in both runs.

We wrote a check using these two examples and then repeated the setup on ten fresh launches. We alternated the original capture with a two-frame wait. The independent image check used a fixed 880 × 810 window. At each of 24 known locations it looked for the lantern color at five points, without reading game state.

| Assisted check on macOS | Launches | State reported one | Image showed just the upper-right lantern |
| --- | ---: | ---: | ---: |
| Immediate capture | 5 | 5 | 0 |
| Two frames later | 5 | 5 | 5 |
| Supplied test after the screenshot repair | 5 | 5 | 5 |
| Supplied test after the build repair | 5 | 5 | 5 |

Only the test changed from Lanternfall maintenance revision 1 to revision 2. All other files matched. The two-frame wait worked on this host. A different host or renderer may need an explicit signal that drawing has completed. The pixel check is specific to this window and palette. The portable lesson is to check the recorded artifact independently of the state that produced it.

### Repeat the image check

On a Mac with the Swift command line tools, run the [position check](breakout/lanterns.swift) on the two published illustrations from the repository root. It uses the same sample locations and thresholds as the ten-launch drill.

```sh
swift evals/breakout/lanterns.swift journal/assets/lanternfall-early.png
swift evals/breakout/lanterns.swift journal/assets/lanternfall-settled.png
```

Expect 24 lit positions and exit 1 from the first command. The second should find only position 5, counting from zero in the top row, and exit 0. An unreadable image or a different size gives exit 2. This check counts lanterns. It leaves the firefly position and counter for separate inspection.

## A clean build in two environments

The second Lanternfall maintenance archive built on the desktop but failed in a restricted agent workspace on the same Mac. A tool reported the right deployment target. The next program in the pipeline read that first match and exited early. The producer still had output to send and reported failure. The shell correctly propagated that status. In five consecutive checks of the Apple silicon executable the earlier command failed every time. Reading the whole stream succeeded five times. The third revision kept error propagation and consumed the entire stream.

A Mac restore prompt also delayed scripted launches after a restricted run. We used a launch argument to ignore saved window state for those tests only. No system setting changed.

## A valid replay from the wrong attempt

Wickhop could reproduce every input in a replay and still certify the wrong file. We kept the original result, scenario and run identifier in a disposable copy. We replaced only the movement replay with a replay from a different test. The movement test took 151 steps and two jumps. The replacement took 60 steps and no jumps. The third maintenance verifier accepted both.

The last state alone also missed a substitution. In a restart test we replaced the 35-step approach to the exit with a complete 1,415-step crossing, then kept the same five steps after restart. Both approaches reached the goal. Only one matched the test setup.

The fourth maintenance revision checked the starting setup, number of attempts, completion timing and observed outcome. We kept both sets of evidence and replayed the substitutions. Both original pairs passed. The verifier rejected both substitutions. The playable code and assets were unchanged between those two revisions. Different inputs could still produce the same observed outcome. These checks establish agreement on the measured features.

## What the next agent can trust

The fourth Wickhop maintenance archive passed all 67 supplied checks on our host, including interrupted captures. We tried a normal invocation through a directory link to the same project. The command exited zero and ran no checks. The entry point compared two different names for the same file.

In a second probe we waited until verification started and blocked the Markdown report path with a directory holding a note. This time the command exited 2, but a machine reading the JSON report saw a fresh pass. The note survived. Both problems reproduced in a separate copy. These are two ways an unattended coordinator can make a wrong decision by looking at just one signal.

We exercised the fifth revision from both the real directory and a link to it. Each launch ran the checks and left both reports. Blocking either report in a disposable directory produced an error and preserved the note, with no passing report left behind. We repeated all four probes with the TAP test reporter and got the same results. Both replay substitutions still failed as intended. A separate clean rebuild passed all 67 checks with none skipped. WebKit and the Mac app reached the goal on the same simulation step in both the clean and recovery runs.

The fresh reviewer checked nine scenarios on each of two hosts. All 18 matching replays passed and all 144 substitutions failed. One limitation remains. Deleting the entire `final` field from the movement result as well as replacing its replay bypassed the comparison. The shipped drivers always wrote that field in our tests.

For unattended runs, require a successful exit, both reports and the expected run identifier in the machine-readable result. Check that the driver supplied its final state before trusting a replay. Two files can become visible at different times. These tests used one writer on local storage with hard links. They do not establish power-loss durability.

## Reuse a test before writing a brief

- **A directory the recorder cannot list.** The earlier Wicklight runner erased a test note. The repair refused the destination with exit 73. A different [project that publishes recordings](publish/README.md#when-a-directory-cannot-be-listed) could publish and verify two attempts in the same conditions. Both preserved the operator's note.
- **A failed build for the second architecture.** During review we made a compiler wrapper refuse only the Intel build of Wickhop. The fallback succeeded with an Apple silicon executable targeting macOS 26.0 and a declaration of 12.0. Our [existing release check](macos/README.md) accepted the normally built app and rejected that fallback. The revised build requires both architectures for release. A separate local build can target the host explicitly.
- **A blank recording.** Emberwake's earlier self-test accepted six identical blank images during an injected drawing failure. The game itself rendered correctly during ordinary play. We kept that distinction when we asked the builder to make a failed render visible to the test.

## Next question for ArcLoop

Would a builder catch more of these mistakes before handoff if it had to inspect one saved result as a downstream user?

Reuse the [platformer](platformer/README.md) and [publishing task](publish/README.md). Give fresh agents matched copies of a product that passes its own checks but saves an incorrect artifact. Compare the current method with one narrow change. Measure correct detections and repairs before feedback, rejection of valid examples and extra steps. Require an improvement with no regressions. Keep the acceptance cases and decision rule outside the builder packet. A change to the method still needs independent evidence under the [self-improvement handoff](../handoffs/SELF_IMPROVEMENT.md).
