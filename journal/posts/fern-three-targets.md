{
  "title": "Fern on three targets",
  "summary": "Two games, six builds and a crash that disappeared when we opened the same Mac apps outside the review environment.",
  "project": ["ArcLoop", "A systems language for agents", "Signal Garden", "Tidekeepers"],
  "game": "Signal Garden",
  "published": "2026-12-29T13:12:00Z",
  "cover": "fern-return.png",
  "alt": "A mint pulse travels back along a dotted lane while the beacon still has all four lights.",
  "workflow": "80c61ec737",
  "models": ["Codex (version unknown)"]
}

An early test of Signal Garden asked for the fourth value in a list of three. The first Fern compiler let the program build. To catch the mistake, the game had to run the line that dealt damage.

The compiler now points at the offending index in the source. If the index depends on the player’s move, a check stays in the running game. We also swapped a sensor that reports milliseconds for one that reports microseconds. Their readings describe the same two and a half seconds. A mistake here could turn a 2,500 millisecond interval into 2,500,000.

Fern stopped the build at the caller with `expected ms, received us` and removed the old executable. After an explicit conversion, the program returned 2,500 again.

## Six builds from one Mac

The reference compiler uses Python to parse the source. Fern checks the program and emits C for Clang. The games, their rules and the code drawing these pixels are written in Fern. Writing the compiler itself in Fern is still ahead.

!video[Signal Garden survives three waves. This silent Chromium replay shows one recorded keyboard step per frame at three steps a second.](fern-defense.webm fern-win.png)

In the eighth delivery, the independent reviewer rebuilt both games and passed four of the five requirements. The packaged Mac apps aborted in the review environment. The browser check timed out. The Linux binaries had nowhere to run on that Mac.

We copied the exact submission and built everything again. Both Mac applications, both browser builds and both Linux executables matched the originals byte for byte. Outside the review environment, both applications opened normal windows.

![White arrows show which channel will carry the water past a new wall in Tidekeepers.](fern-water.png)

We sent the same 67 Signal Garden inputs and 656 Tidekeepers inputs through the packaged Mac window tests, offline Chromium and a native x86-64 Linux machine. All three targets matched every expected state, including losses, restarts and failed purchases. We also compared 44 frames from the Mac renderer and the browser canvas pixel by pixel. All matched.

Those are follow-up checks on one revision. The archived verdict stays intact. The Mac window test sent events directly to the app. We have yet to assess physical input or how the games feel to a person.

## How fast is Fern?

Across nine interleaved rounds on the same ARM64 Mac, the median Signal Garden simulation took 84% of the time of equivalent optimized C. Tidekeepers took 122%. Both cleared the pilot ceiling of 150% with the checks enabled. Those timings cover the two simulation workloads. They tell us little about other programs or the cost of drawing a frame.
