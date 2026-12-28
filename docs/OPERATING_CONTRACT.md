# Operating contract v0.3 (provisional)

1. **Human-directed, agent-executed.** Owners set intent and decide acceptance. Agents implement, test, critique, iterate and summarize results in a form the owner can use by voice.
2. **Portable.** A fresh agent must be able to continue from versioned artifacts without hidden conversation context. Avoid vendor-specific assumptions in the core method.
3. **Changeable.** Tools, implementation, architecture, and the methodology itself may be challenged and revised.
4. **Observable friction.** Record concrete symptoms, attempted steps, workarounds, and costs. Distinguish observation from speculation.
5. **Evidence before promotion.** Compare changes against a baseline with correctness and cost measures. Preserve negative results.
6. **Independent evaluation.** Do not allow a proposal to change its own acceptance criteria during its evaluation.
7. **Lean context.** Every instruction and handoff has a cost. Prefer minimal task-specific context.
8. **Safe isolation.** Make experimental changes in separate branches or workspaces. Avoid destructive actions and unapproved external deployments.

## Autonomous delivery

Continue from brief refinement through delivery without waiting for routine human review. Make usable results available along the way and incorporate feedback whenever it arrives. Only an explicit owner instruction creates a human review stop. Respect its timing, scope and release condition. Independent technical review remains part of the agent's job.

Measure time and model usage for learning. Neither has a default cap. Keep recoverable work moving across tool failures and session boundaries using the [run record](RUN.md). If a required permission, dependency or material decision is missing, isolate the affected work and continue everything else. No response grants new authority. Record owner acceptance only when given.

## Decision rights

- The owner sets product goals, creative direction and resource limits and decides acceptance and consequential external actions.
- Agents choose and carry out implementation, tests and diagnostics. They record friction and recommend changes based on evidence.
- The evaluator applies the agreed criteria and reports tradeoffs. Any change to those criteria needs a separate record and a new evaluation.

## Unknowns

- Which orchestration and trace-capture mechanisms to use.
- How to compare fresh repositories with shared foundations.
- Which tasks best expose recurring friction across different kinds of software.
