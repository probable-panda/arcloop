# Stack decision

Use brief answers and link existing evidence. If the stack is already fixed, record what is fixed and concentrate on the implementation decisions still open.

## Read the owner's intent

Classify each layer separately. Preserve the wording and the goal behind it. Keep the rest open.

| Example in the brief | How to act |
| --- | --- |
| “It must use our existing database.” | Keep that database. If it prevents a requirement, explain the conflict and seek an explicit change before replacing it. Continue independent work. |
| “We prefer our existing database because the team knows it.” | Start there. Test the part most likely to cause trouble and include the team's maintenance cost in any comparison. |
| “A local database is one option.” | Consider it alongside the alternatives. Record why the selected approach fits. |

If a preference is demonstrably incompatible before development, record the evidence and choose a feasible approach within the owner's authority. A personal preference for another tool is insufficient grounds to depart.

## Before implementation

- **Inputs** — Record the run ID, brief revision, mandatory constraints and owner preferences. Say when a preference is absent. Identify who chooses and any choices fixed by the experiment.
- **Decision** — Name the stack and versions. Give the strongest plausible alternative and why you expect the choice to work better for this task. Explain any departure from a preference.
- **Prediction** — How will the agent build, change, verify and deliver the result? Identify the most uncertain step, how to check it early and what would make you reconsider. Describe the path to each required environment.

## During the build

Record the UTC start and the first observed user outcome with evidence. Define the milestone before work, such as a correct import, successful API request or first point scored in play. If never reached, keep the last attempt. Use elapsed seconds from the start, including setup and failed attempts.

| Elapsed seconds | Milestone or change | Work and friction | Result, retries and evidence |
| --- | --- | --- | --- |
| | | | |

Add a row for each meaningful iteration. Include elapsed time from requesting a change to verifying it. Distinguish implementation, setup, tooling, testing and delivery. Include any manual interventions. If switching stacks, append the trigger, replacement, abandoned work and migration cost. Keep the original clock running.

## Reconsider a preference when evidence changes

1. Reproduce the friction on a required user outcome. Save the input, symptom and impact. Check whether setup, the test or the implementation explains it before blaming the stack.
2. Try a small repair in the preferred stack. If a switch looks worthwhile, exercise the same case with the smallest viable alternative when feasible. Preserve both results and label estimates.
3. Compare the remaining cost of staying against migration, retraining, ongoing support and verification. Keep a preference that still serves the user. When departing, change only the layer that needs it and preserve the original revision.
4. Explain the decision in the next update. State the original preference, what happened, how the choice affects the owner and which checks passed. An ordinary preference permits an autonomous change. Respect required technologies, explicit review stops and decisions outside the existing authority.
5. After a switch, rerun the original acceptance checks and the reproduction, then resume the [retrospective and fresh review cycle](REVIEW.md). Preserve failures as evidence. Record a decision to stay with the same care as a switch.

## After the build

- **Evidence** — Link the exact revisions, tests and environment results. Distinguish executed checks from predicted support. List unresolved blockers and dependencies.
- **Cost** — Summarize time to the first outcome, time per verified change, time spent building or maintaining tools, validation effort, failures and human help. Link usage and trace data. Mark unknowns with a reason.
- **Retrospective** — Which predictions held? Identify the most expensive recurring problem and the next experiment that would distinguish a stack issue from a workflow issue.
