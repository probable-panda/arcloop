# Minimal Experiment 001 harness

Read [the execution contract](CONTRACT.md) first. Run the simulation checks on a macOS or Linux evaluator host with Python 3.9+ from the repository root. The harness uses POSIX pipe polling. The game itself targets macOS, Windows, Linux and the web.

```sh
python3 -m unittest discover -s tests -v
python3 evals/pong/check.py --output runs/example/objective -- path/to/adapter
```

Each invocation requires a new output directory; existing evidence is never overwritten. Exit 0 means the automated subset passed, 1 means failures. Five fixtures map to numbered core behaviors: controls, collisions, points, victory, restart. JSONL traces preserve requests and raw responses; stderr and results are separate. A response has a five-second limit and 100 KB cap. Adapter processes are trusted local code, not sandboxed by this harness.

This is a small evaluator, not an orchestrator, game engine or complete correctness proof. It does not launch builders, collect vendor usage or record a browser. Verify real artifact behavior and adapter wiring independently. Tests check error capture, timeout/EOF handling and the initial-state oracle; no actual game has passed yet. Expand collision edge cases and validate with deliberate faulty adapters before freezing fixtures for comparison.

## Manual run procedure

1. Copy `manifest.example.json` and freeze the settings in CONTRACT.md, including methodology and fixture revisions, evaluator host, all four target environments and one common playtest target. Leave evidence and results pending until collected. Keep paid execution blocked until approved.
2. Create a fresh workspace and fresh agent session per arm; copy only allowed inputs. Keep evaluator and previous artifacts inaccessible. Record randomized A/B order. Never use the current implementation conversation as a builder trial.
3. Export complete builder trace and tool transcript, exact prompt, source/build and launch instructions. Record usage from provider reports; unavailable metrics stay null with a reason. Do not estimate them as zero.
4. The independent evaluator runs this harness once, checks that all builds share the simulation and records the console port considerations. For each target, record the artifact, checklist, video, runtime logs and result (`pass`, `fail` or `pending`). Record the reason for any missing check. A browser run on a desktop OS covers only the web target.
5. Give blind reviewers anonymous artifacts on the common playtest target. Retain the restricted condition mapping separately.
6. Record per-dimension craft and creativity, blockers and human playtest findings. Retrospective of B produces a versioned candidate methodology for C, without giving prior builds to C. Preserve failures. Do not promote methodology based on one trial.

Each run folder should contain manifest.json, prompt.txt, source or immutable source reference, build and launch instructions, builder trace, objective/, evidence for each target, independent reviews, usage report and friction log. Human acceptance and release status must remain explicit pending fields until recorded.
