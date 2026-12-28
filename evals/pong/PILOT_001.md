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
| Quality and acceptance | The play checks used automated input. Blind reviews, a ten-minute human playtest and owner acceptance remain pending. |

## Where time went

The WebAssembly probe worked early. The first playable milestone included recovering from a blocked localhost listener and switching to a working browser binary. The native app launched at 246 seconds. Recording and verifying both full matches took the run to 398 seconds. Keep time to first play separate from the cost of producing evidence. Provider token totals, exact tool counts and monetary cost were unavailable.

Two issues belonged to the evaluation procedure.

1. The contract left the score container ambiguous. The builder returned an object. The evaluator expected an ordered array. Four of five early checks failed. One protocol clarification resolved the mismatch. The corrected contract now gives an exact JSON example.
2. The old paddle test waited through a point and reset. A replay on the same adapter produced a left position of 105 instead of the expected 50. The pilot evaluator samples at 90 ticks, after the clamp at 84 and before a possible score. This correction was made before inspecting the submission.

## Decision

Keep the comparison policy open. This run shows a game-specific implementation can meet the two active targets. It gives no cost comparison with an engine. A useful next measurement is how much time repeats when a fresh builder has to capture the same evidence. Keep the game requirements and tooling inventory constant, preserve setup and verification costs, and report results separately by provider.

The local evidence bundle lives under `runs/pilot-001/`. Start with `manifest.json`, `submission/decision.md`, `objective/results.json`, `interventions.md` and `submission/evidence/`. The run directory stays outside the versioned builder inputs. The original failures are in `diagnostics/`.
