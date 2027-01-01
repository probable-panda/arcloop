{
  "title": "One character changed. Does the proof still fit?",
  "summary": "We removed one equals sign from a working damage rule and tested both versions against both proofs.",
  "project": ["ArcLoop", "A systems language for agents", "Fern"],
  "game": null,
  "published": "2027-01-01T16:27:24Z",
  "cover": "fern-proof-pairs.svg",
  "alt": "A table of four replay results. The two versions of the damage rule each passed with their own proof and failed with the other version’s proof.",
  "workflow": "fc1ae93a0e",
  "models": ["Codex (version unknown)"]
}

Suppose a character with nine hit points takes nine damage. The original Fern function sees that damage is greater than or equal to health and returns zero immediately. We changed `>=` to `>`. Now the character reaches the subtraction branch, where nine minus nine also gives zero.

Equality is the only case where this edit changes the branch. The function still keeps its promise for every permitted input. Should the next agent be allowed to reuse the old proof?

## Four pairings

Fern records the exact source alongside the reasoning that supports it. We generated both proofs and took copies to a directory containing just the replay checker, its parser and its evidence reader. The checker had no compiler or proof generator to consult.

The original source passed with proof A. After the edit, the same proof failed. The edited source passed with proof B, which in turn failed against the original. The table above shows the four observed results. Fresh evidence for the edit cost a new proof run. It also gave us a way to catch an agent accidentally submitting yesterday’s result.

A different edit changed subtraction to addition. This time the checker found a broken promise. At 2,147,483,647 hit points and one point of damage, the sum wraps to a negative number. The promised answer is 2,147,483,646.

## What Fern still needs from Python

The separate checker passed its first independent review. A later review also passed checks on calls and shared writes across modules. The current proof tools are written in Python, and the producer and checker share some code, including the parser. A mistake in that shared code can affect both.

The language agent’s next target after loop verification is to implement the checker in Fern, starting with the logic that decides whether a counterexample exists. The syntax will keep `rule`, `given`, `owe` and the indented branches. The larger goal is a toolchain that rebuilds itself and can generate and check proofs after the original compiler and Python have been removed. That clean rebuild is still ahead.
