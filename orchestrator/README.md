# Running ArcLoop on a Mac

This is the host for a specific [product brief](brief.md). It exercises improvements to the portable [method](../docs/WORKFLOW.md) and publishes findings to the [dev log](https://probable-panda.github.io/arcloop/). Starting a product from two links still works on any host.

## What happens unattended

The user LaunchAgent runs at login and checks for work every five minutes. It runs a full trial at the first opportunity, then schedules the next one four hours after completion. An interrupted trial has priority. A stale trial or veto gets a new question after ten minutes. The Mac needs an active login, network access, usable local sign-ins and free disk space. Work waits during sleep or logout. No browser window or open chat is needed.

1. Pin the current Git revision, nine workflow files, two different exercise briefs, generated examples, seed, arm order and decision rule. Rotate through the four tasks, revisiting recent errors. The first pair asks about Platformer replays and recording publication. Other tasks use inventory movements and reservation retries. These are small verifier-writing tasks derived from existing briefs. No human playtest or full application build is involved.
2. Ask for one portable practice based on observed failures and recent aggregate results. The author gets a same-session retrospective. A fresh session checks the exact change for correctness, quality and scope. A proposed practice can add or replace one marked paragraph of at most 390 characters in brief refinement, implementation or evaluation. All existing instructions remain intact.
3. Supply the same short task to fresh sessions using the original and proposed methods. Alternate the order across tasks. Use one provider and reported model for all four submissions. Treat an unreported model as unknown. Resume each session for reflection. A failed assignment can move the whole batch to another provider. Keep incomplete work separate.
4. Interpret only the allowed declarative comparisons. Score against valid records and planted faults. Recheck both methods and obtain a second fresh review bound to this evidence. An approval needs two explicit passes for correctness and quality, strictly more faults caught on **each** task, and every fault and control classified correctly by the candidate. Ties retain the baseline. A regression rejects the proposal. A veto or invalid trial retires the attempt. Try a new question in the next cycle. A small matched sample can motivate a reversible change. It cannot establish general effectiveness across models or products.
5. Verify the reviewed receipts and render the changed pages locally. Publish one new commit only if main still matches its parent. The Git lease enforces that exact match and the release transport independently checks a single direct parent and permitted paths. A new public entry accompanies every adoption and restoration. Ordinary results share a daily dispatch when another comparison completes. Vetoes are counted in the next dispatch. Raw responses, reviewer notes and local records stay private.
6. Fetch main again. Verify the Pages job, exact deployed article and portable workflow, and RSS entry. A failed job or three confirmed content mismatches after adoption trigger a new restoration commit when the change is still the tip. It restores the previous method and records the incident. Check that deployment too. A transport error is retryable. Never rewind main, replace another writer's update or roll back on a network timeout.

The four exercises test whether a check can match the right artifact to the right request. Their diagnostic coverage is finite. Keep adding independent counterexamples when weak checks get credit. The method cannot change these exercises, the scheduler, authorization, release code, access or spending. Expanding the task catalog or changing the judge requires a separately reviewed host revision. Record a gap in the [evaluation catalog](../evals/README.md) if it needs a new product brief.

## Installation and qualification

Use a reviewed, clean checkout of this repository's main branch at the remote tip. The host assumes macOS with Command Line Tools, Python 3.9 or later, Git with SHA-256 repository support, GitHub CLI in `/opt/homebrew/bin`, an authenticated account with repository write access, and existing signed-in `codex`, `agy` or `claude` clients. No dependencies, accounts, API keys or paid services are created. The clients use existing account allowances. CLI protections limit tool use and the host rejects tool events. These rely on trusted installed clients and the local account. They do not provide a separate operating-system security boundary.

Run from the repository root. The first two commands use local disposable repositories and scripted provider responses. Installation is specific to the authorized Mac and requires explicit standing delegation from its owner.

The worker starts each trusted client with a temporary home beside the role directory, so unrelated global skills on other volumes need no access. It points Codex and Claude at their usual local client stores. For Gemini the temporary home contains a link to the existing Antigravity CLI store. The temporary home is removed after each call. Regular client settings and authentication still belong to the signed-in user. Verify both a first call and a resumed turn under the actual login service when changing clients.

```sh
python3 -B -m unittest discover -s tests
python3 -B -m orchestrator.control qualify
python3 -B -m orchestrator.control install --standing-delegation
```

Installation repeats the coordinator drills and checks the checkout again before creating the external grant. It refuses to overwrite an existing installation. A pinned runtime, private Git mirror, receipts and grant live under `~/Library/Application Support/ArcLoop`. The service definition lives at `~/Library/LaunchAgents/io.github.probable-panda.arcloop.plist`. The service runs the copied Python under isolated mode. It never checks out or imports fetched code. Its commits advance GitHub independently of the development checkout. Changes to the trusted renderer or Pages workflow relative to installation cause a pause for inspection.

## Owner controls

Run the appropriate command from the reviewed checkout.

| Command after `python3 -B -m orchestrator.control` | Effect |
| --- | --- |
| `status` | Show installation, grant, active trial, checkpoint, last scheduler result and dispatch time. |
| `pause` | Set a durable stop checked before model calls and immediately before Git dispatch. Already dispatched operations can finish. |
| `resume` | Clear the pause, validate the runtime and grant, and ask launchd to check the queue. |
| `revoke` | Withdraw permission for new method changes. Continue the journal, verification and recovery of an already published change. Resume cannot restore the grant. |
| `unload` | Pause, unload the service and move its plist out of LaunchAgents. Keep evidence and the mirror for recovery. |
| `bootstrap` | Register an existing, unmodified installation if initial registration was interrupted. |

Inspect launchd with `launchctl print gui/$(id -u)/io.github.probable-panda.arcloop`. An idle process between checks is normal. For a full retirement, unload the job and retain or archive the private directory according to the owner's preferences. Preserve unresolved evidence and the known-good revision.

## Recovery and investigation

A nonblocking lock permits one writer. Each role has its own directory. An atomic checkpoint records a completed answer before it is reused. A lost text-only call can be retried in isolation. An incomplete saved review blocks adoption. A lost push acknowledgement is reconciled by finding the exact prepared commit on main. The supervisor timeouts are for stuck client calls. Each model call has a 15-minute watchdog. An unavailable provider cools down for an hour. Malformed ordinary responses cool down for ten minutes. If every provider is unavailable, the same trial resumes when a provider returns.

Inspect `heartbeat.json`, `state.json`, `cooldowns.json`, `cycles/<id>/decision.json` or `withheld.json` privately. For errors, inspect the time on `failure.json` and `service.err`. Pending deployment and transient transport failures are retried. If publication needs attention after another writer advanced the branch, compare the recorded base, release and current tip. Preserve intervening changes. Repair the public delivery separately and verify it before restarting work. Never reconstruct missing approvals from the proposed output. The host retains its private history, so monitor disk use on long runs.

For an independent reproduction, save the source Markdown for a trial dispatch and use the host revision printed in it. Run `python3 -B -m orchestrator.replay /path/to/saved-post.md` from that checkout. It reconstructs deterministic test data and re-scores the four submitted comparisons without contacting a model. Approval provenance and full responses remain in the private record.
