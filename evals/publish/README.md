# Assess a recording publisher

Start from the [product brief](../suite/software/publish.md) and the [portable workflow](../../docs/WORKFLOW.md). Keep these checks and any prior product outside the builder's workspace. Read the submitted launch and recovery steps. Map the operations below to the product's documented interface before testing. Work as an ordinary user with a disposable destination and original or provided media. Record the host, filesystem and revision.

## Follow a recording through a failure

1. Prepare two visibly different recordings and matching previews. Play both, compute independent byte counts and SHA-256 digests and save a neighboring note. Use a separate process to publish A and another to open it. Compare the report and both files to the originals. Retry A and confirm that the history is unchanged.
2. Stop B after the first artifact reaches staging. Confirm that only one artifact made it that far. In a new process ask for B. The reader should decline B and still identify A. Record how you observed the interruption. A return code alone cannot establish the timing.
3. Retry without cleanup while reading repeatedly. Check every successful result against the two complete reference pairs. Record how many readers saw each pair. If possible, pause one reader after it has selected A, commit B, then resume that reader and compare it with a new one. Label any instrumentation. Sampling readers alone cannot establish this ordering.
4. Start with a fresh destination containing only A and the note. Interrupt the writer of B after publication but before it acknowledges success. Confirm the ID from another process and retry. Read A from a different working directory. A retry of A must preserve B as latest. Verify all reports, the original files and the note.
5. Exercise a missing or empty input, an ID conflict, a blocked destination and a failed second write. Where supported, use a hard link between an input and a neighboring file. Compare bytes before and after every failure. Record any substitutions or untested cases.

## Replay a review finding

On POSIX with a new, empty local destination, publish A normally. Confirm B is unpublished, then run the first publication of B in a subshell with a restrictive creation mask. Use the actual command in place of the example function below.

```sh
(umask 477 && publish_B)
```

The mask can leave the operator able to create a file and unable to read it. Check the resulting permissions on this host. If the system ignores the mask or the account bypasses permissions, mark the probe inconclusive. A writer that returns success must leave a fully readable B. A writer that refuses must leave A usable and B unpublished. Check both IDs in fresh processes, then retry B under ordinary permissions. Do not grant broader permissions to make the drill pass.

Report the first handoff and each revision separately. Establish which attempt a reader can actually verify. Leave multi-writer coordination and power-loss durability outside this brief.
