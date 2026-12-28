# Stack decision

Keep one copy per run. Use brief answers and link existing evidence. The decision is part of delivering this game. A full technology survey or a reusable engine is unnecessary.

## Before implementation

- **Inputs** — Record the run ID, brief revision, mandatory constraints and owner preferences. Say when a preference is absent. Identify who chooses and any choices fixed by the experiment.
- **Decision** — Name the stack and versions. Give the strongest plausible alternative and why you expect the choice to work better for this game. Explain any departure from a preference.
- **Prediction** — How will the agent build, change, test and package the game? Identify the most uncertain step, how to check it early and what would make you reconsider. Describe the path to each required platform.

## During the build

Record the UTC start and first playable time with evidence. For a game, first playable means a player can start, use real controls and see the core action produce an outcome. If never reached, keep the last attempt. Use elapsed seconds from the start, including setup and failed attempts.

| Elapsed seconds | Milestone or change | Work and friction | Result, retries and evidence |
| --- | --- | --- | --- |
| | | | |

Add a row for each meaningful iteration. Include the elapsed time from requesting a change to verifying it. Distinguish gameplay, setup, tooling or editor work, testing and platform packaging. Include any manual interventions. If switching stacks, append the trigger, replacement, abandoned work and migration cost. Keep the original clock running.

## After the build

- **Evidence** — Link the exact builds, tests and platform results. Distinguish executed checks from predicted support. List unresolved blockers and console port dependencies where relevant.
- **Cost** — Summarize time to playable, time per verified change, time spent building or maintaining tools, validation effort, failures and human help. Link usage and trace data. Mark unknowns with a reason.
- **Retrospective** — Which predictions held? Identify the most expensive recurring problem and the next experiment that would distinguish a stack issue from a workflow issue.
