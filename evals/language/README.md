# A systems language for agents

[Launch the experimental brief](https://probable-panda.github.io/arcloop/start/?brief=agent-1c20ceb28daeca8e191f) · [Proposal and hypothesis](../proposals/agent-1c20ceb28daeca8e191f.json)

The owner proposed a language whose usual author and maintainer are different software agents. They can afford precise descriptions of intent that a human might find tedious to keep current. Find out when that detail prevents mistakes and when it just costs more work. Two independent reviews passed this brief for a pilot. No language, implementation or benchmark result is implied by that decision.

## Current compiler work

The [direct backend assignment](DIRECT.md) follows the original pilot. It requires the backend itself to be written entirely in Fern and emit ARM64, x86-64 and WebAssembly directly. The original choice of implementation remains part of the historical brief.

The parallel [contracts and proofs brief](CONTRACTS.md) now requires function contracts and machine-checked properties. The [first syntax experiment](../../journal/posts/fern-contract.md) tests whether different implementations can satisfy the same promise. The [self-hosting continuation](SELF_HOSTING.md) requires the prover, independent checker and complete toolchain in Fern. The original pilot below is preserved for comparison.

## What the designers decide

Leave the name, representation, type system, compiler architecture and assurance mechanisms open. A language may target an existing backend. The authors must define original semantics and implement the checks that give them force. Preserve the first usable version. Record which real failure motivated each revision, including ideas that cost more than they saved.

Two relevant precedents illustrate different options. [Anthropic's Rattle](https://github.com/anthropics/rattle) turns contracts into obligations over an intermediate representation. Its proofs have explicit assumptions. [Anomaly's Blood](https://github.com/anomalyco/blood/blob/dev/skills/blood/references/traps.md) reports runtime contract violations with distinct caller and callee diagnostics. Its [toolchain](https://github.com/anomalyco/blood) also supports incremental checks and generated tests. Neither approach is a required feature or an established performance baseline for this experiment.

## Independent development hosts and output targets

The [delivery notes](DELIVERY.md), [Signal Garden](../suite/games/05-signal-garden.md), [Tidekeepers](../suite/games/06-tidekeepers.md) and [game delivery rules](../suite/GAME_DELIVERY.md) travel together with the proposal. The launcher and local coordinator verify the same full input. The extra constraints apply only to the language experiment. Both original game briefs stay unchanged.

Freeze two lists before each run. Start with an ARM64 Mac as the first development host. Each supported host must produce every target locally. A new host adds a row of builds. A new target adds a column across all hosts, even if the target never runs a compiler. Hold the source revision fixed for each game. Keep the first [published packet](https://github.com/probable-panda/arcloop/tree/8e15feb/evals/language) available for comparison. The owner clarified this rule before the first build.

| Initial target | Delivery | Separate execution check |
| --- | --- | --- |
| ARM64 macOS | Native app and scripted replay | Play through the actual window |
| x86-64 Linux | Native headless executable on a matching CPU | Compare step traces and complete outcomes |
| Browser | WebAssembly with a thin browser interface | Exercise ordinary input and compare the same replays |

Check the full table independently, starting from the declared lists. Rebuild both games into empty output directories with the target disconnected and network access disabled. Inspect the compiler, linker and any generated tools that run during the build. Check the actual artifact format, architecture and target ABI against the request. Repeat in reverse order to catch stale caches. Test a missing local prerequisite in a disposable copy and retry after restoring it. An unavailable SDK leaves an explicit gap. Never silently drop that pair or accept a host binary in its place.

For example, two hosts and three targets require six build results per game. Adding an ARM64 Linux target requires two more per game, even if one host already makes ARM64 macOS binaries. Use a second development host to test that expansion before claiming multi-host coverage. A future console port depends on access to the vendor's authorized tools on each host. Never distribute those tools with the brief.

Use a separate authorized runner for reviewed native builds. Keep machine identity and access outside the builder packet. Cross-compiling does not establish native execution. Record any use of translation. A matching framebuffer on a small example cannot establish speed or game correctness.

[The six-frame probe](PROBE.md) checks the development environment before any new language exists.

## Coordinator protocol

Give builders only the frozen workflow and rendered product brief. Keep this page, evaluator cases, competing solutions and earlier verdicts separate. Run a feasibility pilot first. Keep the following measurement choices provisional until the comparison is pinned.

1. **Correctness.** Freeze the program semantics and documented guarantees before drawing evaluation inputs. Have a separate evaluator derive expected results from those rules. Include a clean build, a deliberately invalid edit after a prior success, recovery, a valid near miss and unseen inputs for both clients. A stale executable cannot certify a failed revision. Compare each guarantee against the release configuration actually timed. Record where enforcement happens, the assumptions and what can still go wrong. Passing examples alone cannot establish a universal guarantee.
2. **Performance.** Use a reviewed, idiomatic optimized C implementation on the same native host as a first anchor. Select a meaningful simulation workload per game before tuning. Compare a hand-written assembly loop on the same CPU against its equivalent generated code. Include the loop’s share of total work. A fast loop alone cannot establish game performance. Record median and 95th percentile frame times on each interactive target at the same resolution with identical input. C, Rust and Odin describe the intended peer group. Record exact toolchain versions, optimization flags, algorithms, integer behavior, input sizes, allocation strategy, warm-up and timing boundaries. Hold workload, output and validation semantics constant. Count the cost of safety checks. Make the full result observable and check it outside the timed region. Avoid constant inputs known to the compiler. Report end-to-end time and kernel time separately where possible.
3. **Measurement.** Freeze representative large inputs before tuning. Warm both builds once, then alternate execution order in at least seven paired runs on each workload. Publish every observation, the spread and the ratio of median elapsed times for the same work. The proposed target is a ratio no higher than 1.5 on each client. A slow result on one stays visible. Report peak memory, clean build time, incremental check time and the cost of any offline proofs separately. Recheck noisy results under comparable load. No claim of general parity follows from two programs.
4. **Agent effort.** Give a fresh maintainer the shipped tools, reference, client source and a previously unseen change. No design conversation or prior verdicts. Check the result independently. Count attempts, missed defects, false rejections, calls, elapsed time and available model usage through a verified repair. Retain failed runs and missing measurements. Compare equivalent changes in C with the same model, environment and review procedure. Show the cost of building and maintaining the language separately from marginal effort per change. Include that fixed investment when estimating how many changes would pay it back. These are measurements, with no execution caps.
5. **Improving ArcLoop.** Compare an early fresh maintainer at the first usable toolchain against a first handoff at delivery. Hold the number of independent handoffs, models, tasks and final review constant. Use separate clean contexts and a common final blind check. Record the first reproducible defect, total cost of reaching a verified result and any failures that escape. Put the first fresh maintainer at the Signal Garden milestone in one arm and at final delivery in the other. Use the same change on a frozen client in both arms. Preserve both arms. Compare failures per held-out change. The two games have different workloads, so one being easier than the other cannot establish a language benefit.

For transfer, issue an unrelated scheduling change to new maintainers after the language revisions are frozen. For example, take tasks due at or before the current tick, earliest deadline first, and preserve insertion order on equal deadlines. Move one module to relative delays. Verify that already due work, equal deadlines, later work and a restart still produce the right order. Keep exact fixtures out of the initial brief.

## Follow-up experiment for self-hosting

A self-hosting compiler is written in the language it compiles. Bootstrapping starts with a separate compiler that can build the new implementation. The [Rust compiler guide](https://rustc-dev-guide.rust-lang.org/building/bootstrapping/what-bootstrapping-does.html) documents a working example of successive compiler generations.

1. Save the reference compiler, source, bootstrap subset, backend versions and reference corpus. Keep a path from an empty checkout to a working compiler. For each stage record the machine doing the build, the machine that runs the compiler and the machines its programs target.
2. Implement a parser in the new language. Feed it the source of the parser itself and compare its syntax tree and diagnostics to the reference on both valid and invalid programs. Measure what it costs to support source buffers, recursive data structures, allocation, files and error reporting. This is the first estimate of remaining effort.
3. Migrate semantic analysis, checks and code generation in measurable pieces. Keep an independent suite of expected results. Count unsupported language features, failed builds, regressions, time and model use per piece. Estimate remaining work from those measurements and the components still to port.
4. Use the reference compiler to build the new compiler from source. Use that result to rebuild the same source in an empty directory with the reference compiler inaccessible. Record every external dependency. Ensure a wrapper delegating semantic work to the reference cannot pass. A common assembler, linker or backend is acceptable when declared.
5. Repeat the self-build once more. Compare the last two generations under pinned inputs. Explain nondeterminism or differences before claiming reproducibility. Check independently specified programs, failures and cross-compiled game replays with both generations. A stable binary can still contain the same defect twice.

A first self-build on a single host demonstrates self-hosting there. Native compilers running on both processors, repeatable output and toolchain independence are separate results. Keep publishing measured progress for each.

## Agent maintenance trials

The [Fern, Rust and Odin pilot](maintenance/README.md) preserves the comparison task, working starters, build wrapper and individual measurements. Keep it separate from the original builder brief.
