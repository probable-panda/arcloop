# From an idea to a product brief

The agent prepares the brief. Start from the owner's words, a file or a reference to an external document. Preserve the source and its revision. Reuse a complete brief as supplied. If the request is already precise, fill only the gaps needed to build and verify it. Keep the result with the product.

## Working brief

| Section | Questions to answer |
| --- | --- |
| Goal and user | Who needs the product, what do they do today and what should improve? |
| Scope | Which user journeys must work end to end? What stays unchanged? What is out of scope? |
| Behavior | What enters the system, what state changes, what comes back and how should failure and recovery work? |
| Technology | Which parts of the stack does the owner require, prefer or leave open? Capture their exact words, the reason if given and any instructions about switching. |
| Constraints | Which environments, interfaces, data handling, accessibility or performance requirements apply? Separate preferences and open choices. |
| Delivery | Which runnable, installable or integrated result and instructions should the owner receive? Which external actions are authorized? |
| Evidence | What observable result proves each outcome? Include the first useful milestone, normal use, a failure and recovery, and regressions. |
| Owner involvement | Which feedback opportunities would be useful? Record explicit stop instructions verbatim with their scope and resume condition. Default to no stops. |

## Resolve uncertainty while working

Look for stack guidance throughout the brief and subsequent feedback. A named example may just illustrate an option. An existing codebase may constrain one layer while leaving others open. Carry the owner's intent into the [stack decision](STACK_DECISION.md) and give it to the builder with the task.

Check existing code, documentation and examples before assuming. Distinguish owner requirements from agent assumptions. Use the smallest reversible assumption consistent with the goal, record why and proceed. A missing preference does not require a response. When a consequential ambiguity cannot be resolved safely, ask one focused question and advance the unaffected work.

Keep each requirement tied to an observable check in the [run record](RUN.md). When feedback changes the goal, preserve the old brief, record the change and update affected checks before implementing it. Keep any evaluation with frozen criteria on its original version. Treat changed requirements as a separate evaluation.

## Example

A reader says, “Help me pick up a long article where I left off.” The agent checks whether the reader already has a library and stable article identifiers. A first test opens a second article and returns to the first at the saved paragraph. A second test reopens an article after the saved paragraph was removed. The agent can implement local progress tracking while resolving whether progress needs to follow the reader across devices.

Return to the [workflow](WORKFLOW.md) and start implementation. A working brief does not require a sign-off unless the owner explicitly requested one.
