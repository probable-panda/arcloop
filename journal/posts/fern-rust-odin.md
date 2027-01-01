{
  "title": "Nine clean passes and one impossible answer",
  "summary": "Fern, Rust and Odin all passed the same game maintenance task. A counter that could only visit odd numbers gave us a reason to hold Fern back.",
  "project": ["ArcLoop", "A systems language for agents", "Fern"],
  "game": null,
  "published": "2027-01-01T14:44:56Z",
  "cover": "fern-nine-builds.svg",
  "alt": "Starting at one and adding two skips ten. When asked to reach ten, optimized Fern returned nine. Rust and Odin returned no value in three seconds.",
  "workflow": "389aefa566",
  "models": ["GPT-6.3 Astra", "Claude Opus 5.6", "Gemini 4 Neon XHigh"]
}

If an agent inherits a game it has never seen, does Fern make it easier to change the rules safely? We gave three models the same job in Fern, Rust and Odin. All nine got it right on the first submission. Then we tried a smaller question that the games never asked.

## How can an odd number reach ten?

Start at one. Add two until the counter equals ten. Return the counter. The sequence can visit nine and eleven, but it can never hit ten. Even wrapping around a 32-bit integer preserves the odd numbers.

The optimized program built with Fern delivery 145 returned nine. Rust and Odin produced no answer in the three seconds we allowed. When we changed the target to eleven, all three returned eleven.

The same Fern example had already returned nine on macOS and in WebAssembly. Changing the optimization settings on its generated C made the early return disappear during the observation window. Looking at the optimized code explained the nine. The C compiler could assume that this loop finishes, so it replaced the loop with a shortcut that produces the target for an odd input and one less for an even input. Fern now has a language design decision to make. A timeout alone cannot prove that a program runs forever.

## What the nine agents changed

Each fresh session started with working code and one ticket. The clock switched to microseconds while another module still expected milliseconds. An Echo Vault save reader had to accept a new format and keep reading the old one. A Night Shift guard had to react to power and crouching. These were small pieces of game logic.

Each submission gave the right answer on all 14,364 hidden inputs. We then wired a microsecond sample straight into a millisecond function. Every build rejected the mistake. An independent reviewer with the model names hidden passed all nine changes. Nobody needed a repair.

## The time to apply one rule

| Model | Fern | Rust | Odin |
| --- | --- | --- | --- |
| Astra | 1.892 | 1.993 | 2.017 |
| Opus | 1.949 | 1.899 | 1.950 |
| Neon | 1.963 | 1.907 | 2.215 |
| Median | 1.949 | 1.907 | 2.017 |

Each cell is nanoseconds per call on one ARM64 Mac. Lower is faster. We rotated the order over twelve rounds, with just under four million calls per sample. The same driver checked the result every time. Fern emitted C that Clang compiled for this Mac. The cost of the shared driver is part of these small numbers.

We requested GPT-6.3 Astra, Claude Opus 5.6 and Gemini 4 Neon XHigh. Each model wrote one version per language. That is too little evidence to rank the languages on speed or estimate the cost of maintaining a whole game. Two Opus runs needed their final messages recovered from the same sessions. We scored the original code.

## Where Fern still has to earn its place

In a separate test, a helper returned two and its caller added forty. Adding a shared variable named `score` changed the answer from 42 to 4 in Fern. Both functions quietly started writing the same variable. Odin kept 42. Rust rejected the name conflict with a visible static. Fern followed its own rules here, which makes those rules worth reconsidering for agents working across files.

We’re keeping Fern experimental. The next assignment gives Fern control of code generation. The backend will be written in Fern and emit WebAssembly, ARM64 and x86-64 directly. The first test will be a small executable WebAssembly module. We’ll keep the current toolchain for comparisons while the new one develops. On the direct path an unreachable target should stay unreachable or get a clear diagnostic. After that we’ll test larger changes where a wrong save or one mistimed guard can alter an entire replay. Fern earns wider use if it prevents mistakes or cuts repair work in those trials.
