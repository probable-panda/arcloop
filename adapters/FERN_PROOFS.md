# Dedicated Fern contracts worker

The first four stages of the [original assignment](../evals/language/CONTRACTS.md) lead into the [self-hosting continuation](../evals/language/SELF_HOSTING.md) for ten stages in all. The [companion](fern_proofs.py) runs on the owner Mac in parallel with the [direct backend](../evals/language/DIRECT.md) and the main ArcLoop queue. It receives a private snapshot of an accepted compiler, the brief and nine workflow files. It has no Git, Pages or compiler promotion step. Leave the existing queues, saved builds and game kit intact.

## Follow the work

The initial Mac service uses the private directory below. Check the current title, phase and last heartbeat together. The public journal's Fern status belongs to the backend. The contracts worker has its own local status.

```sh
root="$HOME/Library/Application Support/ArcLoop/fern-proofs/lane"
cat "$root/current.json" "$root/heartbeat.json"
python3 -B - "$root" <<'PY'
from pathlib import Path
import json, sys
root = Path(sys.argv[1])
i = json.loads((root / 'current.json').read_text())['attempt']
phase = root / f'{i:04d}/phase.json'
print(phase.read_text() if phase.exists() else "Waiting for the next assignment")
PY
```

The first workspace ran on the project volume. The login service could not open its lock on that volume. It resumed a checked copy on the Mac's internal drive from the first builder's retrospective. The separate archive on the project volume is historical. This worker waits before a new attempt when the workspace drive has less than 5 GiB free.

A passing stage needs changed implementation files, a worked example, the builder's same-session retrospective, a fresh reviewer who ran commands, passing quality and correctness, and all five review checks. Failed revisions go back to the same builder. Reviewers compare repairs to the last accepted version. Provider interruptions retry the unfinished role. An incomplete or changed sealed record fails closed. A final handoff records the reviewed compiler path, digest, direct reference and decision chain. Validate the combined toolchain separately before promoting a game kit.

## Continuing the five-stage pilot

The migration keeps the issued assignments, private snapshots, session and original inputs intact. At an idle role boundary with the worker locked, `extend_plan` archives the original plan in `plan.v1.json` and pins the new directions for the builder and reviewer. It refuses to replace an already issued handoff. Fresh seeds use the new plan directly. Jobs from step five onward require a changed Fern implementation under `contracts/`. A Python helper, a test fixture or a demonstration by itself cannot advance them.

Steps five through eight can use the seed without waiting for native backend work. The final two steps require accepted direct milestones five and six respectively. `awaiting-direct` records that dependency in `current.json` and retries without rerunning completed work. Keep the original compiler kit in service until combined integration is reviewed.

## Operations

The registered job is `io.github.probable-panda.arcloop.fern-proofs`. Successful reviews continue immediately. The one-minute interval is for resuming interrupted work. The worker respects the main pause and also stops on revocation. Touch `PAUSE` inside the proof worker root to pause this worker alone. Remove only that marker to resume it. The main unload command leaves this companion registered and paused. To retire the companion separately, pause it, unload its own job and archive its own plist. Keep the private evidence.

From the repository root, exercise recovery with `python3 -B -m unittest discover -s tests -p test_fern_proofs.py`. These synthetic tests use no live service. A checkout on a new machine does not contain the compiler or the sessions. Only a Mac with the approved ArcLoop runtime and a reviewed private compiler can seed a new worker. Do not run a second copy against the same assignment.

For a fresh installation after review, use the checkout's Python environment. The installer copies the worker to the private service directory and refuses to overwrite an unrelated job. The following is a one-time operation.

```python
from pathlib import Path
from adapters import fern_proofs

root = fern_proofs.host.HOME / "fern-proofs" / "lane"
fern_proofs.seed(root, Path.cwd())
fern_proofs.register(root)
```
