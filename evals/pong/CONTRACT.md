# Pong execution contract v0.3

The platform direction is settled. The execution details below are proposed for Experiment 001. The five frozen core behaviors in `../suite/games/01-pong.md` are unchanged.

## Platform requirements

Choose a cross-platform stack that supports macOS, Windows, Linux and the web from the same game source. The game must be able to run outside a browser on each desktop OS. Keep gameplay independent of browser APIs and OS-specific services. Any language or engine that meets these requirements is eligible.

Treat owner requirements, preferences and freedom to choose as explicit inputs. Engines, frameworks and game-specific implementations are equally eligible. For the pilot, the builder chooses and documents the stack, with no owner preference. Record revisions to that choice and any extra tooling effort. The pilot leaves the comparison policy undecided.

Leave a path to console ports. Briefly identify how another platform would supply input, graphics, audio and application lifecycle events, and flag any dependencies that would need replacing. Console builds, SDKs and certification are outside Experiment 001.

## Runtime and play

Provide build and launch instructions for each desktop app and a self-contained web build served over localhost. Use Chromium for the browser check. Use a 960×600 logical playfield that can scale on resize. Bundle all assets. Avoid remote services and paid dependencies.

Two players share a keyboard. W/S move the left paddle and ArrowUp/ArrowDown move the right. Enter starts from the title and R restarts from any screen. Opposing inputs cancel. The title explains controls, scores remain visible during play and victory identifies the winner. Audio is optional and must be original or licensed and documented.

## Deterministic rules

Coordinates start at top left. Paddles: centers x=30 and 930, width=16, height=100, initial y=300, speed=360 units/second, clamped to y=50..550. Ball: center (480,300), radius=8, initial velocity (300,120) units/second. Use fixed 1/120 second simulation steps. Paddle face contact reverses horizontal velocity without acceleration or spin; wall contact reverses vertical velocity. Resolve penetration; each contact counts once. Paddle contacts require movement toward the paddle. Swept collision or equivalent must avoid tunneling at specified speeds.

A point occurs when the entire ball exits left (x < -8) or right (x > 968). The right or left player respectively gains exactly one point. Reset ball and paddles immediately. A one-second serve pause freezes the ball. Next serve uses the initial velocity, with horizontal direction toward the conceding player. At seven points enter victory immediately, preserving scores and freezing all motion. R restores title, scores 0–0, initial positions and initial velocity. Enter starts immediately. Title ignores movement inputs. Pause while the window is minimized or the tab is hidden. Discard elapsed background time on return.

## Evaluation adapter

Any implementation language/engine may be used. Supply an executable adapter command speaking one JSON object per stdin/stdout line. Protocol stdout contains JSON only; diagnostics go to stderr. One process per fixture. Requests:

- `{"op":"reset"}` returns initial snapshot.
- `{"op":"load","state":{...}}` loads a complete test snapshot.
- `{"op":"step","frames":N,"keys":[...]}` advances N fixed steps with held keys (Enter/R are pressed on the first frame only).

Each snapshot contains `phase` (`title`, `playing`, `victory`), `left`, `right` (paddle center y), `ball` (`x`,`y`,`vx`,`vy`), `scores` (left/right integers), `winner` (null, `left`, `right`), `serve` (seconds remaining). The evaluator verifies that the adapter and all four builds use the same simulation.

## Gates and evidence

Run the simulation checks once per submission on the fixed evaluator host. Every assertion must pass. Malformed output, process failure or timeout fails its fixture. Retain requests, responses and failures.

On each target, launch the build and verify both players' controls, collisions, scoring, title and victory screens, restart, resizing and background pause. Save a recording and runtime errors for each. Use the same preselected target across arms for the ten-minute playtest and blind review. Record results per target. A missing test leaves that target pending. A full functional pass requires the simulation checks and all four playable builds to pass.

Blind reviewers score craft 1–5 separately for readability, input feel, visual coherence and transition feedback: 1 obstructs play; 2 recurring friction; 3 clear and consistent with minor issues; 4 polished with rare issues; 5 exceptional refinement. Craft gate: every dimension >=3, no blocker. Creativity: originality and coherence each 1–5, descriptive only, no minimum; do not reward extra scope. Record two independent reviews and human playtest acceptance; disagreement remains visible. Release-ready requires these gates plus human acceptance, never inferred from test success.

## Controls for the later comparison

Before execution, freeze the model/provider/version, reasoning settings, tools, evaluator host, desktop OS versions and architectures, Chromium version and host OS, playtest target, per-arm time/token/money limits, stop policy, evaluator assignment and recording method. Record these in the run manifest. Obtain human approval before paid runs or deployment.

Randomize A and B with a recorded seed. C follows B's independent retrospective. All builders receive the same brief, operational contract and adapter protocol. A gets only those inputs. B additionally gets the frozen ArcLoop methodology and C gets its independently revised version. Keep prior builds, traces, scores and evaluator fixtures outside builder workspaces. One run per arm validates procedure only.
