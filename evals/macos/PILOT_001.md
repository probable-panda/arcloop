# A release check from the game pilots

28 December 2026 · [Project brief](brief.md) · [How to run the check](README.md)

During [the game comparison](../FAMILY_001.md) a reviewer found that a Mac package claimed a lower minimum version than the one recorded at build time. The original hosts ran a sufficiently new OS to launch the games. We inspected the six preserved first submissions separately. This check was developed after those handoffs. It does not change their original scores, the playing order, or the portable workflow.

## What we observed

| First submissions | App declaration | Main executable minimum | Result |
| ---: | --- | --- | --- |
| 1 | 12.0 | 12.0 on both architectures | Consistent |
| 1 | 13.0 | 13.0 on both architectures | Consistent |
| 2 | 12.0 | 26.0 on arm64 | Contradiction |
| 2 | 13.0 | 26.0 on arm64 | Contradiction |

We recorded the declared version, architectures and executable targets before testing the new implementation. We used the shipped property lists and the local `lipo` and `otool` commands. These were trusted packages from our own runs. We checked that each first submission still matched its recorded file digests.

## How ArcLoop checked itself

A fresh Codex session received an offline copy of the [workflow](https://probable-panda.github.io/arcloop/start/workflow.txt) from the two-link pilot and the linked design brief. That workflow was unchanged at `7f6fe42`. The builder had no game files or prior measurements. Its tool used `vtool` for the load commands, allowing a comparison with our earlier `otool` results.

The builder's retrospective identified a problem during development. An unfamiliar load command on Intel caused an early exit that hid a contradiction in the Apple silicon build. The delivered command checks each architecture and reports partial coverage as unverified.

The coordinator reproduced the table above. Three available corrections gave consistent results on this check. Nine more probes covered a space in the path, lower, higher and equivalent declarations, an invalid or absent minimum, an invalid or missing binary and an unreadable property list. All 18 results matched the recorded expectations. Before and after file hashes matched.

A fresh reviewer independently checked the command on synthetic thin and universal binaries, old and new build records, per-architecture overrides and a non-macOS target. The six portable unit tests use simulated tool output. All testing took place on one Mac. Other tool versions can produce unfamiliar output. A consistent declaration still needs a launch on the oldest supported OS, including its libraries and APIs.
