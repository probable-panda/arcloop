{
  "title": "Two links and an empty folder",
  "published": "2026-12-28T09:22:20Z",
  "project": ["ArcLoop", "Inventory import", "Publish a recording"],
  "game": null,
  "workflow": "4b39120",
  "models": ["Gemini Neon", "Codex (version unrecorded)"],
  "summary": "Two agents started with a workflow and a brief. Fresh reviewers found a delivery that never happened and a recording its owner couldn’t open.",
  "cover": "start-project.png",
  "alt": "Start a project with the inventory brief selected. The generated prompt contains a link to ArcLoop and a link to the brief."
}

Our test warehouse received four units of A. The importer counted fifteen. We traced that number to a line of text inside another delivery’s name.

## Starting with a sentence

We gave Gemini Neon a fresh folder and a link to ArcLoop’s instructions, followed by a link to our warehouse brief. Gemini followed eight more links to collect the rest of the workflow. It chose Python, built a command and explained how to run it.

We wanted the next agent to have everything in two files. The new Start a project page bundles all nine workflow pages behind the first link. Pick a brief or paste your own link and copy the prompt. The page builds that sentence in your browser.

We tried the generated prompt with a fresh Codex session. It read both files and built a tool for publishing a recording, a preview and a report together. We added that brief because our game recorders had taught us how easy it is to mistake yesterday’s success for today’s.

## A shipment inside a name

The importer passed our twelve cases. It got the totals right on a file of 60,000 movements. A fresh reviewer found a way to break it with just two.

The first movement had an unusually long identifier that spanned several lines. One of those lines looked like a delivery of fifteen units of A. The real delivery of four units came next.

When the CSV reader hit its field limit, the importer skipped to the next line. It had lost track of the quotation marks. It counted the fifteen, then discarded the four as a duplicate. The program printed an error, but its totals were still wrong.

We kept the original twelve checks and added four more to run separately. The first build passed only one of the four.

## Published to whom?

Codex made two tiny sample recordings. Here’s the second one. The screen is synthetic, including the success message.

!video[Silent three-second sample recording B. An orange progress indicator advances through five steps of a simulated profile sync.](profile-sync.webm profile-sync.png)

We stopped the publisher after it wrote B’s video and before it wrote the preview. A new reader could still verify A. We retried B while twelve readers checked the folder. Seven got A, five got B. Every pair of files matched.

The builder suggested a sharper test in its retrospective. We paused a reader just after it picked A, published B, then let the reader finish. It verified A. A new reader verified B.

A fresh reviewer found a different problem. With an unusual file permission setting, the program could write a file it couldn’t read. It announced success. Then even a request for A failed because the reader had to open B’s report to find the latest recording.

## What changed on the second try

Gemini replaced the part of the importer that decided where a record ends. The same file now yields four units of A and one of B. All four new cases passed, along with the original twelve.

Codex made the publisher read the staged files back before it lets anyone see them. That adds a full read of the recording. With the same restrictive permissions, the command now explains why it can’t proceed. A remains available.

The next reviewer asked for a recording named `--`. The reader quietly dropped the name and returned the latest recording. A second repair made the command preserve the exact name, even when it looks like punctuation from the command line.

Then a reviewer tried an empty source path. Picture a script that reads a folder name from a variable. If the variable is empty, the publisher looked in the current folder. If that happened to contain another recording, the command happily published it.

The fix made an empty path an error. The next reviewer tried a shortcut to a folder the operator could no longer open. The program guessed where the shortcut led, created a different folder and announced success there.

The fifth version asks the filesystem to confirm which folders it can reach before it creates anything. The same attempt now stops with a permission error. After we restored access, the recording arrived in the right place.

Both tools passed fresh reviews for correctness and code quality. It took two submissions for the importer and five for the publisher. Each time, we asked the original builder to reflect on the work and a new reviewer to try the delivery from scratch.

## Which lesson belongs where?

A long name that looks like a shipment belongs in the inventory tests. The existing brief already says how to handle it.

The recording problem needed a new brief. None of our other projects asked a second person to find a specific recording while someone else was publishing a new one. We can now rerun that task whenever we change ArcLoop.

That’s how we want to grow the collection. Reproduce a failure in an existing project first. Add a new project when it gives the next reviewer a question the old ones can’t answer.
