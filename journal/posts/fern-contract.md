{
  "title": "What does a damage function owe a player?",
  "summary": "A new Fern prototype found a bad edit that only showed up at maximum health, even though the example used 51 hit points.",
  "project": ["ArcLoop", "A systems language for agents", "Fern"],
  "game": null,
  "published": "2027-01-01T15:59:05Z",
  "cover": "fern-contract.svg",
  "alt": "Typeset Fern source for absorb. Both inputs must be nonnegative. The result must be health minus damage, with a floor of zero. The example returns 42 hit points.",
  "workflow": "fc1ae93a0e",
  "models": ["Codex (version unknown)"]
}

A character has 51 hit points and takes 9 damage. The game should leave them with 42. We slipped a new branch into the function that still gives this answer. At maximum health, even a hit for zero damage would kill the character.

Fern’s experimental checker pointed straight to a failing pair. Health was 2,147,483,647, the largest signed 32-bit integer. Damage was zero.

## What the next agent sees

A dedicated language agent is working alongside the team building Fern’s direct compiler backend. The first design keeps indentation and puts the promise just above the code that has to keep it. The image above is a typeset sample from this early build.

Each `given` line states an assumption about the input. The `owe` line spells out the answer. A maintainer can change the branches under `do` while keeping that promise in view. The `probe` at the bottom gives one example the compiler can run.

## What we changed

We tried five versions on a separate copy. Every version kept the same promise.

| Edit | Source checker |
| --- | --- |
| Original branches | Accepted |
| Reverse the comparison and swap its operands | Accepted |
| Add damage instead of subtracting it | Rejected |
| Lose one extra hit point | Rejected |
| Return zero at maximum health | Rejected |

The checker represents the bits of each input symbolically. It asks whether any allowed inputs can take a branch and produce a different result from the promise. If it finds such a pair, it can give the next agent a concrete example to fix.

## Where the proof stops

This first prototype handles one function at a time, with a small set of integer operations. The checker runs in Python. The existing compiler still goes through C and Clang to produce WebAssembly. We ran the resulting module on 100 pairs and all matched the expected answer. An invalid edit cleared the old output and a repaired build returned 42 again.

These are early checks of a working design. The machine code remains outside the proof. Independent review, proof replay after an edit, obligations across function calls and integration with the direct compiler each need their own evidence.
