# Inner and outer loops v0.3

## Inner loop for delivering software

1. Read the [working brief](BRIEF.md), acceptance criteria, current owner instructions and relevant project state.
2. Separate the owner's requirements from preferences. Choose an approach for the smallest observable outcome and record the tradeoffs in the [stack decision](STACK_DECISION.md).
3. Implement in an isolated workspace.
4. Run automated checks and capture reproducible evidence.
5. Record friction and iteration costs as they happen. If evidence changes the stack choice, keep the original decision and record the switch and its cost.
6. Send the [retrospective prompt](REVIEW.md) to the implementing session. Capture what helped, what failed and what to test next.
7. Have a fresh session review code quality and correctness. Fix material issues, capture the fixer's retrospective and start a fresh review. Repeat until both pass on one revision.
8. Exercise the experience, critique the result and verify improvements. Send a concise spoken assessment. Keep owner acceptance separate from routine iteration.
9. Reconcile progress with the whole brief. Continue through the remaining outcomes and [final delivery](WORKFLOW.md). Respect explicit review stops throughout. A feedback invitation never creates a stop on its own.

## Outer loop for improving the method

1. Compare builder retrospectives with independent trace reviews, code findings and execution metrics.
2. Identify recurring bottlenecks and form a testable hypothesis.
3. Propose a scoped change to tools, instructions, architecture, stack constraints or evaluation procedure.
4. Freeze evaluation criteria before the trial.
5. Run baseline and candidate under comparable conditions, ideally with fresh contexts and controlled variations.
6. Compare correctness, effort, reliability, and generalization.
7. Promote, reject or defer with recorded evidence. Preserve failed experiments.

## When the existing tasks miss a problem

A new brief is a valid outer-loop proposal. Identify a gap from the evidence, including repeated ties where both versions pass every check. Design a useful product whose parts interact across milestones. Include a failure case, a recovery path and a near miss that should fail. Explain which change to the method might help, what to measure and how to check the effect on an unrelated product.

Reflect in the author's session. Ask fresh reviewers to check novelty, feasibility, publication safety and how each outcome can be observed. Resolve contradictions before admitting the exact revision as an experiment. Keep the existing suite and scoring rules fixed. Give builders the product requirements alone. Record the hypothesis separately. A successful delivery supplies evidence for a future comparison. It cannot promote its own proposed method.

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
- Evidence locations and any context needed to proceed
