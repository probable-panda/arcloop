# Minimal Experiment 001 harness

Read [the execution contract](CONTRACT.md) first. Run the simulation checks from the repository root on macOS with Python 3.9+. The harness uses POSIX pipe polling. Early play checks cover the standalone macOS app and Chromium. Windows and Linux stay deferred until their fleet hosts are available.

```sh
python3 -m unittest discover -s tests -v
python3 evals/pong/check.py --output runs/example/objective -- path/to/adapter
```

Each invocation requires a new output directory; existing evidence is never overwritten. Exit 0 means the automated subset passed, 1 means failures. Five fixtures map to numbered core behaviors: controls, collisions, points, victory, restart. JSONL traces preserve requests and raw responses; stderr and results are separate. A response has a five-second limit and 100 KB cap. Adapter processes are trusted local code, not sandboxed by this harness.

The evaluator checks adapter responses and saves evidence. Verify the adapter wiring and play each artifact separately. Export usage, builder traces and recordings outside the harness. Run Python with assertions enabled. The adapter must exit cleanly when standard input closes.

## Single pilot

Follow the [workspace recipe](WORKSPACE.md) to give a fresh builder only `01-pong.md`, `CONTRACT.md`, `PILOT.md` and `STACK_DECISION.md` in an otherwise empty workspace. Preserve copies and hashes. Keep evaluator code, scores and older builds out of that workspace. Save the results under a unique run directory.

Set `run_type` to `pilot`, `stack.policy` to `open` and `stack.owner_preferences` to `[]`. Capture a stack constraint if the owner gives one. Record first playable as elapsed seconds to the first point scored with real controls, including setup. Record each verified change with its description, elapsed seconds and evidence. Preserve tool creation, testing and switch costs, including failed attempts. Unknown values stay null with reasons. The evaluator checks these observations against the trace. Give blind reviewers only anonymous playable artifacts.

Use [the comparison questions](../EXPERIMENT_001.md) in the retrospective. Keep this run outside the A/B/C dataset.

## Comparative run procedure

1. Copy `manifest.example.json` and freeze the settings in CONTRACT.md, including methodology and fixture revisions, evaluator host, active targets and one common playtest target. When a host joins the fleet, add its target to `active_targets` for the next comparison and change its status from `deferred` to `pending`. Keep paid execution blocked until approved.
2. Create a fresh workspace and fresh agent session per arm; copy only allowed inputs. Keep evaluator and previous artifacts inaccessible. Record randomized A/B order. Never use the current implementation conversation as a builder trial.
3. Preserve the first submission. Export the available builder trace, tool transcript, exact prompt, source, build and launch instructions. Record usage from provider reports. Leave unavailable metrics null with a reason. Resume the same session for the [retrospective](../../docs/REVIEW.md). Record a fresh code review per pass, preserve failed revisions and keep separate results for fixes until both code quality and correctness pass.
4. The independent evaluator runs this harness once, checks that all active builds share the simulation and records the console port considerations. For each active target, record the artifact, checklist, video, runtime logs and result (`pass`, `fail` or `pending`). Record the reason for any missing check. A browser run on a desktop OS covers only the web target.
5. Give blind reviewers anonymous artifacts on the common playtest target. Retain the restricted condition mapping separately.
6. Record per-dimension craft and creativity, blockers and agent playtest findings. Keep any human findings distinct. The independent retrospective of B produces a versioned candidate methodology for C without giving prior builds to C. Preserve failures. Do not promote methodology based on one trial.

Each run folder should contain manifest.json, prompt.txt, source or immutable source reference, build and launch instructions, builder trace, objective/, evidence for each target, independent reviews, usage report and friction log. Human acceptance and release status must remain explicit pending fields until recorded.

Keep the original revision in `initial_submission`. Append a session ID, revision and retrospective path to `implementation_sessions` for each implementation turn. Append a fresh session ID, revision, both verdicts and evidence path to `review_passes` for each review. Clear the current verdicts when code changes. Set `reviewed_revision` only after a clean pass.
