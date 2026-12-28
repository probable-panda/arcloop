# Operating contract v0.1 (provisional)

1. **Human-directed, agent-executed.** Human owners set product intent and accept creative outcomes. Agents do engineering, QA, and routine review.
2. **Portable.** A fresh agent must be able to continue from versioned artifacts without hidden conversation context. Avoid vendor-specific assumptions in the core method.
3. **Changeable.** Tools, implementation, architecture, and the methodology itself may be challenged and revised.
4. **Observable friction.** Record concrete symptoms, attempted steps, workarounds, and costs. Distinguish observation from speculation.
5. **Evidence before promotion.** Compare changes against a baseline with correctness and cost measures. Preserve negative results.
6. **Independent evaluation.** Do not allow a proposal to change its own acceptance criteria during its evaluation.
7. **Lean context.** Every instruction and handoff has a cost. Prefer minimal task-specific context.
8. **Safe isolation.** Experimental changes occur on isolated branches or workspaces; avoid destructive actions and unapproved external deployments.

## Decision rights

- Human: product goals, creative direction, acceptance, resource limits, consequential external actions.
- Agents: implementation proposals, tests, diagnostics, friction reports, and evidence-backed recommendations.
- Evaluator: applies precommitted criteria and reports tradeoffs; does not silently redefine success.

## Unknowns

- Which orchestration and trace-capture mechanisms to use.
- How to compare fresh repositories with shared foundations.
- Which game specifications best expose meaningful friction.
