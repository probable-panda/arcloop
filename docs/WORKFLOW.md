# Build a product with ArcLoop

Given a goal and a brief, take responsibility for delivery. Use this directory on its own. The [operating contract](OPERATING_CONTRACT.md) sets decision rights. Coordinate the work yourself unless the host provides a coordinator. Keep the record and pass each role only the material it needs.

## Use the host you have

> Apply ArcLoop at `<repository or workflow directory>` to build the product in `<brief>` end to end.

Use the mechanism already available. Keep the same outcome, evidence and [completion criteria](#5-finish-the-product) across hosts.

| Host capability | How to carry the goal |
| --- | --- |
| Persistent goal | Keep the whole product as the goal. Track milestones as progress. Check the evidence before marking the goal complete. |
| Orchestrated tasks | Carry the brief revision and run record across tasks. Route each retrospective to its builder and every review to a fresh context. Verify the integrated result before closing the parent task. |
| Plain conversation | Treat the instruction as the goal and work through the steps in order. Save a checkpoint before a context change. Resume from it in the next available session. |

Use existing host controls for resumption, permissions and feedback. ArcLoop requires no background service. If the host lacks a capability, record the limitation and keep working on what can be verified. A saved checkpoint enables resumption only when the host runs an agent again.

## 1. Refine the product brief

Read the supplied brief wherever it lives and inspect the starting state. Use the [brief guide](BRIEF.md) to turn an idea into testable outcomes. Record the source, scope, constraints, assumptions, delivery target and checks in the [run record](RUN.md). A task may create a product, repair a defect or change an existing system.

Map the whole brief to a sequence of usable changes. Start with the highest-risk assumption or the first observable outcome. Keep the remaining requirements visible. Proceed from planning into implementation in the same run.

## 2. Keep feedback open throughout

Offer short updates when there is something useful to assess, such as a working version, a tradeoff or a change in direction. Describe the outcome, evidence, uncertainty and what happens next. Continue working through silence. Incorporate feedback when it arrives, update the brief and recheck affected work. Never infer approval from silence.

Honor an explicit review stop exactly where it applies. Record the owner's words and what releases the stop. If the stop covers the whole project, save the work and wait at that point. If it covers only one action, continue independent work. For example, “Pause the migration until I approve” permits preparing and testing the importer on disposable data. A request for a demo alone leaves work moving.

## 3. Implement each change

Supply the task, starting files and public acceptance criteria in a [fresh workspace](WORKSPACES.md). Use this prompt for work assigned the ArcLoop method.

> Deliver the requested change. State what must work and what must stay unchanged. Check the starting state, choose an approach and explain the main tradeoff. Implement the smallest useful outcome first. Exercise it through the user interface or public API, then finish the remaining requirements. Test failure and recovery. Record the revision, how to reproduce the checks, what failed along the way and anything still unverified. Return a concise handoff and leave the result available for review.

On an existing system, identify the behavior and interfaces that must survive the change. On a new project, make stack selection part of the [inner loop](LOOPS.md). Honor mandatory choices and start with the owner's preferred stack where feasible. Follow the [stack decision guide](STACK_DECISION.md) when the work exposes friction. For open choices, consider an existing platform, a framework and purpose-built code on equal terms. Choose for total effort across building, testing, changing and delivering the product at the required quality. Extract shared tools only when repeated use justifies their upkeep.

## 4. Verify, review and iterate

Keep a short [decision record](STACK_DECISION.md). Resume the builder for the [retrospective](REVIEW.md), then review code quality and correctness in fresh sessions until both pass on one revision. A separate trace review checks where work went, including tools the agent had to build or maintain.

Apply the [rubric](RUBRIC.md) through the real interface. Run a command on representative input, send requests to a service, use a screen with the keyboard or play a match. Agents critique, fix and recheck without waiting for the owner to view artifacts. Any implementation change returns to the retrospective and fresh review cycle. Lead with the verdict, give a concrete observation, state what changed or remains uncertain and recommend the next action. Raise a decision only if it materially affects the outcome and needs the owner. Store evidence with the run.

## 5. Finish the product

Repeat implementation and verification until every in-scope outcome is covered. Integrate the changes and exercise the complete product in each required environment from a clean start. Check the delivered version against the brief, including failure recovery, regression coverage and the final independent review. Supply the result, setup and use instructions, relevant tests and known limits. Distinguish verified delivery, owner acceptance and any actual release. Packaging and local verification can finish while an external action awaits authorization.

Keep working while a useful authorized step remains. A plan, prototype, feedback invitation or elapsed time alone never completes the task. If a dependency blocks all remaining progress, state exactly what is missing and preserve the next action. Save the brief revision, work completed, open checks, review stops and next step as work progresses. On resume, check for new owner input and changed files, then continue from that record.

Close with a short spoken summary of what works, what proves it, any limits and any consequential decision. Leave detailed evidence available without requiring the owner to read it. Send process improvements to the [outer loop](LOOPS.md) separately.
