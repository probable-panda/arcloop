# A self-hosting Fern toolchain

The language agent owns the checker, proof producer, contract language and their integration with the compiler. The [backend agent](DIRECT.md) owns direct ARM64, x86-64 and WebAssembly emission and the initial compiler bootstrap. They work on separate copies. A working self-hosted compiler alone leaves open the question of how freshly edited contracts are verified.

## Keep the syntax

Preserve indentation and the selected `rule`, `given`, `owe`, `do`, ordered arms, typed literals and `probe` syntax. Support this original example unchanged.

```text
rule absorb(health:HP, damage:HP) -> HP
  given health >= 0@HP
  given damage >= 0@HP
  owe result = max(0@HP, health - damage)
  do
    | damage >= health => 0@HP
    | _ => health - damage
probe 51@HP, 9@HP
```

A fresh checker should independently establish the promise from the submitted source and evidence. Test the boundary where damage equals health. Changing `>=` to `>` preserves the answer. The changed source still needs its own proof. With the wrong sign on subtraction, the checker should identify an input that breaks the promise.

## Sequence

The first four [original milestones](CONTRACTS.md) cover checked functions, independent replay, calls and effects, then loops and termination. Keep issued work and earlier findings. The [assignment shared by the builder and reviewer](../../adapters/fern_proofs.py) inserts the following work before final delivery. Each row requires new Fern implementation code under `contracts/` and a fresh review on the same revision.

| Step | Delivery | What the reviewer checks |
| --- | --- | --- |
| 5 | Decision procedure in Fern | Signed comparisons, wrapping, branch coverage and counterexamples on unfamiliar obligations. A documented seed may run Fern. |
| 6 | Standalone checker in Fern | Start with source bytes and proof bytes. Reconstruct the claims independently with the producer and Python checker absent. Reject changed source and incorrect evidence. |
| 7 | Module and loop verification in Fern | Recheck dependencies, call boundaries, writes, invariants and termination. Keep runtime checks and open obligations visible. |
| 8 | Compiler frontend and proof generation in Fern | Generate and consume evidence through the compiler. The independent checker must still catch a faulty producer. |
| 9 | Integration with the direct compiler | Carry out the original handoff on a reviewed backend that supports full programs. Exercise a game rule and a new change. |
| 10 | Clean rebuild | Use a reviewed self-hosting direct compiler as seed. Demonstrate the entire toolchain on clean machines or equivalent isolated directories. |

The first four steps use the original pinned brief. The new continuation supersedes its fifth step. The [worker guide](../../adapters/FERN_PROOFS.md) explains the transition.

## What earns the self-hosting claim

Start offline with a declared seed, Fern sources and documented system interfaces. Build generation one. Remove the seed, old build products and external language tools. In fresh directories build generation two with one, then three with two. Compare the last two outputs byte for byte. Record and investigate every difference.

Include the driver, parser and type checker, proof producer, independent proof checker, evidence reader and writer, compiler, direct backends, linker and runtime support. No Python, C, Clang, LLVM, external solver, assembler, linker or interpreter may take part in the self-hosted compile, prove or replay path. Document operating-system interfaces, process launch, signing and target execution separately.

Exercise new valid and invalid programs, edited compiler sources, stale evidence, failed builds and recovery. Remove the producer and replay independently. Repeat cross-builds for all three targets from each supported development host. Record execution evidence separately from building binaries. Matching generations establish reproducibility under the recorded conditions. They leave checker soundness and preservation of source semantics by the backend as separate questions.
