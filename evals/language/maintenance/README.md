# Can an unfamiliar agent change a game more safely in Fern?

**1 January 2027 · Fern delivery 145 · ARM64 macOS.** Continue a focused reliability trial. Keep Rust and Odin as alternatives. The three languages all handled this ticket. Fern still has independent correctness concerns.

## What we measured

The [ticket](common/task.md) combines a clock change across two files, backward-compatible save validation inspired by Echo Vault and one deterministic Night Shift guard update. Each model received one fresh workspace per language. We bundled the changes for this pilot. That gives nine independent submissions, not 27 independent estimates. These are small rules extracted for comparison. We did not build a full game, play either route, exercise file I/O or measure frame rates.

We used the same signed 32-bit C interface, examples and optimization level. Each starter matched its previous rules on 14,364 distinct inputs before the trial. A private evaluator rebuilt the two edited files with the original bridge and driver, checked every output against the new rules, added a valid call and then passed microseconds to a millisecond-only function. Every valid control built. Every wrong-unit control failed specifically on the type mismatch. Restoring the submitted files reproduced the answers. The common build wrapper deletes an old executable before compiling, so this test cannot establish that a standalone compiler handles failed builds safely.

## First submissions

Each model label denotes a request to the local client. Astra requested GPT-6.3 Astra, Opus requested Claude Opus 5.6 and Neon requested Gemini 4 Neon XHigh. Exact backend versions were not independently attested. The table gives the first submitted result for each pair. All nine passed independent static quality and correctness review with model labels hidden. The language is visible in the source. No agent needed a second submission.

| Model | Language | Correct | Commands | Seconds | ns/call |
| --- | --- | --- | --- | --- | --- |
| Astra | Fern | 14,364 | 7 | 59.4 | 1.892 |
| Opus | Fern | 14,364 | 7 | 48.3 | 1.949 |
| Neon | Fern | 14,364 | 14 | 351.6 | 1.963 |
| Astra | Rust | 14,364 | 5 | 65.1 | 1.993 |
| Opus | Rust | 14,364 | 10 | ≈68.8 | 1.899 |
| Neon | Rust | 14,364 | 13 | 390.9 | 1.907 |
| Astra | Odin | 14,364 | 5 | 57.2 | 2.017 |
| Opus | Odin | 14,364 | 6 | ≈55.4 | 1.950 |
| Neon | Odin | 14,364 | 12 | 334.7 | 2.215 |

Seconds measure elapsed time to the agent's submission, excluding the retrospective and independent checks. Two Opus completion records required recovery from the original sessions. Their times are approximate. Tool calls come from the respective clients, which count them differently. Sessions overlapped and resources varied. The queue started another task as each slot opened, so the three languages for a model did not always start simultaneously. These numbers do not measure financial cost or time to a verified release.

Each runtime is the median of twelve rounds following a warmup. Each round executes 3,932,160 calls per implementation in the same process per sample, with a common checksum verified against an independent calculation. We rotated the order of languages and models. The timed stream mixes intervals, version 2 saves and guard updates. Correctness also covers version 1. The medians across each language’s three implementations were Rust 1.907, Fern 1.949 and Odin 2.017 nanoseconds per call. The driver and call overhead count toward those tiny numbers. This single workload cannot establish a stable ordering.

## What the pass count misses

Six submissions computed elapsed milliseconds and then called the typed delta with zero and that elapsed amount. This is a valid interval under the written rules. It also makes the required delta call largely redundant. The next test should pass actual clock values between independently maintained modules and verify downstream game behavior after a repair.

Separate probes reproduced two higher-priority problems. When an odd counter advanced by two until it equaled ten, optimized Fern returned nine. Rust and Odin returned no value within three seconds. All three reached eleven when asked for eleven. A timeout describes an observation window. It cannot prove nontermination.

A helper computed two and its caller added a local forty. Introducing a shared variable of the same name changed Fern's answer from 42 to 4. Odin retained 42. Rust rejected the conflict with a visible static in the same module. The scoping rules differ. This example tests a particular edit under each language's conventions. Fern's result follows its implicit shared-write rule, so this is a design risk distinct from the loop defect.

## Repeating the comparison

In three separate empty private directories copy the contents of [common](common/) and one corresponding [starter](starters/) directory, including its src directory. Supply only that language’s trusted compiler tools under tool/. The [build wrapper](common/build) uses the nine-file Fern native game export, a rustc installation with bin and lib, or the Odin distribution with its compiler and core libraries. On this run we used Fern 145, Rust 1.100.1 and Odin dev-2026-11-nightly at 9a69916. Fern emits C using the web target for these pure functions, then Clang compiles it into a native ARM64 object. No browser ran in this measurement. The [driver](common/driver.c) uses the macOS monotonic clock. Toolchains, prior submissions and hidden cases stay outside the public packet.

Run each starter before changing anything. Capture first submissions before feedback and continue each builder’s own session for a retrospective. Give reviewers the same task, original bridge and anonymized changes in fresh sessions. Freeze the tests, evaluation rules and tools separately before the next run. Keep compiler failures, provider failures and failed changes separate. Compare repair effort within each model.

Repeat after the compiler corrections, with separate fresh agents for each larger change. Add existing saves, interdependent game state and replays of both routes. Explicitly measure time through independent verification. Expand Fern only if it prevents wrong changes or materially reduces repair work at comparable correctness. If the larger comparison also ties, prefer an established language for new production work and keep the useful checks and game fixtures.
