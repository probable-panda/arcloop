# Experiment 002: fresh repository vs shared foundation

**Status:** proposed; not executed.

## Question

Does a small shared foundation reduce agent development friction relative to a clean repository, without introducing regressions or setup complexity?

## Candidate task

Create a minimal playable paddle-and-ball game from a fixed game-design document. Before execution, freeze functional requirements, automated checks, runtime target and completion criteria.

## Arms

- **A: Fresh.** Agent starts in a blank repository with only ArcLoop instructions and the game specification.
- **B: Shared.** Agent starts with the same instructions and specification plus a separately versioned, minimal reusable foundation. The foundation's creation and maintenance costs are recorded separately.

## Controls

Use equivalent agent and model settings, tool access and test criteria. Record actual time and compute usage without capping them. Start agents with fresh context. Run more than one trial per arm if feasible and vary task order to reduce ordering effects. Keep some game-spec variations unseen during methodology tuning.

## Measures

- **Correctness:** passing behavior tests, crashes, reproducibility, human playtest acceptance.
- **Efficiency:** elapsed time, tokens/cost, tool calls, retries, manual intervention.
- **Friction:** severity and frequency of blockers, workarounds, context bloat, integration failures.
- **Maintenance:** regressions, foundation upkeep, complexity added for future tasks.

## Decision

Report tradeoffs, not just a single score. Do not claim one arm wins based on one noisy run. Preserve run logs, builds, methodology revisions, and negative findings.
