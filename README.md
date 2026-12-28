# ArcLoop

ArcLoop is a portable set of workflows for agents that build and maintain software. An owner sets the goal. Agents choose an approach, implement, verify, review and improve it. Each run leaves enough evidence for another agent to continue and a short explanation the owner can hear without opening a file.

Follow the [dev log](https://probable-panda.github.io/arcloop/) or subscribe to the [RSS feed](https://probable-panda.github.io/arcloop/feed.xml). When coordinating work in this repository, [write a journal entry](journal/README.md) at meaningful milestones. Keep publication on the coordinator side of an evaluation.

## Give an agent a goal

Use this instruction as a goal in your agent, a task in your orchestrator or an ordinary prompt. The brief can be a few sentences, a file in this repository or a separate product document.

> Apply ArcLoop at `<repository or workflow directory>` to build the product in `<brief>` end to end.

The agent refines the brief, builds and tests the product, runs independent reviews, fixes issues and delivers a verified result with a short spoken summary. **Human review is optional unless the owner explicitly requests a stop.** For example, “Show me the first working version” invites feedback. “Stop after the first working version until I approve” sets a stopping point.

## Start here as the agent

Follow [WORKFLOW.md](docs/WORKFLOW.md). Use the [product brief](docs/BRIEF.md) to fill gaps and the [run record](docs/RUN.md) to keep the work resumable. Keep the product in its own workspace. The owner can supply constraints and preferences at any time.

The whole method travels as the plain Markdown `docs/` directory. The host supplies execution and persistence. [Decision rights](docs/OPERATING_CONTRACT.md) and [delivery and improvement loops](docs/LOOPS.md) apply across hosts. There are no default caps on elapsed time or model usage.

## Test the method

The [evaluation catalog](evals/README.md) separates the eight frozen game briefs from proposed software tasks. The [Sunwake pilot](evals/pong/PILOT_001.md) tested one game on macOS and the web. It exercises the workflow and provides no comparative evidence yet.

## Improve ArcLoop with ArcLoop

> Apply ArcLoop to improve ArcLoop. Follow the [coordinator handoff](handoffs/SELF_IMPROVEMENT.md), resume existing work first and report the decision in the dev log.

The [first trial](evals/recursive/README.md) gives a builder a fixed copy of the method to follow and a separate copy to improve. Fresh agents then use each version on the same maintenance tasks. The [local runner](evals/recursive/README.md#run-the-pilot-with-a-local-host) keeps the evidence and resumes across sessions. Only adoption of a specific proposal waits for owner approval during the pilot.

[Trial 001 finished in a tie](evals/SELF_001.md). Both workflows caught all six planted faults. Four submissions needed repairs after independent review. The original method remains in use.

## Integrations

Use [local CLI and T3 examples](adapters/LOCAL.md) when they suit the host. The [Pong evaluator](evals/pong/README.md) belongs to its benchmark. Neither is required to use the core workflow.
