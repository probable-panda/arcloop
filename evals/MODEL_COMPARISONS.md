# Replaying a brief across model releases

The question is what different models make of the same creative opportunity. The [first comparison](breakout/PAIR_001.md) used the [brick-clearing evaluation](breakout/README.md) to build and review two original games.

## Fix the inputs

Export the brief and assigned workflow at a specific revision. Save their actual bytes, checksums, initial instruction, clarifications, allowed resources and evaluator version. Keep the stack policy, environment, tools, review procedure and completion criteria the same. Freeze the room for creative choices as carefully as the required outcomes. Any new choice made inside that freedom belongs to the result.

Keep a separate record for each build. Assign an opaque artifact ID before testing. Keep the mapping to model and date away from reviewers. Record the requested model name and the exact version reported by the provider, plus settings and host version. If only a moving alias was reported, mark the exact version unknown. A date or alias alone cannot establish model identity.

## Preserve what shipped

Retain both the first playable submission and the reviewed revision. Keep source, dependencies or lockfiles, launch instructions, runnable builds, controls, recordings, test evidence, usage, interventions, retrospective and review history. Verify the archived build in a clean workspace and record the check. Keep the bundle outside future builder inputs. Preserve failures alongside successful games.

| Per-run record | Value to save |
| --- | --- |
| Identity | Anonymous build ID, run date, requested model, resolved version or unknown, settings |
| Starting point | Brief and workflow hashes, prompt, input revisions, source of any owner preference |
| Environment | Host, runtime, available tools, permissions and reviewer setup |
| Result | Original and reviewed hashes, playable locations, clips, control notes and verification status |
| Evidence | Functional checks, anonymous observations, owner feedback if available, fixes and costs |
| Comparison limits | Changed inputs, unavailable versions, missing evidence and possible sources of bias |

## When a new version arrives

1. Recover the original inputs and verify their hashes. Launch the archived game before building its counterpart. Keep rebuilds distinct from original binaries.
2. Give the new model a fresh context with only the pinned inputs. If the older model is still available, run fresh repetitions of both under the same conditions. Randomize order where possible and preserve the seed.
3. If the old model is unavailable, compare the new artifact with the preserved game. Record any differences in tools, environment or evidence. A recording can show presentation but cannot verify responsiveness. Label comparisons limited to recordings.
4. Have fresh reviewers try anonymous builds in varied order. Save observations before revealing model identities. Keep first submissions comparable with first submissions and reviewed builds with reviewed builds.
5. Report what changed in the product, who preferred which experience and why, and how much work it took. Keep a single pair descriptive. Repeat trials before attributing a difference to the model. Test improvements to ArcLoop in a separate comparison.
