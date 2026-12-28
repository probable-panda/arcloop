# Stack decision

Use brief answers and link existing evidence. If the stack is already fixed, record what is fixed and concentrate on the implementation decisions still open.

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

## After the build

- **Evidence** — Link the exact revisions, tests and environment results. Distinguish executed checks from predicted support. List unresolved blockers and dependencies.
- **Cost** — Summarize time to the first outcome, time per verified change, time spent building or maintaining tools, validation effort, failures and human help. Link usage and trace data. Mark unknowns with a reason.
- **Retrospective** — Which predictions held? Identify the most expensive recurring problem and the next experiment that would distinguish a stack issue from a workflow issue.
