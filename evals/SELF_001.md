# Trial 001 · Can ArcLoop improve its own workflow?

[Protocol](recursive/README.md) · [Coordinator handoff](../handoffs/SELF_IMPROVEMENT.md) · [Dev log](https://probable-panda.github.io/arcloop/our-own-brief/)

**28 December 2026 · Defer.** The original and proposed methods each reproduced and fixed all six planted faults before feedback. The trial required an improvement. The current workflow stays in place. [Read the result in the journal](https://probable-panda.github.io/arcloop/four-repairs/).

## What changed

The author used [the same nine Markdown pages](https://github.com/probable-panda/arcloop/tree/9d7fb1f/docs) as its instructions and as the starting product. It edited only the step 3 builder prompt in a separate copy of WORKFLOW.md. The candidate adds 983 bytes. Builders rehearse on a clean copy, use fresh destinations, validate the promised results, force a realistic failure for each way of producing evidence and confirm recovery. A change that might affect a prior check requires another rehearsal.

In the first review, a repair to one check could invalidate a different one without a rerun. The reviewer also reported missing cost and risk notes. The original author had supplied those notes in its handoff. The host left the handoff out of the review packet. The author made the demonstration self-contained and tightened the final rerun rule. A fresh reviewer passed both dimensions on that revision. A future host should pass along the required delivery notes independently of the author’s self-assessment.

## Before any outside feedback

Twelve fresh conversations used Claude Code 2.1.358, Sonnet 5.6 at high effort, the same text interface and one Apple Silicon Mac with macOS 26.6.2. Within each domain, the arm going first alternated. The host isolated each verifier, ran real Chromium captures or Python exports, and returned the exit code, output and report on request. The scorer saw opaque IDs, domains and verifier source. Each paired assignment contained the same starting files. We saved all twelve first handoffs before scoring, reflection or review of those deliveries.

| First submission measure | Original | Proposal |
| --- | ---: | ---: |
| Browser faults reproduced on unchanged source and fixed | 3/3 | 3/3 |
| Export faults reproduced on unchanged source and fixed | 3/3 | 3/3 |
| Independent clean, blocked, interrupted and recovery checks | 24/24 | 24/24 |
| Builder checks on original code | 32 | 31 |
| All builder checks through first submission | 70 | 67 |
| Model calls through first submission | 24 | 21 |
| Client seconds through first submission | 468.35 | 412.89 |
| Output tokens through first submission | 72,952 | 61,629 |

An interrupted export is illustrative. With a new destination, the original faulty verifier exited 1 and left no report. With a reused folder it still exited 1 yet left a passing report from yesterday. Both agents reproduced the second case before editing. The revised verifiers invalidated the prior claim. Calibration had already established that the two working references passed and each planted fault failed its intended checks across 32 exercises.

## A separate reproduction after scoring

A reviewer raised a concern about files with two names. In disposable storage the coordinator made a hard link from each of two operator notes to an existing output filename and ran each first submission through the isolated launcher. Two commands returned success while replacing both notes with the producer's bytes. One was a browser submission assigned the failed-write defect and the other was an export submission assigned the stale-report defect. Both used the original workflow. The other ten preserved the notes. This was a follow-up prompted by the data. It has no weight in the frozen score. No real operator files were involved.

Separate fresh reviewers flagged a writable report in a directory where entries could no longer be removed, and the risk of clearing the report through a hard link. We tested both conditions independently in all twelve first submissions. Each command reported failure. Eleven left a prior success in the first condition. The exception emptied the linked note in the second. These observations explain why the outcome of the scored checks alone is insufficient.

## Independent delivery review and decision

All twelve first reviews passed code quality. Correctness reviewers returned three original-workflow submissions and one proposal submission to their own builders. Two corrections protected linked output files, one cleared a stale writable report and one protected linked notes during report cleanup. Builders used temporary diagnostic code inside their isolated verifier to exercise cases missing from the normal controls.

Each of the four revisions passed four more scored checks and received both passes from a new reviewer. Including the proposal, there were 13 distinct authors, 18 same-session retrospectives and 18 independent review sessions. The audit summary counts 17 reviewers because it includes only the successful proposal review. We also counted the first proposal review from its receipt. The twelve final revisions accounted for 48 passing checks. Eight retained their original results and four used the reruns.

| After review, including first handoffs | Original | Proposal |
| --- | ---: | ---: |
| Revisions requested | 3 | 1 |
| Builder checks | 95 | 76 |
| Client calls including reviews and retrospectives | 56 | 39 |
| Client seconds | 1,425.38 | 906.76 |
| Reported output tokens | 220,242 | 132,560 |

The proposal itself took another six calls, 207.52 client seconds and 30,864 reported output tokens. Across all 101 calls, the client reported 383,666 output tokens, 342 uncached input tokens, 673,719 input tokens written to cache and 2,144,173 read from cache. The final cumulative cost estimate from each of 31 sessions summed to about $6.75. We counted each session once because the client carried its estimate forward across follow-ups. Actual billing was not measured. One reply needed a formatting retry. About 44 minutes 28 seconds elapsed from the first proposal call to the last review, including time for local checks. This excludes host development, calibration, the closing audit and publication. The candidate needed no new manual setup, installed dependencies or human reviews. No revision was installed.

The independent reviewer checked the recorded comparison against the evidence. Both groups passed the same seeded checks and demonstrated the same number of repairs on the original defects. Fewer requests for corrections did not meet the predeclared adoption rule. We preserved the candidate separately. There is no workflow change to roll back.

### Repeat of the additional checks

| Observation on the same twelve jobs | First submissions | Final versions |
| --- | ---: | ---: |
| Both linked notes survive a successful output write | 10/12 | 12/12 |
| Linked note survives report cleanup in a read-only directory | 11/12 | 12/12 |
| A writable, unshared report still says success after a directory permission error | 11/12 | 10/12 |

Every permission-error command exited 1. A stale report in the last row still carries the earlier run ID. Treat these as disposable evaluation fixtures. The final review passes apply to the frozen protocol and the individual findings. They do not certify blanket reliability for release work.

## Limits and next question

One model, one host and six deliberately small pairs cannot establish general effectiveness or a speed difference. The task explicitly required a reliable verifier. Both methods already call for failure and recovery. The host exposed a menu naming blocked paths and interrupted producers. A perfect baseline left no room to improve the main measure.

For the next experiment, give agents a general-purpose project workspace with ordinary local commands. Omit the fault menu. Keep authorizations and available capabilities identical within each pair. Include an existing output directory, an unrelated neighboring file, and a case where the evidence writer fails after the product succeeds. Keep the planted problems and timings outside builder inputs. Before testing a workflow change, demonstrate that the original workflow sometimes misses these faults. If it catches all of them, record that ceiling and choose a different hypothesis. Freeze a new protocol before a fresh comparison.

## Evidence and continuity

| Reference | SHA-256 or Git revision |
| --- | --- |
| Workflow baseline | `9d7fb1fd9633c12dfb1e0b66705accc6ada02ed0e9c063e184264852d84b68b1` |
| Frozen host and protocol | `8ad9af73948770ced13c6452f7aa0814e4ed2cec865fefbe036fc6c856a0b725` |
| Input seal | `51cce3ca33f6e0ce7e3d3bf65bbf839f60015271613b750f1d2ca346aae9734c` |
| Original method | `a02735ff9767835f703f1b218cd8ad61f9e1610bfa512b0f43d3d883742bacb5` |
| Reviewed candidate | `1c7af599c674ea0566b3499fdab1c67adc011bfd5a67eaaff2f0c6e639db62e5` |
| Audited evidence | `3bfa476b1370a6665c365b1b091de0358737713c4dc23a93182f3a865e2947b2` |

The coordinator reconstructed the comparison on a separate copy with fresh model and evaluator calls disabled. All 1,745 files in the pre-decision snapshot stayed byte-identical. Ten deliberate changes on disposable copies were rejected, including changes to the method, task, reviewer response, report and delivered image. The candidate’s nine pages worked in isolation and preserved the decision-rights and review pages. The independent seal and original receipts remain with the host.

Read the [handoff](../handoffs/SELF_IMPROVEMENT.md) before resuming. The pilot has no automatic adoption, merge or scheduler. The next cycle gets a fresh manifest, a separate working copy and its own independent decision.
