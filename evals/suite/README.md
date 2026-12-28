# ArcLoop Game Evaluation Ladder v1

Status: LOCKED core benchmark contracts, 2026-12-27.

Four classic calibration games followed by four original systems challenges:
1. Pong
2. Breakout
3. Platformer
4. Sokoban
5. Signal Garden
6. Tidekeepers
7. Echo Vault
8. Night Shift

## Freeze policy
Game identities, player goals, and numbered required behaviors are immutable for v1 comparisons. Changes require a new benchmark version; never silently edit a completed benchmark. Operational details such as runtime target, control mapping, asset budget, automated test fixtures, and scoring thresholds must be defined and frozen before any comparative run. These are not yet finalized, so the suite is locked at the core-contract level, not execution-ready.

## Evaluation
- Fresh isolated agent context and workspace per run.
- Matched model, tool access, budgets, and platform across compared conditions.
- Objective correctness scored independently from subjective playability and aesthetics.
- Record tokens, tool calls, retries, wall time, interventions, artifacts, and failures.
- Preserve all methodology versions, test traces, and retrospective reports.
- Run a no-method baseline, ArcLoop v0, and later revisions; repeat trials before claiming improvement.
- Maintain separate held-out variations to detect overfitting.
- Later add cross-platform, multiplayer, and non-game transfer tracks rather than distorting the eight core specs.

Later voice-session refinements are appended to each brief and supersede conflicting earlier wording (especially Night Shift scope). Game identities are locked; detailed execution contracts still need review and freeze.
