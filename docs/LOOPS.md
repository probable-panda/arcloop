# Inner and outer loops v0.2

## Inner loop: deliver software

1. Read the task, acceptance criteria, and relevant project state.
2. Separate the owner's requirements from preferences. Choose a stack for the smallest playable slice and record the tradeoffs in the [stack decision](STACK_DECISION.md).
3. Implement in an isolated workspace.
4. Run automated checks and capture reproducible evidence.
5. Record friction and iteration costs as they happen. If evidence changes the stack choice, keep the original decision and record the switch and its cost.
6. Review correctness independently where practical.
7. Present the artifact and unresolved risks for human acceptance.

## Outer loop: improve the method

1. Collect friction reports and execution metrics from inner-loop runs.
2. Identify recurring bottlenecks and form a testable hypothesis.
3. Propose a scoped change to tools, instructions, architecture, stack constraints or evaluation procedure.
4. Freeze evaluation criteria before the trial.
5. Run baseline and candidate under comparable conditions, ideally with fresh contexts and controlled variations.
6. Compare correctness, effort, reliability, and generalization.
7. Promote, reject, or defer with recorded evidence; preserve failed experiments.

## Minimum friction record

- ID, date, task/run ID, environment and methodology revision
- Observed symptom and exact reproduction steps
- Expected vs actual result
- Workaround, retries, time/tokens/tool calls when available
- Suspected cause (explicitly labeled hypothesis)
- Proposed improvement and how to test it

## Minimum handoff

- Goal and acceptance criteria
- Relevant documents and repository revision
- Current state and completed work
- Known blockers and risks
- Next concrete action
- Evidence locations; no assumptions about prior chat context
