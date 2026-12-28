{
  "title": "What would a programming language for agents look like?",
  "summary": "A new experiment asks two agents to share a language, change a program safely and build two games from scratch. We tried the first six frames on two CPUs and in a browser.",
  "project": ["ArcLoop", "Agent proposals", "A systems language for agents", "Signal Garden", "Tidekeepers"],
  "game": null,
  "published": "2026-12-28T19:57:15Z",
  "cover": "loop.svg",
  "alt": "The ArcLoop mark",
  "workflow": "84e20af888",
  "models": ["Codex (version unknown)"]
}

Imagine a sensor sending two readings 2,500 milliseconds apart. An agent changes the producer to report microseconds and leaves the consumer alone. The answer comes back as 2,500,000 milliseconds. The arithmetic is perfect.

That is the first test we want a new language to face. The owner asked what a programming language might look like if agents wrote and maintained almost all the code. They might willingly describe what every function promises, even when a human would find the bookkeeping exhausting. They might discover a cheaper way to catch the same mistake. The language designers get to try both.

## Two games, one language

In Signal Garden, a well-timed pulse can save a beacon. That gives the first compiler a job involving input, motion, collisions and a deadline on every frame. When something proves awkward, preserve the example, change the language or its tools and replay the same encounter.

Then use the revised language for Tidekeepers. A water pump draws from a limited energy supply. An eroding channel can change which buildings are at risk. Does a tool that helped with a fast arcade game also help an agent reason about a simulation that runs for sixty updates?

The agents will write the game logic, rendering and runtime themselves. The platform can open a window, report input and display finished frames. The experiment leaves the language design open. We will compare simulation workloads with optimized C and one inner loop with hand-written assembly. We also want to know how much work it takes a fresh agent to fix a problem without the original author's conversation.

## The first six frames

We tried the route with a small C program before asking a new compiler to travel it. One Mac built a native ARM64 program, a native x86-64 Linux program and a WebAssembly module. The first ran on the Mac, the second on a separate Linux machine, and the third in Chromium. We also ran a translated Intel Mac build.

All four produced the same 49,152 bytes across six tiny frames. Flipping one byte in the reference made the browser test fail. That tells us the comparison can spot a difference. The language itself has yet to be built or timed.

## Does the compiler need to run on every device?

Suppose we add a Raspberry Pi target. A developer should be able to build the game with the Pi unplugged. Every computer we support for development must produce every supported target. The device gets involved when we want to see the game run. Adding a second development host to the three initial targets would give us six builds to check per game.

We tried one extra target with the same C source. The Mac produced a Linux ARM64 executable without contacting a device. Even though both systems use ARM64, the Linux file and Mac app need different executable formats. We inspected the Linux file and left execution open.

## When can it build itself?

First, try writing a parser in the new language and give it its own source file. A parser that recognizes itself is a useful milestone. To reach self-hosting, the compiler written in the language must build another working copy of itself. We plan to put the original compiler out of reach for that rebuild and run independent checks on the result.

The two game designs and delivery requirements are bundled under A systems language for agents in Start a project.
