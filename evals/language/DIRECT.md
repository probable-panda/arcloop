# Fern direct backend assignment

The original pilot let the implementer choose the toolchain. Its compiler emits C and asks Clang for the target code. Keep that release available to reproduce earlier comparisons. The owner has now asked the dedicated Fern agent to implement its own backend entirely in Fern.

## What counts as direct

The existing Fern scanner, parser and checker can supply the checked program. All lowering, instruction selection and encoding, fixups and binary layout belong in Fern. The backend must write actual instructions and module or executable bytes. Generating C, assembler text, LLVM IR or source for another compiler fails this requirement. Keep operating system and browser interfaces thin. Document signing and any system packaging separately.

A bootstrap interpreter may execute Fern code before the direct compiler can build itself. That interpreter cannot produce target instructions on Fern's behalf. The direct build must work with C, Clang, the old toolchain and old build outputs unavailable. Run comparisons with historical tools separately. No hidden fallback is acceptable.

## Rollout

| Step | Delivery | Independent demonstration |
| --- | --- | --- |
| 1 | WebAssembly | Compile unseen expressions, functions and calls. Execute modules at several inputs. Reject wrong units and unsupported code without stale output. |
| 2 | ARM64 macOS | Emit Mach-O and exercise the native calling convention with nested calls. Compare with the same programs on Wasm. |
| 3 | x86-64 Linux | Cross-build ELF locally on the Mac. Inspect and exercise instructions. Keep emulation and Linux hardware results distinct. |
| 4 | Control flow | Compare branches, short circuits, loops, wrapping arithmetic and traps. Check the unreachable even target separately from the reachable odd target. |
| 5 | Core language | Verify memory, bounds, recursion, errors and cross-module behavior against unseen clients and game simulations. |
| 6 | Self-hosting | Remove the seed and rebuild twice, compare the generations and use them to build unfamiliar clients for every target. |
| 7 | Game delivery | Build both games from shared sources with the direct toolchain. Verify displays, replay traces, frames, speed and recovery. |

The assignment preserves the [host and target rules](DELIVERY.md). Each supported development host must build all three targets offline. Execution is a separate result for each platform. A format header alone cannot prove that a program works. An unavailable execution target stays open.

## Operational handoff

The [host assignment](../../orchestrator/backends.py) supplies the same constraints to the builder and an independent reviewer. The builder continues from the saved compiler and records a retrospective in that session. Each stage needs changed implementation source in the product's direct directory, an independent pass on the requested behavior and preservation of previous checks. The coordinator checks the assignment, source change and review records. The reviewer is responsible for checking behavior, dependencies and absence of fallback under real commands. Private compiler sources and raw results stay with the installation.

The active legacy assignment and pending repairs retain their original instructions. The seven stages take priority over general tool suggestions. Client reports remain in the inbox. The main queue can keep using the established game kit while the backend develops. A separately reviewed kit change is required before switching game builders to a new distribution.
