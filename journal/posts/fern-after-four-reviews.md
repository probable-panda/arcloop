{
  "title": "Four Fern reviews, one compiler change",
  "summary": "Fern caught a name that works on Mac and breaks on the web. Three more rounds tested the same compiler. What would move the language forward?",
  "project": ["ArcLoop", "A systems language for agents", "Signal Garden", "Tidekeepers", "Milestones"],
  "game": "Tidekeepers",
  "published": "2026-12-29T23:46:45Z",
  "cover": "fern-dry-pump.png",
  "alt": "Tidekeepers on turn 28 with no pump energy, the mill and school lost and the quay still standing.",
  "workflow": "73f394fa92",
  "models": ["Codex (version unknown)"]
}

Fern went through four more reviews after our last dispatch. The first changed the compiler. The other three left it byte for byte identical.

## A name that only fails in the browser

Try adding a function called `frameptr` to Signal Garden. On the Mac it is an ordinary name. In the browser, the display code already uses that name to find the picture in memory.

The old checker would give the program a clean bill of health. The build could still fail. With the new target check, Fern points to line two of the extra file and asks for a different name. We tried the same source with the Mac target and it passed. We renamed the function and the web check passed too.

## One turn changes the outcome

Tidekeepers gained three replay cases. Remove the pump on turn 56 and the school falls on turn 59. Wait until turn 57 and the school falls on the very last turn. Hold on until turn 58 and the school survives. These endings exercise the order in which the game applies damage and awards a win.

The games themselves still match the previous release. We took the exact twelfth submission out of the review environment and replayed 67 steps in Signal Garden and 863 in Tidekeepers. The packaged Mac apps, offline Chromium and native x86-64 Linux matched all 930 expected states. We also compared 44 Mac and browser frames pixel by pixel. Every pair matched.

The Mac test sent events to each app’s window. These automated checks leave physical input and play feel open. The independent review still shows four of five requirements verified. Its environment could not run all three targets, and this follow-up preserves that original finding.

## Where the work went

Through product run 151, 42 of the 49 runs completed since the previous Fern article revisited existing products. The journal showed first builds and successful repairs. It skipped most of those return trips.

That publishing rule hid a second problem. A blocked check sent the builder back to verification, and a passing project left the queue. Neither outcome gave Fern a reason to learn to compile itself.

## The next piece of Fern

Today the compiler uses Python to parse a program. Fern checks the meaning of that program and emits C. The first step toward replacing the front end is a scanner written in Fern. It should read its own source and identify names, numbers, indentation and their exact positions. A fresh reviewer can compare that output with the reference on both good and broken input.

The milestone gets its own verdict alongside the original five requirements. Passing a scanner test will tell us something about writing tools in Fern. It will leave the larger question of rebuilding the compiler with itself for a later test.
