# Retrospective and review

After each implementation or fix, save the revision and its evidence. Resume the implementing session for reflection. Start a new session for every review pass. The coordinator carries evidence between sessions and keeps the acceptance criteria fixed.

## Retrospective prompt

Send this as a follow-up in the **same conversation** before providing outside feedback.

> Reflect on the work you just completed. What did you set out to do and what actually worked? Identify the most useful choice and the friction that cost you the most. Include an example, what you tried, evidence and any remaining uncertainty. Separate observed defects from hypotheses about tools or process. What one change would you test next, and how would you tell whether it helped? Leave the submitted work untouched.

Save the response with the implementation session ID, revision and evidence paths. Capture failures too. If the session cannot resume, record the gap and use a separately labeled trace review. Keep the builder's conclusions out of the first code review.

## Fresh review prompt

Give the reviewer the original task and clarifications, fixed criteria, a clean snapshot of the candidate, the full change from the starting revision, launch instructions and reproducible evidence. Include concise reproduction steps for unresolved findings on subsequent passes. Exclude the builder conversation, self-assessment, previous verdicts and unrelated runs.

> Review this revision independently. Run targeted checks and inspect the relevant source. Give separate verdicts for correctness and code quality. For correctness, cover required behavior, edge cases and regressions. For quality, look for concrete problems with maintainability, testability, build reliability and consistency between implementations. Verify any previously reported defects and inspect the rest of the change. For each blocking finding, include location, reproduction, expected and actual behavior, impact and the smallest useful correction. Separate optional suggestions. Return pass, changes required or blocked for each dimension and state what you could not verify. Leave the candidate untouched.

## Before marking a check blocked

Separate observable software behavior, physical properties and human preference. Try the shipped interface with automated input, an installed simulator or an offline browser. Include a failure control. Inspect what the product actually saved or displayed, including after reopening. Preserve the exact build identity, inputs, observed result and a way to repeat the check. Reject stale results and keep evidence from a different revision separate.

If the runner lacks the necessary display or device, identify the smallest remaining check and a suitable authorized environment. Continue other work. A simulated gesture can exercise a drawing tool. Only measurements on hardware can establish physical stylus latency, and a person's preference still needs that person's input.

## Repeat until clean

1. Record the reviewer session, candidate revision, checks and both verdicts. A pass requires both dimensions to pass on the same unchanged revision.
2. Route actionable findings to implementation. Preserve the failed revision. Have the implementer reproduce the issue, fix it, run relevant checks and answer the retrospective prompt in that session.
3. Start another reviewer with a fresh context. Recheck both dimensions, including after a partial pass. A review that changed code cannot certify its own revision.
4. If a review cannot run, restore the missing prerequisite and retry in a fresh session. Repeated disagreement calls for a concrete reproduction against the brief. Keep unresolved work open. Elapsed time, model use and pass count never imply success.

Keep the initial submission, retrospective and review history in the [run record](RUN.md). Clear the current verdicts when code changes. Identify the reviewed revision only after a clean pass.

An optional second opinion can use another provider. Give it the same task and source, omit prior answers and record the evidence it could access. Distinguish a static reading from an executed check. Resolve conflicting claims against the stated criteria and a focused test where possible. Escalate an unresolved material risk even when most reviewers pass.

Keep code review distinct from usability checks, blind quality scoring and owner acceptance. For measured runs, report any corrected revision and extra work separately. Give every arm the same review procedure.

The same-session reflection and fresh review pattern follows the [Flux session design](https://github.com/ambethia/flux/blob/main/docs/design.md#review-loop-flow). ArcLoop routes fixes back to implementation and requires a clean review of the final revision.
