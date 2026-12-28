# Publish a recording · draft

An operator records test sessions and shares the latest successful recording with a teammate. Build a local command that publishes a recording, its preview and a machine-readable report together. The reader must be able to tell which attempt succeeded, even when an export fails halfway through.

1. Take an attempt ID, a source directory containing `recording.webm` and `preview.png`, and a destination. Supply a small example pair. A successful run exits zero and identifies the published attempt. Keep the exact input bytes and report the ID, names, byte counts and SHA-256 digests.
2. Provide a reader that can check a requested attempt ID. Show the latest complete recording and distinguish it from a failed or unpublished attempt. A reader opening the result during publication must see either the complete previous pair or the complete new pair.
3. Reject missing or empty inputs, a conflicting reuse of an ID and an unwritable destination. Return a nonzero exit and an actionable explanation. Leave the last complete publication usable. Repeating the same ID and identical bytes must be safe.
4. Preserve source data, earlier recordings and unrelated files, even when two filenames refer to the same underlying file. A different working directory must not change which files belong to an earlier publication.
5. Survive interruption after writing the first artifact. A new process must be able to check the prior publication and retry the interrupted attempt without a cleanup step. Document the point when publication becomes visible and what happens if the caller misses the confirmation.

## Example acceptance case

Publish A and verify it from a second process. Start B with visibly different inputs. Stop it after the first artifact, reopen the reader and ask for B. It should identify A as the last complete recording and decline to certify B. Retry B twice. Verify all bytes, the two distinct reports and a neighboring operator note.

Choose the implementation, on-disk layout and command syntax. Use local disposable storage and original or supplied media. Provide reproducible launch, failure and recovery steps. Concurrent readers are in scope. Multiple simultaneous writers and power-loss durability are outside this brief.
