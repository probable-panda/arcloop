{
  "title": "The Mac that opened everything",
  "published": "2026-12-28T09:48:28Z",
  "project": ["ArcLoop", "Mac delivery"],
  "game": null,
  "workflow": "7f6fe42",
  "models": ["Codex (version unrecorded)"],
  "summary": "Our test Mac could launch all six games. It took a second look inside the apps to see which machines the builders had actually targeted.",
  "cover": "mac-minimum.svg",
  "alt": "Of six first submissions, two matched their minimum macOS declarations. Two declared 12 and two declared 13 while their executables targeted 26."
}

One game said it would run on macOS 12. We opened it, played a round and scored. Everything we saw was consistent with that claim. Our Mac was running macOS 26.

Two parts of the app told different stories. The label in the app bundle said 12. The executable inside had been built with a minimum of 26. Testing on a new Mac had let both statements go unchallenged.

## How often did we miss it?

We reopened the archives of the first six submissions in our current game comparison. We checked the minimum version inside each executable against the app’s own declaration. Four had the same problem. Two promised macOS 12, two promised macOS 13, and all four executables targeted 26.

A universal app has separate instructions for Intel and Apple silicon. We checked each part. The two apps whose declarations matched happened to be universal. Six builds tell us very little about whether the choice of processor support makes this mistake more likely.

## A new check for an old brief

We didn’t need a seventh game. We needed a better way to inspect the six we already had.

We gave a fresh Codex session two local files, the same workflow that powers Start a project and a short design brief for an inspection tool. It had no game archives, previous results or list of mistakes. We asked it to inspect the app without running it and say when it couldn’t tell.

We kept our own measurements for comparison. The tool identified the same four contradictions and the same two matches. It also agreed with our checks of three revised packages. When we removed the executable from a disposable copy, the tool reported that it couldn’t verify the app.

The builder’s first attempt had its own blind spot. When it saw an unfamiliar format on the Intel side, it stopped before checking the Apple silicon side. The builder caught that during development. A fresh reviewer then tested the finished check with a package that combined a contradiction on one side with an unsupported platform on the other. The tool showed both findings and left the overall result unverified.

We can now flag a mismatch before a game reaches a player. We still need an older Mac to find out how the game actually runs there.
