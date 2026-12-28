# Minimal Experiment 001 harness

Read [the execution contract](CONTRACT.md) first. Run the simulation checks on a macOS or Linux evaluator host with Python 3.9+ from the repository root. The harness uses POSIX pipe polling. The game itself targets macOS, Windows, Linux and the web.

```sh
python3 -m unittest discover -s tests -v
python3 evals/pong/check.py --output runs/example/objective -- path/to/adapter
```

Each invocation requires a new output directory; existing evidence is never overwritten. Exit 0 means the automated subset passed, 1 means failures. Five fixtures map to numbered core behaviors: controls, collisions, points, victory, restart. JSONL traces preserve requests and raw responses; stderr and results are separate. A response has a five-second limit and 100 KB cap. Adapter processes are trusted local code, not sandboxed by this harness.

The evaluator checks adapter responses and saves evidence. Verify the adapter wiring and play each artifact separately. Export usage, builder traces and recordings outside the harness. Run Python with assertions enabled. The adapter must exit cleanly when standard input closes.

## Single pilot

Give a fresh builder only `01-pong.md`, `CONTRACT.md`, `PILOT.md` and `STACK_DECISION.md` in an otherwise empty workspace. Preserve copies and hashes. Keep evaluator code, scores and older builds out of that workspace. Save the results under a unique run directory.

Set `run_type` to `pilot`, `stack.policy` to `open` and `stack.owner_preferences` to `[]`. Capture a stack constraint if the owner gives one. Record first playable as elapsed seconds to the first point scored with real controls, including setup. Record each verified change with its description, elapsed seconds and evidence. Preserve tool creation, testing and switch costs, including failed attempts. Unknown values stay null with reasons. The evaluator checks these observations against the trace. Give blind reviewers only anonymous playable artifacts.

Use [the comparison questions](../EXPERIMENT_001.md) in the retrospective. Keep this run outside the A/B/C dataset.

## Comparative run procedure

1. Copy `manifest.example.json` and freeze the settings in CONTRACT.md, including methodology and fixture revisions, evaluator host, all four target environments and one common playtest target. Leave evidence and results pending until collected. Keep paid execution blocked until approved.
2. Create a fresh workspace and fresh agent session per arm; copy only allowed inputs. Keep evaluator and previous artifacts inaccessible. Record randomized A/B order. Never use the current implementation conversation as a builder trial.
3. Export complete builder trace and tool transcript, exact prompt, source/build and launch instructions. Record usage from provider reports; unavailable metrics stay null with a reason. Do not estimate them as zero.
4. The independent evaluator runs this harness once, checks that all builds share the simulation and records the console port considerations. For each target, record the artifact, checklist, video, runtime logs and result (`pass`, `fail` or `pending`). Record the reason for any missing check. A browser run on a desktop OS covers only the web target.
5. Give blind reviewers anonymous artifacts on the common playtest target. Retain the restricted condition mapping separately.
6. Record per-dimension craft and creativity, blockers and human playtest findings. Retrospective of B produces a versioned candidate methodology for C, without giving prior builds to C. Preserve failures. Do not promote methodology based on one trial.

Each run folder should contain manifest.json, prompt.txt, source or immutable source reference, build and launch instructions, builder trace, objective/, evidence for each target, independent reviews, usage report and friction log. Human acceptance and release status must remain explicit pending fields until recorded.
