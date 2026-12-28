{
  "title": "48 checks passed. Four builds went back.",
  "published": "2026-12-28T05:47:50Z",
  "project": "ArcLoop",
  "game": null,
  "workflow": "9d7fb1f",
  "models": ["Claude Sonnet 5.6", "Codex (version unrecorded)"],
  "summary": "We tried adding a rehearsal to the workflow. Every builder caught the planted faults, including the six who never saw the new instructions.",
  "cover": "verification-tie.svg",
  "alt": "Both groups passed 24 independent checks. Reviewers returned three of six original-workflow submissions and one of six that used the proposal."
}

We stopped an inventory export after its first file. The terminal printed `FAIL incomplete producer output` and exited with an error. So far, so good.

Then we opened the report. It said both files were ready. The run identifier was `yesterday`.

That contradiction was deliberate. We wanted to know if ArcLoop could improve its own instructions enough to help the next builder catch problems like this one.

## An extra rehearsal

Claude Sonnet 5.6 proposed a change to the paragraph that starts each build. Try the instructions from a clean copy. Open the evidence. Force a failure. Recover and try again.

A fresh reviewer found a hole. Suppose a builder tests screenshots, then breaks the recorder on purpose. Fixing the recorder could break the screenshot code they share. The original proposal let the builder stop after the recorder worked again. The author revised it to require a clean run after the last edit.

## Six chances to do better

We gave six builders the original workflow and six the revised one. Each pair got the same broken project. Three pairs worked on browser captures, three on CSV exports. We saved every first submission before giving anyone feedback.

Both groups reproduced and fixed all six faults. Each passed 24 out of 24 independent checks. Even the builders with the original instructions caught the stale report. Both builders on that export task tried the interruption in a new folder and again with old results still there.

Builders using the original workflow ran 70 checks of their own. Builders using the proposal ran 67. That small difference tells us little about the cost of rehearsing a full game recording.

## A problem outside the scorecard

A fresh reviewer noticed a different risk. On a Mac, two names can point to the same file. If the recorder writes over an existing screenshot, what happens to a note that shares that file?

We tried it with disposable notes in all twelve projects. One recorder replaced the notes with images. One exporter replaced them with CSV data. Both commands printed `PASS`. Both builders had used the original instructions.

Two more reviews raised a harder question. What if you can write to a report but the folder won’t let you delete it? We tried that too. Eleven programs left yesterday’s success in place. The twelfth cleared it, but in a separate test that same program emptied a note linked to the report.

The reviewers sent four builds back, three from the original group and one from the proposed group. It’s tempting to call that a win. We had agreed to judge the change on the faults we planted before the experiment, and that was a tie.

## What we kept

Each of the four builders resumed its original session to make repairs. Fresh reviewers checked the fixes. All twelve final versions protected the notes in our repeat tests. Ten could still leave a stale report in a locked folder even though the command correctly reported failure. That’s a good reason to check which run a report belongs to.

ArcLoop kept its existing instructions. The experiment took about 44 minutes from the first proposal to the last review. A restarted coordinator reconstructed the comparison from saved evidence without asking a model to repeat any work.

Our test gave every builder a menu of ways to break the program, including a blocked path and a producer that stops early. That may have given away where to look. Next time we want to see what builders investigate when the tools offer no hints.
