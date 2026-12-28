# One open stack pilot · Sunwake

One fresh builder produced a playable macOS app and web game. The first point appeared in Chromium after **2 minutes 58 seconds**. A change to announce the scorer took another **15 seconds** from starting the change to capturing its effect, with visual inspection at 17 seconds. Both targets completed a recorded keyboard-driven match to seven and a restart.

## Design and scope

Pilot `pilot-001` started at 02:30:27 UTC on 2026-12-28. The builder used a fresh Codex context and a separate temporary directory with four files from revision `3591d21` — the game brief, contract v0.3, pilot instructions and decision template. File separation was by instruction within a shared host. The evaluator and earlier setup conversation stayed outside the builder inputs. The time limit was 20 minutes using the current session allowance. No extra paid services were requested.

The owner left the stack open. The builder chose game-specific C11 code for simulation and rendering, AppKit on macOS and WebAssembly for both the web game and Node adapter. Locally available compilers made this attractive. SDL and Emscripten would have required additional setup. The cost of that choice included separate platform hosts and test tooling.

During the pilot the owner limited early testing to standalone macOS and web. Windows and Linux are deferred until fleet machines are available. Console support remains a design consideration. No portability claim has been verified on those platforms.

## What the checks established

| Evidence | Result |
| --- | --- |
| Independent evaluator on the submitted adapter | All five cases passed for movement, collisions, scoring, victory and restart. |
| Deliberately damaged responses | Rejected a stuck paddle, incorrect reflection, doubled point, missing winner and score retained after restart. |
| Native and web parity | Builder compared 3,600 simulation snapshots and 10 rendered frames. All matched. |
| Playable builds | AppKit and Chromium recorded keyboard events, paddle and wall contacts, resize, pause and resume, scoring, victory freeze and restart. The evaluator inspected the wiring, logs and sample frames. |
| Quality and acceptance | Play used automated input. No human feedback or blind craft scores were collected. Owner acceptance is pending. |

## Where time went

The WebAssembly probe worked early. The first playable milestone included recovering from a blocked localhost listener and switching to a working browser binary. The native app launched at 246 seconds. Recording and verifying both full matches took the run to 398 seconds. Keep time to first play separate from the cost of producing evidence. Provider token totals, exact tool counts and monetary cost were unavailable.

Two issues belonged to the evaluation procedure.

1. The contract left the score container ambiguous. The builder returned an object. The evaluator expected an ordered array. Four of five early checks failed. One protocol clarification resolved the mismatch. The corrected contract now gives an exact JSON example.
2. The old paddle test waited through a point and reset. A replay on the same adapter produced a left position of 105 instead of the expected 50. The pilot evaluator samples at 90 ticks, after the clamp at 84 and before a possible score. This correction was made before inspecting the submission.

## Follow-up review

The implementation agent resumed its original conversation for a separate retrospective. It identified browser capture as the main source of retries. The logs confirm a failed browser launch, a premature resize check and a tab request with an invalid session ID. The timing of the resize suggests capture interference, but the cause remains uncertain. Test a known recorder on the unchanged artifact before the next build and measure setup separately.

A fresh reviewer rebuilt both targets, checked parity and exercised collisions, serve timing, restart and a right-player win. Both review dimensions passed on the original revision. The reviewer also reproduced an input bug outside the scripted matches. Press W, hold Control, release W and the web paddle keeps moving. The browser handler discarded key releases with modifier keys held.

The original builder reproduced the drift in Chromium and tracked releases by physical key in a second revision. Control, Alt and Meta release checks passed. A complete Chromium match reached victory and restarted with zero page errors. The simulation and macOS app stayed byte-identical. In a second follow-up, the builder proposed running the short modifier test before recording a full match. That suggestion targets browser events the simulation adapter cannot exercise.

A second reviewer started fresh, rebuilt both targets and passed code quality and correctness on revision 2. In an independent Chromium check, the left paddle stopped at 276 while the right continued moving. Twenty modified shortcuts remained available. The reviewer noted that a near-corner shot may count as a return before the drawn circle visibly touches the paddle. The original contract leaves that tolerance open.

## Independent second opinions and revision 3

Claude Code and Antigravity each received the same source packet in a fresh directory without previous reviews. The [local commands](../../adapters/LOCAL.md) used Claude Sonnet and requested Gemini through Antigravity. The first Antigravity streaming attempt produced no verdict before interruption. Print mode returned a review. The clients had different access to tools. These were static opinions on selected files, outside the comparative trials.

Both raised the possibility that Command could consume a key release. Claude also identified movement lost when a player holds W through R and Enter. The builder reproduced the restart failure on macOS and Chromium. Deliberately omitting a release reproduced continued movement on both hosts. Whether a physical keyboard would trigger that missing event remains unverified.

Revision 3 preserves held movement through a reset and clears active controls on Command transitions. The player may need to press movement again after a shortcut. The paddle moved from 300 to 264 on starting with W still held. It stopped moving when the simulated release was lost. The builder's third retrospective recommended replaying the same short input sequences through both hosts before recording full matches.

A third fresh reviewer passed both correctness and code quality. Both automated matches reached victory and restart. The reviewer checked 102 additional boundary and simultaneous-contact cases, eight builder fixtures, 3,600 matching states and ten matching frames. The independent evaluator also passed all five cases. The original corner tolerance remains unchanged.

Gemini passed both dimensions on the revised packet. Claude's response opened with a failure and ended with a conditional pass. Its remaining question concerned whether new Ctrl or Alt shortcuts should start movement. The required behavior was to stop movement on release. The browser checks verified that behavior and preserved shortcuts. Record the disagreement and its resolution. An automated reader taking only the first verdict would have misreported this review.

## Exploratory playtest

Through the submitted adapter, two simple players moved toward the current ball height every 100 milliseconds. They returned the ball 207 times in ten simulated minutes without a point. When they acted every 200 milliseconds, the match ended 7–6 after 555 seconds. Hitting the upper, center and lower parts of the paddle produced identical returns. A player controls whether to intercept the ball but has little control over where to send it.

An unscored copy varied the vertical return speed with the contact point. It produced three distinct shots, but the faster players still drew 0–0. The existing collision check correctly rejected this rule change. Keep it out of the benchmark. Simulation illustrates the design tradeoff and cannot establish how much fun two people would have.

## Decision

Keep the comparison policy open. This run shows a game-specific implementation can meet the two active targets. It gives no cost comparison with an engine. A useful next measurement is how much time repeats when a fresh builder has to capture the same evidence. Keep the game requirements and tooling inventory constant, preserve setup and verification costs, and report results separately by provider.

The local evidence bundle lives under `runs/pilot-001/`. Start with `manifest.json`, `submission/decision.md`, `objective/results.json`, `interventions.md` and `submission/evidence/`. The run directory stays outside the versioned builder inputs. The original failures are in `diagnostics/`. The subsequent evidence is in `reviews/`, `playability/`, `objective-r3/` and `revision-3/evidence/revision-3/`. The latest reviewed archive is `Sunwake-pilot-001-r3.zip`.
