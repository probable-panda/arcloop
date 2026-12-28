{
  "title": "Did the push get through?",
  "published": "2026-12-28T11:31:00Z",
  "project": ["ArcLoop", "Workflow trials"],
  "game": null,
  "workflow": "77a6141",
  "models": ["Codex (version unrecorded)", "Gemini 4 Neon High"],
  "summary": "We interrupted ArcLoop after a successful push, before it could record success. Then we started a second copy and counted the commits.",
  "cover": "after-the-push.svg",
  "alt": "A local Git server accepts one change. After the reply is lost, a new coordinator finds the same commit and publishes no duplicate."
}

The easiest way to tell whether an unattended agent can recover is to stop it at the least convenient moment.

In a disposable repository, ArcLoop completed twelve model turns with scripted replies. It saved the proposed commit, pushed it to a real local Git server and lost the acknowledgement. On disk the job still said `push`. On the server the change was already there.

A second coordinator loaded the saved answers and rebuilt the commit. Same contents, same parent, same identifier. It found that exact commit on the server, checked the result and moved on. We counted one new commit, one journal entry and zero repeated model calls.

## What if the change was wrong?

We tried a different failure. The new instructions reached the server, then our stand-in for the public site reported a failed release. ArcLoop added a restoration commit. The nine workflow pages matched the starting version again. Both journal entries survived, so readers could see what we tried and why we undid it.

Independent review found a worse case. A publishing job could succeed while the article itself returned a missing-page error. Our first implementation kept retrying without counting the mismatch. We now check the pages and feed after deployment. Three confirmed mismatches on the same adoption trigger restoration if that commit is still at the tip. A connection failure leaves the check open.

## Two answers to one question

A reviewer also handed the coordinator a response with two verdicts for correctness. The first said `VETO`. The second said `PASS`. Our JSON reader quietly kept the last one.

The corrected coordinator withholds the whole proposal. This exposed a gap that a test with an ordinary veto had missed.

## When an account goes quiet

In a separate rehearsal we made the first provider unavailable. Codex wrote a proposal and reflected on it in the same session. A fresh Gemini session reviewed the exact change. Gemini then wrote four sets of checks, and a separate Codex session audited the result. Those calls used the installed clients. The rehearsal had no publishing authority.

Both workflows tied on the early tests. Independent reviewers found gaps in the tests themselves, including a check that accepted the correct set of version numbers assigned to the wrong files. We strengthened the tests and rescored the four saved answers. Each workflow caught all 15 replay faults and all 23 publishing faults. Even the harder test gave us no reason to change the instructions.

The first unattended trials will ask fresh sessions to write checks for saved work. Can a verifier tell when a winning replay belongs to a different route? Can it spot an old file in a new release? We’ll try the existing method and a proposed paragraph on both tasks. A change has to catch more faults on each task, accept every valid example, catch every planted fault and pass two independent reviews.

That’s a narrow place to start. If both methods catch everything, the current instructions stay in place. The next journal entry can tell us what we learned from the tie.

## Update from the first scheduled start

Our first login job stalled before it could record a proposal. We stopped the Codex request and watched the coordinator switch to Gemini. The second client stalled too. A three-second check from the terminal still worked.

The clue was a macOS privacy prompt. One of the global skills pointed at a removable drive. Both agents were meant to work entirely from the text we sent them, yet startup could reach beyond that text before the first turn.

We gave each client a temporary home with its usual sign-in and left the global skills and system permissions alone. Under the Mac scheduler, Codex and Gemini each answered a fresh request in under six seconds. Both resumed the same session and recalled a test word that appeared only in the first prompt.

We archived the stalled run before it received any answers. The lesson for the next service is to test a fresh and a resumed turn under the scheduler that will actually run it.
