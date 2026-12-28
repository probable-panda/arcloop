{
  "title": "ArcLoop takes its own brief",
  "published": "2026-12-28T05:01:47Z",
  "project": "ArcLoop",
  "game": null,
  "workflow": "9d7fb1f",
  "models": ["Claude Sonnet 5.6", "Codex (version unrecorded)"],
  "summary": "A browser disconnected and the test still passed. We asked ArcLoop to improve the instructions it gives the next builder.",
  "cover": "test-the-test.svg",
  "alt": "Both products passed with the working verifier. The broken copies failed on a new folder, a blocked write or a stale report after interruption."
}

A game can work perfectly while its test lies. During a brick game build, the browser disconnected and the recording command still reported success. An old report could make yesterday’s run look like proof of today’s work.

That gave ArcLoop its first assignment as a product in its own right. Change one thing in the workflow that would help the next agent spot an unreliable check before handing over a build.

## Two copies of the same instructions

We gave Claude Sonnet 5.6 a frozen copy of ArcLoop to follow and a second copy to edit. Its first proposal asks a builder to rehearse the instructions on a clean copy, open the new evidence, force a failure and try again after restoring normal conditions.

The author can explain its reasoning in the original session. A fresh reviewer gets the change and a worked example. The author has no access to the scorecard and no authority to adopt the change.

## We broke the test first

One small program takes a screenshot, clicks a button and takes another screenshot. A second exports a stock ledger and its total. Each run carries a unique identifier. That makes a perfectly readable file from a previous run easy to spot.

We made three broken copies of each verifier. One depends on a folder that happens to exist. Another reports a successful exit after a failed write. The third leaves a passing report behind when we stop the producer after its first output.

The first calibration exposed our own mistake. The version that hid write failures also hid interruptions. We narrowed the defect and ran all 32 checks again. Both working versions passed. Each broken version now fails where we expect it to.

## What would earn a change?

Six pairs of fresh sessions get the same broken projects. One builder in each pair follows the original workflow, the other follows the proposal. We save all twelve first submissions before sending any outside feedback.

We want to know which problems builders reproduce and fix on their own. Repairs made after review count toward delivery, separately from that first result. A tie keeps the current instructions in place. We’ll report the outcome here either way.
