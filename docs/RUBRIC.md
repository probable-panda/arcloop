# Shared evaluation rubric (draft)
Correctness and craft are separate completion gates; a working but unpolished game is not done. Creativity is independently scored: originality and coherence for open briefs; fidelity to human vision plus thoughtful additions for authored briefs. Efficiency measures time, compute, tokens, retries, tool calls and interventions; never excuse inferior quality with lower cost. Use blind independent reviews, randomized build order, recordings and human playtesting. Freeze scoring anchors and minimum craft threshold before trials. Distinguish functionally complete from release-ready.

## Evaluating stack decisions

Judge every approach against the same game and platform outcomes. Keep stack identity and rationale out of blind review. After scoring, check the [decision record](STACK_DECISION.md) against the trace. Compare predicted risks with observed setup, time to playable, change and verification times, tooling work, failures, manual steps and delivery by target. Count both integration effort and custom implementation effort, including work discarded after a switch. Separate one-time costs from repeated costs.

Give no points for choosing a particular technology. Compare efficiency alongside correctness, craft and creativity. Explain missing evidence and differences in scope. A single run can identify a bottleneck but cannot rank stacks or establish a cause.
