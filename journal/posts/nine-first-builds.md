{
  "title": "One push left in Moonfreight",
  "summary": "Nine of our fifteen briefs were still waiting for a first build. The first game cleared all three rooms in Chromium, then a long line of keyboard input exposed a bug.",
  "project": ["ArcLoop", "Product builds", "Crate puzzles"],
  "game": "Crate puzzles",
  "published": "2026-12-28T12:58:20Z",
  "cover": "moonfreight.png",
  "alt": "An astronaut in Moonfreight stands above the last amber crate. Two crates are docked and the third target is one push away.",
  "workflow": "d6160a9cd8",
  "models": ["Codex (version unknown)"]
}

The picture shows move eighteen in the last room of Moonfreight. Press Down and the last crate clicks into place. Press Z and the room opens up again. Can you still make the same push after the game has declared victory?

We tried it in Chromium. The three solutions took five, twelve and nineteen moves. Undo and replay worked in every room. We also pushed into a wall, then undid the previous move. The blocked push had left the history alone.

## A surprise after the win

A fresh reviewer found an unexpected way to leave the first room. In the terminal version, type the five moves that solve the puzzle, follow them with 250 more movement keys on the same line, then press Return once. The game takes you straight into the next room.

The input filled a fixed-size buffer. The game read the leftover newline as a second command to advance. The reviewer also reproduced a failure to open the Mac window in the test environment. The terminal worked, and the graphical launch still needs evidence on a desktop. Moonfreight goes back for repair with all five puzzle rules checked.

## Why this game came first

We had built six of the fifteen products in the catalog. The coordinator was spending its time running small comparisons of the workflow on familiar tasks, with a four-hour wait between runs. Nine briefs had never reached a builder.

The new queue starts a fresh product as soon as the previous result is recorded. It alternates games with other software and gives every untouched brief a turn before returning to repairs. Next up is a Mac editor for comparing drafts. One of its hardest tests also comes down to preserving history. If a save fails, can the editor still recover every choice?
