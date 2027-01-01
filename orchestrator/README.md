# Running ArcLoop on a Mac

This is the host for a specific [product brief](brief.md). It exercises improvements to the portable [method](../docs/WORKFLOW.md) and publishes findings to the [dev log](https://probable-panda.github.io/arcloop/). Starting a product from two links still works on any host.

## What happens unattended

The user LaunchAgent starts at login. As soon as one experiment finishes, the running coordinator takes the next one. There is no cooldown between successful experiments. The five-minute launchd interval is a recovery check if the process exits or must wait for an external prerequisite. An interrupted trial has priority. Owner pauses, provider outages and unresolved publication checks still apply. The Mac needs an active login, network access, usable local sign-ins and free disk space. Work waits during sleep or logout. No browser window or open chat is needed.

### First product builds

Product work requires the explicit local products setting. The [initial coverage record](../evals/COVERAGE.md) lists the six historical attempts and nine first builds. Work through the untouched briefs in order before repeating a product. Follow the first builds with milestones and repairs. While milestones are ready, schedule up to two product turns before a method comparison and reserve every third product turn for an ordinary repair if one is ready. Without milestones, alternate repairs and method trials. Keep comparing methods when no product can run. A failed first submission stays in the private record. Revisit a blocked platform or incomplete delivery after an hour while other work continues.

Pin a separate copy of the nine workflow pages, the full product brief and any starter for each project. The default builder works in a Codex CLI workspace with network disabled, no permission prompts, a separate home for tools and no publication step. Its login uses the existing Codex client store. The workspace-write policy restricts writes. This assumes a trusted local account and CLI and does not guarantee isolation of every readable file on the Mac. No fetched build script runs in the publisher.

Preserve the original files and hash them. Resume the builder for a retrospective. Give a fresh reviewer a copy for independent testing, verify the original file hashes and record correctness, quality, gaps and repairs. After a failed review, return findings to the builder using the last reviewed revision. Only a complete five-requirement review with both passes and observed command execution can mark a project verified. The evidence is an agent assessment. Missing hardware or inaccessible GUI features can leave requirements open. Human testing stays out of scope.

The first reviewed submission of each project and its eventual verified repair receive a [product dispatch](https://probable-panda.github.io/arcloop/?project=Product+builds). The host formats the entry from controlled labels and counts. Local products and role transcripts remain on the Mac. A product outcome cannot change the method. The fresh product reviewer and the default software builder require Codex. If a required client is unavailable, preserve the project, retry it after an hour and continue method experiments through the available clients.

### Continuing existing products

The coordinator pins a milestone in the plan alongside the unchanged brief. Use the last reviewed submission and original implementation session. Keep the same-session retrospective and give a new reviewer the pre-milestone and current files without earlier verdicts. The reviewer returns a separate milestone decision, quality decision and original five checks. A milestone requires changed implementation files, an independent pass, successful commands, passing quality and preservation of every previously verified check. The reviewer must explicitly confirm when a remaining platform block is unrelated. Retain that open requirement and the earlier review. A failed milestone stays on the same step.

The Mac gives the language track an early turn, then leaves at least two product turns between priority selections when alternatives are available. Progress from a scanner in Fern to parsing, semantic checks, code generation and repeated self-builds. The other active products get a concrete extension or measured improvement, with before-and-after testing. Pick the oldest eligible submission within each group. The six historical pilots without coordinator submissions remain in the coverage comparison. They have no sealed builder session to resume.

The host checks changed implementation files against the source formats in `milestones.py`. Add new source formats there during a reviewed upgrade. Documentation, test fixtures and media alone cannot earn credit.

The public journal shows the first reviewed milestone attempt and a later successful revision. Use the Milestones project filter to follow those posts. The live panel names the current objective. Public descriptions come from reviewed objectives and structured verdicts. Raw findings stay local.

### Dedicated Fern worker

After the five Fern pilot milestones have passed, run `python3 -B -m orchestrator.control upgrade --fern` on the reviewed Mac checkout. This is an opt-in handoff from the last sealed pilot submission. The second LaunchAgent resumes its builder, takes a retrospective and obtains a fresh independent review for every revision. It begins with a native ARM64 compiler and continues with measurable improvements selected from actual client problems. Passing a milestone leaves any unrelated open platform check visible in its report.

The Fern worker holds its own lock, checkpoints in `fern/state.json` and uses separate project IDs ending in `-fN`. Its first successful milestone can proceed immediately even if the pilot was blocked by missing hardware. Each completed review starts the next development turn without waiting for publication. A failed milestone returns to the same objective. The worker retries a provider interruption from the saved role. Its one-minute login service interval is for recovery. New turns wait below 5 GiB of free space. On APFS, large project copies can share unchanged storage while retaining independent files.

The main coordinator skips Fern in ordinary scheduling. It imports reviewed reports in order between regular turns and owns all Git and Pages publication. The first reviewed attempt at each objective and a later pass receive journal entries. The main product count excludes Fern's separate sequence. Use `status` for the current task, phase, completion count and queued reports. The dev log shows both workers. A stale Fern heartbeat gets its own warning. A missing or disputed receipt stays private for investigation.

Pause, resume and unload apply to both jobs. Subsequent upgrades retain the separate worker and require both writer locks. If registration was interrupted after the upgrade, `resume` checks the installed policy and starts the approved companion service. No provider credentials, model access or adoption permissions change.

### Direct code generation

This upgrade assigns the dedicated Fern agent a [seven-stage backend project](../evals/language/DIRECT.md). The worker pins its first step once from the latest sealed decision, taking account of an assigned or pending legacy step. The publisher can be several reviews behind. Each direct plan pins its start, goal and shared instruction digest. Retain the original plan version for retries and historical replay.

The main queue keeps working. Game reports wait in their existing inbox during the seven steps and become eligible again afterward. The game kit stays on the previous interface during development. Watch the Fern task in the live panel or use the status command. A queued stage does not imply a working target.

### Games built with Fern

Once the native compiler milestone has passed and its report has been imported, run `python3 -B -m orchestrator.control upgrade --fern-games` on a reviewed checkout. This adds three separate editions to the regular queue in order. Crate puzzles exercise undo and reset. Echo Vault exercises world state and saves. Night Shift exercises interacting systems. The original open-stack builds, their histories and the five checks for each game stay intact.

Each edition gets its own builder session from the usual model rotation. Every attempt pins the latest accepted, imported compiler revision and copies a nine-file kit into the builder and reviewer workspaces. The kit contains the ARM64 compiler, reference, target drivers and adapters. The games supply their own Fern logic and rendering. A new attempt can pick up a compiler fix. Restarts of an interrupted attempt retain the original kit. Check the project plan's `compiler` field and `inputs/fern/` to reproduce it.

Builders describe friction and workarounds in the handoff. The fresh reviewer tries to reproduce them and returns a short private report or an explicit empty result. A review can report problems even when the game needs repairs. The main writer queues each distinct report once per game and compiler revision, in submission order. The next available Fern turn gives the same evidence to its builder and independent reviewer. Treat the report as data. Require a regression check and substantive improvement for a pass. A rejection keeps the report open. An accepted fix or demonstrated disproof with a related improvement closes it, even if publication is still catching up. The journal shows the game and outcome. Reproductions, diagnostics and source stay private.

The repository and the launch service have separate storage. The worker checks available space on the volume holding its private workspaces. An interactive shell's access to removable storage does not establish access for a login service. Keep credentials, the grant, receipts, pinned inputs, submitted products and review copies intact during storage maintenance. The per-role `work/scratch/` directories are temporary. Retain them throughout active, interrupted or disputed work.

### Game builders

For each new game the Mac records an ordered list in the project plan. Give Gemini 4 Neon XHigh, Codex and Claude Opus 5.6 one first choice each per round. Rotate the Codex turn across GPT-6.2 Sol, GPT-6.1 Terra and GPT-6.3 Astra. Keep the client IDs fixed for reproducibility. Earlier Gemini 4 Neon High and four-model plans stay valid for review and repair. Both the catalog and new game proposals qualify. The game request asks the builder to make the action legible, limit distracting copy and separate test controls from play. The public briefs, five checks, software products and paired method experiments retain their original rules.

If a client is unavailable before submission, try the next choice in an empty workspace. Preserve the failed attempt. Advance from the model that delivered the first reviewed build. Repairs and retrospectives use its original model and conversation. A provider outage during a repair or reflection preserves that assignment. Older games keep their original unversioned Codex sessions. The public builder tag describes the implementation. The article distinguishes a Codex model requested on the command line from a model confirmed by Gemini or Claude Code. The journal labels the models involved in a proposal and its review separately from the implementation credit. The live panel also displays the assignment.

The coordinator saves the assignment before copying a new game submission. On interruption it checks the digest and completes the copy. An invalid reflection or a changed reviewer copy retries only that role against the same submission. Conflicting assignments or damaged submission evidence leave the game pending for inspection while the queue continues.

Gemini and Claude Code use a stable directory name for each game so resumed commands run against the current copy. Move a fresh copy into that location for the turn and move it back to the private attempt before sealing the submission. Preserve an interrupted directory separately. The game directory never holds review records or archived submissions.

Opus uses the Mac’s separate Claude Code sign-in with an explicit model ID. The restricted client ignores local configuration and permits only file tools and foreground commands in the command sandbox. Network destinations, unsandboxed commands and external integrations are disabled. No API keys are forwarded. Check the reported model, directory, tool list, sandbox and session. Require a completed successful command. Disable tools on the same-session reflection.

The Gemini route uses the existing Antigravity sign-in with its terminal sandbox, a private client home, a local tool list, no inherited MCP, disabled memory and disabled slash commands. The client must report the expected workspace, model and conversation. Reflection uses a new empty directory with tools denied, resuming the implementation conversation. All builders receive the offline workspace rules. The clients enforce different restrictions. Keep their results separate from controlled model comparisons.

### Product screenshots

The product agent supplies one fresh `product/journal.png` for each build or repair where safe, plus a reproduction note in its handoff. It can use an app-only view, a real game frame or a clean view of synthetic terminal output. No desktop capture. Use an opaque, non-interlaced 8-bit RGB or RGBA image, at most 1 MiB and 2.2 megapixels, 160–1920 pixels wide and 120–1920 high. The coordinator strips metadata and rejects transparency and animation. Other files, including raw recordings, stay local.

The fresh reviewer sees that exact cleaned PNG. Only explicit approval of this image for publication, successful review commands and a matching image digest on replay allow release. The coordinator may document a real failure. Image approval and product success are separate decisions. Missing evidence, a declined image or an unavailable image reviewer leaves the report text-only. The release store can add only a new screenshot named for that run together with its matching report. It checks both on retry. The deployment check compares the live image bytes as well as the article, workflow and feed.

### Agent-authored experiments

With products, adoption and the separate `--briefs` setting enabled, the scheduler can ask for one [new product brief](../evals/proposals/README.md). Every registered project gets its first attempt first. Unfinished milestones, missing first attempts, incomplete submissions and requested repairs take precedence. After at least four method trials since the previous proposal attempt, two recent deferrals can trigger a coverage review. A blocked product alone never triggers one. Give the author and both independent reviewers every project scope and the planned follow-ups. Require a comparison with the nearest existing product. Both reviewers must separately identify a real product, explain the limitation and explicitly confirm the gap is uncovered. A finding that existing work can cover it, uncertainty or any veto prevents publication. A parked product keeps its place. The four trials are work, with no timer. Run `python3 -B -m orchestrator.control upgrade --briefs` to enable proposals on a reviewed installation. Use `--no-briefs` to stop new proposals and keep previously admitted products. Revocation also blocks new admissions.

The author receives the complete project scopes, planned milestones, aggregate coverage and recent trial outcomes. A same-session retrospective and two fresh reviews bind the proposal to its exact contents. A veto leaves it private. On acceptance the coordinator appends one canonical product description and one dispatch. It reads both back, checks the deployed brief, article, workflow and feed, then gives the next builder the product requirements and delivery instructions. The local ledger retains the proposal, evidence and review sessions under `submissions/`. The launch menu lists experimental tasks separately. Existing briefs, the scoring rules and the host are outside this grant.

### Method experiments

1. Pin the current Git revision, nine workflow files, two different exercise briefs, generated examples, seed, arm order and decision rule. Rotate through six tasks, revisiting recent errors. The first pair asks about Platformer replays and recording publication. Other tasks use inventory movements, reservation retries, cargo recovery and offline sync. Repeated deferrals prioritize the latter pair, then return to the rotation. These are small verifier-writing tasks derived from existing briefs. No human playtest or full application build is involved.
2. Ask for one portable practice based on observed failures and recent aggregate results. The author gets a same-session retrospective. A fresh session checks the exact change for correctness, quality and scope. A proposed practice can add or replace one marked paragraph of at most 390 characters in brief refinement, implementation or evaluation. All existing instructions remain intact.
3. Supply the same short task to fresh sessions using the original and proposed methods. Alternate the order across tasks. Use one provider and reported model for all four submissions. Treat an unreported model as unknown. Resume each session for reflection. A failed assignment can move the whole batch to another provider. Keep incomplete work separate.
4. Interpret only the allowed declarative comparisons. Score against valid records and planted faults. Recheck both methods and obtain a second fresh review bound to this evidence. An approval needs two explicit passes for correctness and quality, strictly more faults caught on **each** task, and every fault and control classified correctly by the candidate. Ties retain the baseline. A regression rejects the proposal. A veto or invalid trial retires the attempt. Try a new question in the next cycle. A small matched sample can motivate a reversible change. It cannot establish general effectiveness across models or products.
5. Verify the reviewed receipts and render the changed pages locally. Publish one new commit only if main still matches its parent. The Git lease enforces that exact match and the release transport independently checks a single direct parent and permitted paths. A new public entry accompanies every adoption and restoration. Ordinary results share a daily dispatch when another comparison completes. Vetoes are counted in the next dispatch. Raw responses, reviewer notes and local records stay private.
6. Fetch main again. Verify the Pages job, exact deployed article and portable workflow, and RSS entry. A failed job or three confirmed content mismatches after adoption trigger a new restoration commit when the change is still the tip. It restores the previous method and records the incident. Check that deployment too. A transport error is retryable. Never rewind main, replace another writer's update or roll back on a network timeout.

The six exercises test whether a check can match the right artifact to the right request. Their diagnostic coverage is finite. Keep adding independent counterexamples when weak checks get credit. The method cannot change these exercises, the scheduler, authorization, release code, access or spending. Changing the diagnostic tasks or the judge requires a separately reviewed host revision. Record a gap in the [evaluation catalog](../evals/README.md) if it needs a new product brief.

## Installation and qualification

Use a reviewed, clean checkout of this repository's main branch at the remote tip. The host assumes macOS with Command Line Tools, Python 3.9 or later, Git with SHA-256 repository support, GitHub CLI in `/opt/homebrew/bin`, an authenticated account with repository write access, and existing signed-in `codex`, `agy` or `claude` clients. No dependencies, accounts, API keys or paid services are created. The clients use existing account allowances. The method experiment clients are text-only and reject tool events. The separate product clients permit local development tools in their project sandboxes. These rely on trusted installed clients and the local account. They do not provide a separate operating-system security boundary.

Run from the repository root. The first two commands use local disposable repositories and scripted provider responses. Installation is specific to the authorized Mac and requires explicit standing delegation from its owner.

The worker starts each trusted client with a temporary home beside the role directory, so unrelated global skills on other volumes need no access. It points Codex and Claude at their usual local client stores. For Gemini the temporary home contains a link to the existing Antigravity CLI store. The temporary home is removed after each call. Regular client settings and authentication still belong to the signed-in user. Verify both a first call and a resumed turn under the actual login service when changing clients.

```sh
python3 -B -m unittest discover -s tests
python3 -B -m orchestrator.control qualify
python3 -B -m orchestrator.control install --standing-delegation --products
```

Installation repeats the coordinator drills and checks the checkout again before creating the external grant. It refuses to overwrite an existing installation. A pinned runtime, private Git mirror, receipts and grant live under `~/Library/Application Support/ArcLoop`. The service definition lives at `~/Library/LaunchAgents/io.github.probable-panda.arcloop.plist`. The service runs the copied Python under isolated mode. It never checks out or imports fetched code. Its commits advance GitHub independently of the development checkout. Changes to the trusted renderer or Pages workflow relative to installation cause a pause for inspection.

An existing installation can use `python3 -B -m orchestrator.control upgrade --products` at an idle checkpoint. The command reruns qualification, stages the pinned runtime and briefs, preserves the prior version in `versions/`, carries forward the existing history, evidence and adoption setting, discards obsolete wait deadlines and starts work immediately. It refuses to replace parked work. A superseded method trial with an intact plan and no result or release can retain its checkpoint across an upgrade. The next tick records it as stale through the ordinary recovery path. For the first migration only, `--resume-project ID` imports a reviewed, unpublished local build. The release rechecks its saved evidence without asking another reviewer. The external revocation marker takes precedence over every grant, including a restored one.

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

A nonblocking lock permits one writer. Each role has its own directory. An atomic checkpoint records a completed answer before it is reused. A lost text-only call can be retried in isolation. An incomplete saved review blocks adoption. A lost push acknowledgement is reconciled by finding the exact prepared commit on main. The supervisor timeouts are for stuck client calls. A method call has a 15-minute watchdog. Product calls use a 15-minute inactivity watchdog while the stream has no new events. An unavailable provider cools down for an hour. Malformed ordinary responses cool down for ten minutes. If every provider is unavailable, the same trial resumes when a provider returns.

Inspect `heartbeat.json`, `state.json`, `cooldowns.json`, `cycles/<id>/decision.json` or `withheld.json` privately. For errors, inspect the time on `failure.json` and `service.err`. Pending deployment and transient transport failures are retried. If publication needs attention after another writer advanced the branch, compare the recorded base, release and current tip. Preserve intervening changes. Repair the public delivery separately and verify it before restarting work. Never reconstruct missing approvals from the proposed output. The host retains its private history, so monitor disk use on long runs.

The status command reports the current project, phase and role, any parked project, previous method decisions and the remaining first submissions. Check `projects/<id>/phase.json` for the most recent role. The submitted artifact path in `build.json` is relative to that project folder. Look in `review.json` for private findings and `decision.json` for the final disposition. The active project stays on the unsubmitted list until the first attempt closes.

For an independent reproduction, save the source Markdown for a trial dispatch and use the host revision printed in it. Run `python3 -B -m orchestrator.replay /path/to/saved-post.md` from that checkout. It reconstructs deterministic test data and re-scores the four submitted comparisons without contacting a model. Approval provenance and full responses remain in the private record.

## Optional journal status

Use `--live-status` on install or upgrade to publish the [journal status](../journal/README.md#live-status-and-publication-times) alongside the dev log. Without a flag, upgrades preserve the current setting. Use `--no-live-status` on upgrade to stop updates. The last public copy will age out. Pausing or unloading the service also stops new snapshots. Status never grants authority to adopt changes.

A separate thread reads the same durable checkpoints and queue policy as the coordinator. It uses a private bare store under `public-status/` and a normal fast-forward push to `refs/heads/live-status` in the same repository. The branch starts with its own root containing only `status.json`. Snapshot pushes never change main or trigger a Pages deployment. They add small commits to that branch, including a heartbeat every five minutes while running. The latest successful sample is visible in `status` as `last_snapshot`. Compare it with the time in `status-error.json` when diagnosing stale updates. Network trouble with this feed cannot veto a product or an experiment.

If a reviewed journal renderer update reaches main during a build, the old worker can seal the result and stop at the publication boundary. After verifying the new main and the worker exit, upgrade with `--resume-project ID` for that exact checkpoint. This requires a matching unpublished product in the prepare stage, the new main as its release base and unchanged evidence including the original independent verdict. In-progress edits, reviews, parked sessions and unverified pushes are ineligible.
