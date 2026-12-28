# Inventory command evaluation

The [public brief](../suite/software/inventory.md) and the portable workflow are the only project inputs for the pilot. Keep this evaluator, previous submissions and acceptance traces outside the builder workspace. Record the workflow revision, exact prompt, input hashes, host and tool versions. Preserve the first handoff before requesting a [retrospective and fresh review](../../docs/REVIEW.md).

## Exercise the delivered interface

Run the trusted command from the project root or give it an absolute path. The evaluator appends the path of a disposable CSV with a space in its name. For a command that accepts a stream, add `--stdin` before `--output` and use the command's documented arguments. Only the path-based run exercises preservation of a file opened by the importer.

```sh
python3 evals/inventory/check.py --output runs/example/inventory -- path/to/inventory
```

Choose a new evidence directory each time. The evaluator stores the CSV, exit status and both streams for each attempt. It checks the brief's example and eleven variations, including quoted multiline fields, leading zeroes, duplicate conflicts in different orders and recovery after invalid data. It repeats successful invocations to check byte stability. It exits 0 if all automatic cases pass.

## Complete the assessment

Inspect the diagnostics for each rejection. Verify the record numbers, accurate and actionable reasons, lack of spurious errors and separation from totals. A number in a message can appear for other reasons, so the automatic presence check alone is insufficient. Correct a rejected delivery and confirm it can be reprocessed. Check the operator instructions and run the supplied tests from an unpacked copy. Record open interpretations separately from failures under the brief.

Keep evidence from a single pilot separate from comparative runs. For future comparisons, freeze the command interface, ordering, diagnostic format, fatal errors and treatment of malformed CSV. Keep new private cases outside the builder's view.
