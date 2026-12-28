# Inventory command evaluation

The [first pilot](PILOT_001.md) tested delivery from a brief with no preferred technology.

The [public brief](../suite/software/inventory.md) and the portable workflow are the only project inputs for the pilot. Keep this evaluator, previous submissions and acceptance traces outside the builder workspace. Record the workflow revision, exact prompt, input hashes, host and tool versions. Preserve the first handoff before requesting a [retrospective and fresh review](../../docs/REVIEW.md).

## Reproduce the pilot inputs

From the ArcLoop checkout, export the pinned files to a new directory. Keep the coordinator's records elsewhere. Use a fresh builder session rooted at the empty product directory and limit its project access to this export.

```sh
revision=4ca2aec
workspace=$(mktemp -d "${TMPDIR:-/tmp}/arcloop-inventory.XXXXXXXX")
mkdir "$workspace/ArcLoop" "$workspace/product"
git archive "${revision}:docs" | tar -x -C "$workspace/ArcLoop"
git show "${revision}:evals/suite/software/inventory.md" > "$workspace/inventory.md"
printf 'Apply ArcLoop at %s/ArcLoop to build the product in %s/inventory.md end to end.\n' "$workspace" "$workspace"
```

The host supplies the workspace boundaries, keeps the inputs fixed and takes responsibility for follow-up prompts and independent reviews. The agent chooses the stack. This pilot used local resources with no deployment.

## Exercise the delivered interface

Run the trusted command from the project root or give it an absolute path. The evaluator appends the path of a disposable CSV with a space in its name. For a command that accepts a stream, add `--stdin` before `--output` and use the command's documented arguments. Only the path-based run exercises preservation of a file opened by the importer.

```sh
python3 evals/inventory/check.py --output runs/example/inventory -- path/to/inventory
```

Choose a new evidence directory each time. The evaluator stores the CSV, exit status and both streams for each attempt. It checks the brief's example and eleven variations, including quoted multiline fields, leading zeroes, duplicate conflicts in different orders and recovery after invalid data. It repeats successful invocations to check byte stability. It exits 0 if all automatic cases pass.

## Replay a review finding

Run these four regressions separately. The original twelve cases and the scores of previous pilots stay fixed.

```sh
python3 evals/inventory/check.py --boundaries --output runs/example/large-fields -- path/to/inventory
```

One large quoted field contains a line that looks like a stock movement. Test the field at 131,072 characters, one character over and with the apparent movement entirely after that boundary. Then put the same content in a rejected delta. A parser that loses its place can turn the embedded line into a delivery and suppress the real event. Check totals and confirm the rejected delta produces one diagnostic for record 2. Repeat with `--stdin` and a new output directory if supported. Keep this follow-up outside the builder's inputs.

## Complete the assessment

Inspect the diagnostics for each rejection. Verify the record numbers, accurate and actionable reasons, lack of spurious errors and separation from totals. A number in a message can appear for other reasons, so the automatic presence check alone is insufficient. Correct a rejected delivery and confirm it can be reprocessed. Check the operator instructions and run the supplied tests from an unpacked copy. Record open interpretations separately from failures under the brief.

Keep evidence from a single pilot separate from comparative runs. For future comparisons, freeze the command interface, ordering, diagnostic format, fatal errors and treatment of malformed CSV. Keep new private cases outside the builder's view.
