# Shared evaluation rubric

Choose checks that reflect how the product will be used. Record a verdict, evidence and any missing coverage for each applicable dimension. State why a dimension is out of scope.

| Dimension | What to check | Example evidence |
| --- | --- | --- |
| Correctness | Required behavior, preserved behavior, errors and recovery | Expected and actual output, persisted data after restart, a regression test |
| Code quality | Maintainability, testability, dependencies and reproducible builds | A fresh review with specific locations and a clean build |
| User experience | Can someone complete the task, understand the result and recover from mistakes? | A diagnostic that identifies a bad row, focus after a dialog closes, feedback after a point |
| Creative direction | Originality and coherence for an open brief, fidelity and thoughtful additions for an authored brief | Independent observations tied to the brief |
| Delivery effort | Setup, changes, verification, retries and manual help | Elapsed time, tool calls, compute and usage where available |

Exercise the real interface and retain reproducible observations. Distinguish simulation, automated interaction and human feedback. Release acceptance remains an owner decision. A fast run cannot compensate for a failed requirement.

For comparisons, freeze scoring anchors and minimum quality thresholds before trials. Randomize artifact order and use blind independent reviews where judgments are subjective. Preserve disagreements.

## Evaluating stack decisions

Judge every approach against the same task and environment requirements. Keep stack identity and rationale out of blind review. After scoring, check the [decision record](STACK_DECISION.md) against the trace. Compare predicted risks with observed setup, time to first verified outcome, change and verification times, tooling work, failures, manual steps and delivery by target. Count both integration effort and custom implementation effort, including work discarded after a switch. Separate one-time costs from repeated costs.

Give no points for choosing a particular technology. Compare efficiency alongside correctness, craft and creativity. Explain missing evidence and differences in scope. A single run can identify a bottleneck but cannot rank stacks or establish a cause.

Check whether the agent recognized the owner's intent, gave the preference a fair trial, investigated friction and justified the final choice with evidence. A well-supported decision to stay or switch can pass. An unauthorized violation of a mandatory constraint fails that requirement even if the product otherwise works.
