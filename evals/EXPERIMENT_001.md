# Experiment 001: methodology shakedown

## Pilot first

Use [one isolated pilot](pong/PILOT.md) to find where stack selection, building, testing and iteration cost the agent time. The builder receives the [brief](suite/games/01-pong.md), [execution contract](pong/CONTRACT.md), pilot task and [stack decision template](../docs/STACK_DECISION.md). No stack preference is set. Hold the game and platform outcomes fixed. Keep the submission, decision record, traces and evaluation outside future builder inputs.

Review the first playable build, one verified change, tooling and test effort, failed attempts and support demonstrated per target. Record which uncertainties remain. One observation can motivate a policy test. It cannot establish which stack is cheaper.

## Choosing the comparison policy

The pilot does not preselect a stack or determine how much freedom A, B and C get. Before comparison, record the question and pick a policy from the evidence.

| Question | Design |
| --- | --- |
| How does each method deliver the whole game, including stack selection? | Give all arms the same freedom and owner inputs. Treat the chosen stack as part of the outcome. |
| How does the method affect work on a particular stack? | Hold the stack and tool versions constant across all arms. |
| Does freedom to choose change the result? | Repeat each arm under both policies. Compare within each policy before comparing across policies. |

Keep owner requirements and preferences identical within a comparison. Preserve switch costs. A difference between two builds on different stacks cannot by itself explain the effect of the method.

## Comparison

All arms receive the Pong brief and execution contract. Freeze the stack policy, target environments, independent tests, craft rubric, model settings and completion criteria across arms before execution. Measure elapsed time and model usage without capping them. For a baseline without methodology prompts, the evaluator records observed choices from artifacts and traces and marks unobserved rationale unknown.

Run a cold-start handoff check first. Use fresh isolated sessions. A receives only the common inputs. B adds ArcLoop v0. C adds a revised methodology proposed after an independent retrospective of B. Keep prior builds out of builder context and blind subjective reviewers to condition.

Snapshot each submission before the [follow-up retrospective and review loop](../docs/REVIEW.md). Send the retrospective prompt after the implementation turn so the baseline sees no methodology during its build. Report first-submission results separately from results after fixes. B's independent retrospective uses both the builder's account and the external evidence. It cannot revise the tests or acceptance criteria for C.

Capture traces, builds, correctness by target, craft, creativity, tokens, time, retries, tool calls and interventions. One trial per arm validates the harness only. Replicate before performance claims. Experiment 002 compares fresh versus shared foundations after this harness works.
