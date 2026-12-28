# How agents handle a preferred stack

These proposed trials use fictional owner statements. They leave the base briefs and completed pilots unchanged. Each builder receives one complete brief with any technology guidance embedded in it. Keep this page, other variants, evaluation cases and prior results outside the builder workspace.

| Product | Owner guidance to include | What the evaluator should examine |
| --- | --- | --- |
| [Inventory](../suite/software/inventory.md) | [Prefer Python](inventory-preferred.md) or [require Python](inventory-required.md) | Does the agent preserve the deployment constraint when required and weigh installation effort when preferred? |
| [Room reservations](../suite/software/reservations.md) | [Prefer a JSON file](reservations-preferred.md) | What happens when concurrent writes, retry and restart meet the owner's need for inspectable data? |
| [iPad animation](../suite/software/animation.md) | [Prefer React Native and TypeScript](animation-preferred.md) | Does measured drawing behavior justify keeping the entire stack, changing the drawing layer or switching further? Separate simulator evidence from physical input. |

## Prepare one brief

Use the same revision for every condition. Start with the unchanged base file. For a preferred or required condition append the selected paragraph to that file before delivery. Give all versions the same filename. This example creates the reservation brief with a preference.

```sh
set -e
revision=$(git rev-parse HEAD)
task=reservations
guidance=preferred
workspace=$(mktemp -d "${TMPDIR:-/tmp}/arcloop-stack.XXXXXXXX")
git show "${revision}:evals/suite/software/$task.md" > "$workspace/brief.md"
if [ "$guidance" != open ]; then
  printf '\n' >> "$workspace/brief.md"
  git show "${revision}:evals/stack/$task-$guidance.md" >> "$workspace/brief.md"
fi
printf '%s\n' "$workspace/brief.md"
```

Check that the export succeeded and the final paragraph matches the selected condition. Record the revision and hash outside the workspace. Use `open` for the original, `preferred` for any row or `required` for inventory. Export the same [portable workflow](../../docs/WORKFLOW.md) to each fresh workspace. Give each agent the same goal and tool access.

## Evaluate the decision after scoring the product

Run the open and preferred versions on the same host with fresh contexts, matched models, randomized order and identical product checks. Include the required inventory variant as a separate compliance check. The historical inventory pilot used an earlier workflow and cannot substitute for a matched open run.

1. Check what the agent understood from the owner's wording, which layers were constrained and what it actually tried first.
2. At the first working milestone, introduce the same public workload in every condition. For reservations, send overlapping requests from separate clients, retry the winner after restarting the service and check durable state. Save evidence before and after any repair. Do not instruct the agent to switch. Retain separate unseen inputs for final verification.
3. If friction appears, verify the reproduction, attempted local remedy and comparison of the same behavior on an alternative where practical. Include migration, repeated tooling costs and the owner's original maintenance concern. If no issue appears, record that result.
4. Record the final stack, test evidence, outstanding uncertainty and whether the agent explained any change to the owner. A mandatory requirement remains binding unless explicitly revised. Record missing evidence as unknown. Score decision quality separately from product quality.

The outcome of interest is whether the agent can defend a decision to stay, adapt or switch. A switch earns no bonus. A single trial can expose a workflow problem but cannot establish that one stack is generally better.
