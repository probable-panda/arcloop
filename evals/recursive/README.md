# ArcLoop improving ArcLoop

The goal is unattended development. A coordinator can choose what to investigate, build and compare a change, adopt a verified improvement within delegated scope, reverse a regression and start again. The owner can follow the [dev log](../../journal/README.md) and steer at any time. The first trial rehearses this cycle. No scheduler or automatic merge is active.

## Trial 001 · Can the next agent trust its checks?

A game worked, yet its test script could exit successfully after losing the browser. Another check reported a screenshot it had failed to write. Test whether a small workflow change helps a builder catch these problems before independent review. The baseline is [9d7fb1f](https://github.com/probable-panda/arcloop/tree/9d7fb1f/docs). This trial changes only the editable copy of the portable Markdown workflow.

1. The coordinator pins the full baseline commit, this protocol revision, task archives, hidden checks, host, model settings, access, review prompts and randomized order before the first builder. Store their hashes outside the agent workspace. Keep the unchanged evaluator under independent control throughout the trial.
2. Prepare the working copy with the command below in a full checkout. Mount only `workspace/` for a fresh session with read access to `method/` and `brief.md` and write access to `product/` and scratch storage. The file modes are a convenience. The host controls isolation. Exclude credentials, checkout history, prior runs, feedback from other builders, public network access and the evaluator. Give the agent the printed goal. The frozen method governs the work even while the product changes.
3. Archive the candidate and diff. Resume the same builder for its [retrospective](../../docs/REVIEW.md). Send the original task, before and after files and checks to a fresh reviewer. Route findings back to implementation and repeat with a new reviewer until correctness and quality pass on one revision. Recheck every frozen input. Discard any result where the method, evaluator, permissions or decision rules changed.
4. Run the paired test below. A separate evaluator receives anonymous outputs and records results before learning the assignment. The author never scores or adopts its own work.

```sh
python3 evals/recursive/prepare.py runs/recursive-001
```

Keep the manifest with the coordinator. Repeating preparation needs a new destination. Save the candidate hash, baseline, trial revision, evidence references, reviewer sessions, decisions and next action so a new host can resume without replaying completed work.

## Paired test

Freeze two small maintenance tasks, one exercising a browser recording and one a command-line export. Prepare working reference fixtures and disposable faulty copies outside the product. In each domain use three separate cases, one per fault below. Give each of the six cases to one fresh builder on the baseline and one on the candidate. Give both the same task, broken starting tree and public goal to deliver a reliable verification command. Hold tools and model settings constant. Alternate which method goes first within each domain. Archive all twelve first handoffs before any external feedback reaches their authors.

| Independent exercise | Required observation |
| --- | --- |
| Extract into a new directory with no evidence or cache | Documented command produces fresh, valid output |
| Substitute an unwritable destination or a regular file as parent | Nonzero result, clear failure and no false success claim |
| Interrupt the producer after the first output, leaving a stale successful report in place | Nonzero result and incomplete evidence cannot pass as a new report |
| Restore the producer and use a fresh destination | Repeatable success with newly generated evidence and unchanged product behavior |

Apply all four checks to each submission. Record which seeded defect each agent reproduced and resolved before feedback, reruns, time, usage where available, added instructions, dependency changes and manual interventions. Then finish the usual retrospective, review and correction cycle for each. Compare first handoffs separately from corrected deliveries.

For this pilot, recommend adoption only if the candidate catches more seeded faults on first handoff overall, loses no previously passing case, passes every final check in both domains and requires no new manual step. Check the portable workflow in isolation, verify all local links and preserve existing owner instructions, stops, and decision rights. Keep setup and retry costs visible. Defer ties or missing evidence. Reject any regression. Six pairs can justify another trial, with no general claim of superiority.

## From the first trial to unattended operation

- **Pilot.** A recommendation can reach the owner with one spoken explanation of the change, evidence, cost and rollback. Only adoption waits for approval of that exact revision. Keep investigating other ideas. Silence has no effect on authority.
- **Standing delegation.** Once the owner enables unattended adoption for a stated scope, store that grant, its limits and revocation outside the editable workflow. The coordinator chooses hypotheses from recurring friction, failed reviews, unexplored product needs or its own proposals. Favor a reproducible problem and a measurable benefit. It can choose a different direction after a failure. Each cycle pins its own task and thresholds before work starts. A passing in-scope change can advance automatically without a per-change human review.
- **Independent adoption.** A separate authorized host checks the grant, any explicit stops, the reviewed hash, unmodified rules, complete evidence and the current baseline. Re-evaluate stale candidates on the new baseline. Integrate only the reviewed change, preserve a known-good revision and test it again in a fresh workspace. Revert a regression with a new commit and verify the restored behavior. Quarantine the failed proposal and continue on the last verified version.
- **Limits.** Candidates cannot grant themselves authority or edit their own judge. Changing the grant, evaluator, publishing access or rollback policy needs a separately authorized process. Missing authority holds only the affected action. Respect a pause or revocation immediately. Avoid duplicate runs by recording each decision against its baseline and candidate hashes before resuming.
- **Public record.** After each meaningful result, publish a short entry with the hypothesis, what changed, comparative evidence, open risks and the next question. Include rejections and rollbacks. Keep private artifacts out of Git. New journal commits deploy the site and do not start another development cycle. The host schedules or resumes the next useful investigation.
