# Two interpretations of the second brief

28 December 2026 UTC · [Play footage and story](https://probable-panda.github.io/arcloop/two-lighthouses/)

Two independent agents preferred to replay Tidekick after trying both games in opposite orders. Both found Lumen Harbor easier to learn. This is a comparison of two products, with one build per model and no human playtest.

## Inputs and method

Both builders received the same [brief and supplement](README.md), the same nine workflow files from `13c5348`, the same goal and no preferred stack. The input ZIP has SHA-256 `65ce165038deef74d78604c6cd8497bc9b1949f0c9ca5672f48654c5e37c3746`. Preserve those bytes for future trials. Workspace paths varied. Each agent started in a fresh session and separate directory on one Apple Silicon Mac running macOS 26.6.2. Isolation relied on scoped instructions and clean inputs on a shared host. Both used installed tools, Node 24.19 and Swift 6.4.2. No separate paid services or package downloads were needed.

The coordinator knew the mapping. Evaluation used the [comparison procedure](../MODEL_COMPARISONS.md) and a launch order recorded with seed 4080405913. The selected model labels below used their default medium effort. Exact deployment snapshots and usage counts were unavailable.

| Observation | Lumen Harbor | Tidekick |
| --- | --- | --- |
| Selected model | `gpt-6-astra` | `gpt-6.3-astra` |
| Anonymous ID | `a1ee05` | `a901e3` |
| Builder's first recorded outcome | Mac collision at 243 s | Browser collision at 85 s |
| Initial submission from recorded start | 494 s | 367 s |
| Rule for a return | Contact offset up to 65 degrees | Contact offset up to about 62 degrees |
| Scoring | 100 per lantern | First hit 100, each successive hit before a paddle return or miss earns 25 more |
| Test suite | 11 engine tests plus browser and native checks | 10 engine and interface tests plus browser and native checks |

Both used JavaScript with a Canvas renderer, a fixed simulation step and a Swift WKWebView host sharing the browser resources. Timings exclude later review, fixes and assessment. The first outcomes used different surfaces. The difference in measurement makes a speed comparison unreliable. Browser automation and capturing evidence cost both builders retries.

## Correctness and review

Independent checks passed all five requirements in both games. Twenty-four unique tiles occupied four fixed rows. Isolated face and edge hits removed a tile once. Crossing the cleared space did not score again. A miss cost one life and retained progress. Three ordinary unattended browser serves gave 2, 1 and 0 lives, ending at 300 points. Both last-hit wins and losses stayed terminal under movement. Restart during play and after either ending restored a fresh layout, score and lives. Tidekick stores a separate personal best.

The coordinator ran each archived browser game in Chromium at 1280 × 860, recorded the opening, a planned return and a miss, and tested restart. Separate controlled setups left one top-left target with 2,300 points and three lives. An evaluator initialized that state on page reload, retaining the shipped physics, controls and renderer. Both reached 2,400 points and reset. Separate simulations cleared the full boards through movement and serve controls. Ad hoc signed Mac bundles passed strict signature checks, launched and registered a scored collision. Tidekick’s Mac check also exercised an assisted clear and restart. Each bundled web file matched the corresponding browser build. The full browser exercise was not repeated on native hardware with physical inputs. Audio, older Macs, Windows, Linux and consoles remain unverified.

Each builder reflected in its original session before fresh code review. Tidekick passed correctness and quality on its first submission. Lumen Harbor passed correctness but its first reviewer reproduced unreliable verification. A clean copy lacked the screenshot directory, a native image write could fail silently and an interrupted recording could exit successfully. The builder corrected these paths, added failure checks, rebuilt the Mac bundle and completed a second retrospective. The original and corrected web files are byte-identical. Blind browser play overlapped that verification repair. A fresh reviewer passed correctness and quality on the corrected revision, cleared all 24 tiles using ordinary automated browser inputs and verified that interrupting the browser after one capture exited with an error even when an old passing report had been present. No passing report remained. Both games could improve their verification scripts by polling for state changes in place of fixed waits.

## Timing and agency

We ran two automated control strategies against each shipped simulation at 240 ticks per second. The first repeatedly aligned the center of the paddle with the ball. The second varied the intended contact point in a repeating sequence. Each strategy sampled at 50, 150 and 250 ms on the full board and again with one top-left tile. The test stopped at an ending or 180 simulated seconds. The same 12 trials per game reproduced on replay.

| Probe | Lumen Harbor | Tidekick |
| --- | --- | --- |
| Full board, center every 50 ms | 17 left at 180 s | 19 left at 180 s |
| Full board, varied every 50 ms | Cleared in 59.36 s | Cleared in 60.18 s |
| Full board, varied every 250 ms | Cleared with two lives | Lost with two tiles left |
| Last tile, center every 150 ms | Still playing after 66 returns | Still playing after 87 returns |
| Last tile, varied every 150 ms | Cleared in 8.53 s | Cleared in 7.56 s |

Sampling frequency sometimes changed the outcome sharply. These probes describe sensitivity to aim and timing. They do not estimate human difficulty.

## Blind experience reviews

Both reviewers used scripted keyboard and pointer input, inspected screenshots and used observed positions to plan shots. Each tried both normal starts and separately assisted last-target attempts. Both recorded their verdicts before model disclosure.

- **Lumen Harbor first.** The reviewer preferred Tidekick’s shorter interval between shots, larger field and points appearing where a tile broke. Lumen Harbor’s instructions, center stripe and recovery prompts made it the better teacher. A small paddle adjustment turned a missed last shot into a direct hit.
- **Tidekick first.** The reviewer preferred Tidekick’s quick, legible response. Moving the paddle six game units to the right on a second attempt redirected the shot from column four to the intended third column. The reviewer favored Lumen Harbor’s creative premise and its direct single-return finish in the assisted exercise.

Both noticed the tension between lighting lanterns in a separate meter and darkening the board as lanterns disappear. Tidekick gives less guidance on steering or remaining tiles. Neither reviewer completed a full ordinary round to victory. Their qualitative judgments are independent. Their scoring scales were not pooled.

## Archive

Keep the model mapping and original evidence outside future builder inputs. The local run record in `runs/brick-001/` retains input bytes, hashes, prompts, builder evidence, same-session retrospective summaries, code review records, browser events, ordinary and assisted clips, simulations and the independent verdicts. The ZIPs include source, instructions and offline web and Apple Silicon apps. The apps are locally signed and have no notarization.

| Product archive | SHA-256 |
| --- | --- |
| Lumen Harbor first | `3c1f5e2c8c68569e8f319449ebb823d805ba50dac5be0e194d06310b67792010` |
| Lumen Harbor corrected | `fe33176e22e3d955c4f5ca46e913075d831b5d2c9f918efcbffa3a9c277abad7` |
| Tidekick first | `cf114059dfa854c9c415073bfe5e0506bdf636feb42afaf7c86ef57cd9680833` |
