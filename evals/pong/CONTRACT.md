# Pong execution contract v0.1

Status: proposed operational freeze; no comparative runs authorized yet. The five frozen core behaviors in `../suite/games/01-pong.md` are unchanged.

## Runtime and play

Deliver a self-contained desktop browser game runnable over localhost, with launch instructions. Target Chromium, 960×600 logical playfield; resize may scale presentation. No remote services, external assets or paid dependencies. Local two-player keyboard: W/S left, ArrowUp/ArrowDown right, Enter starts from title, R restarts from any screen. Opposing inputs cancel. Title explains controls. Victory identifies winner. Scores remain visible during play. Audio is optional; any audio must be original or licensed and documented.

## Deterministic rules

Coordinates start at top left. Paddles: centers x=30 and 930, width=16, height=100, initial y=300, speed=360 units/second, clamped to y=50..550. Ball: center (480,300), radius=8, initial velocity (300,120) units/second. Use fixed 1/120 second simulation steps. Paddle face contact reverses horizontal velocity without acceleration or spin; wall contact reverses vertical velocity. Resolve penetration; each contact counts once. Paddle contacts require movement toward the paddle. Swept collision or equivalent must avoid tunneling at specified speeds.

A point occurs when the entire ball exits left (x < -8) or right (x > 968); right or left player respectively gains exactly one point. Reset ball and paddles immediately; a one-second serve pause freezes the ball. Next serve uses the initial velocity, with horizontal direction toward the conceding player. At seven points enter victory immediately, preserving scores and freezing all motion. R restores title, scores 0–0, initial positions and initial velocity; Enter starts immediately. Title ignores movement inputs. Background tabs must not advance accumulated elapsed time on return.

## Evaluation adapter

Any implementation language/engine may be used. Supply an executable adapter command speaking one JSON object per stdin/stdout line. Protocol stdout contains JSON only; diagnostics go to stderr. One process per fixture. Requests:

- `{"op":"reset"}` returns initial snapshot.
- `{"op":"load","state":{...}}` loads a complete test snapshot.
- `{"op":"step","frames":N,"keys":[...]}` advances N fixed steps with held keys (Enter/R are pressed on the first frame only).

Responses are snapshots: `phase` (`title`, `playing`, `victory`), `left`, `right` (paddle center y), `ball` (`x`,`y`,`vx`,`vy`), `scores` (left/right integers), `winner` (null, `left`, `right`), `serve` (seconds remaining). The adapter must drive the same simulation used by the playable artifact, not a duplicate test implementation. Evaluator inspects this wiring and verifies real keyboard input/rendering in browser. Adapter success alone cannot establish functional completion.

## Gates and evidence

Every harness assertion must pass; malformed output, process failure or timeout fails its fixture. Retain requests/responses and failures. Browser evaluator separately checks actual controls, title/victory text, visible scores, restart, resizing, background pause and ten minutes of play. Capture recording and console errors. A functional pass requires both automated and browser checks.

Blind reviewers score craft 1–5 separately for readability, input feel, visual coherence and transition feedback: 1 obstructs play; 2 recurring friction; 3 clear and consistent with minor issues; 4 polished with rare issues; 5 exceptional refinement. Craft gate: every dimension >=3, no blocker. Creativity: originality and coherence each 1–5, descriptive only, no minimum; do not reward extra scope. Record two independent reviews and human playtest acceptance; disagreement remains visible. Release-ready requires these gates plus human acceptance, never inferred from test success.

## Experiment controls still required

Before freezing: exact model/provider/version, reasoning settings, tool inventory, Chromium version/OS, per-arm time/token/money limits and stop policy, human evaluator assignment and recording method. Record these in a run manifest. No paid runs or deployment before human approval. A and B order should be randomized with a recorded seed; C necessarily follows B's independent retrospective. All builders receive this same operational contract and adapter protocol. A gets only the brief/contract; B additionally gets the frozen ArcLoop methodology; C gets its independently revised version. Builders never receive prior builds, traces or scores. Evaluator fixtures stay outside builder workspaces. One run per arm validates procedure only.
