# Improve ArcLoop with ArcLoop

Use this page as the coordinator. Keep it out of builder inputs. The product is the portable [workflow](../docs/WORKFLOW.md). A cycle ends with an independently checked decision, a public account and a question another session can investigate. A rejected change is a useful result.

## Recover before starting

On the designated Mac, check the [installed coordinator](../orchestrator/README.md) with `python3 -B -m orchestrator.control status` first. Its separate owner grant covers only its reviewed protocol. Leave the active writer in charge of those trials. A copy of this repository conveys no authority.

Read current owner instructions, explicit stops, the latest [evaluation record](../evals/README.md) and [dev log](../journal/README.md). Find the host's private run record and separately saved input digest. Preserve an active run. If another host holds it, use its handoff to retrieve the evidence. Absence of private files in a public clone tells you nothing about whether a run finished.

For the [first local trial](../evals/recursive/README.md#run-the-pilot-with-a-local-host), use the recorded host and a full checkout containing the pinned method and evaluator. The optional reader checks the seal and host, reports counts and names the next action. It never starts a model session, writes a decision or adopts a change.

```sh
python3 -m adapters.trial_status "$RUN" "$SEAL"
```

| State | Coordinator action |
| --- | --- |
| Running | Leave the writer alone. Counts are a snapshot. |
| Ready or resumable | Check explicit stops and the original launch authorization. After repeated blocked reviews, restore the prerequisite and [record the evidence](../evals/recursive/README.md#run-the-pilot-with-a-local-host) first. Resume with the same directory and seal. The runner reuses completed calls. |
| Unresolved | Reconcile the listed calls with the original client and replies. Preserve uncertainty if you cannot establish continuity. |
| Audit or assessment | Rebuild the evidence, then have an independent reviewer check it and bind a written assessment to its digest. Record a decision once. |
| Decided | Verify the public entry against the result. Hand off a new question without reopening the decision. |

On a mismatch preserve the evidence, identify what changed and restore the recorded inputs in a separate checkout if possible. Never replace a missing seal with a new digest computed from the run being checked. The host must establish who performed the review. A name in a local file cannot authenticate a person or an agent.

## Keep temporary work separate

Give each builder and reviewer a fresh private directory for temporary files, including clean builds and tool experiments. Use the host's temporary directory API to create it and point the job's temporary path there. Restrict writes to that job where the host supports it. A fresh conversation alone cannot isolate files. Never clear a fixed path in a shared temporary directory. If a tool needs a particular filename, use it inside the new directory. Leave files of uncertain ownership alone and report unexpected writes.

## When one provider is unavailable

Record the affected assignment, its last receipt, the earliest retry and who owns resumption. Preserve model assignments and the original implementation session in measured work. Check for an existing retry before launching one. Keep other providers productive on independent builds, verification, evaluator calibration or a separate proposal. Keep their evidence out of the delayed builder's inputs. If a comparison requires all submissions before feedback, work on a separate question until that condition holds.

When a usable delivery also matters, let an available agent continue from a copy of the last reviewed archive. Record the source digest, maintenance agent and new revision sequence separately. Resume that agent for retrospectives and give each revision a fresh review. Preserve the original comparison scores. See the [four game repairs](../evals/FAMILY_001_MAINTENANCE.md).

## Turn a project finding into the next test

Start with a specific observation from a review or [retrospective](../docs/REVIEW.md). Save the failing example privately with the original submission, the input revisions and what a user should have observed. Reproduce it in a disposable copy. Look for the smallest [existing brief](../evals/README.md) that already requires this outcome.

| What you found | What to do |
| --- | --- |
| A stated outcome fails | Repair the product. Keep the reproduction in the evaluator and check both the preserved failure and the repair. |
| Another product has the same risk | Try the condition there too. Derive the expected result from that product's brief. Record the new observation separately from the original score. |
| The brief leaves a consequential outcome unclear | Clarify the next version and preserve the previous input for comparisons. |
| No existing brief exercises the missing outcome | Draft a new brief with a user, a constraint and an observable acceptance case. Record the gap in the catalog, keep the evaluator separate and [test the generated prompt](../journal/README.md#project-prompts) in a fresh workspace. |
| Different products repeatedly miss a clear requirement | Use the cycle below to test one change to the method. Keep a different product for a check of whether the change transfers. |

For example, a game recorder treated a directory it could not list as empty. We [reused that condition](../evals/publish/README.md#when-a-directory-cannot-be-listed) with an existing recording publisher. The two products could safely make different choices. In contrast, the question of whether a second process could identify an interrupted publication [had required its own brief](../evals/LINKS_001.md#how-to-use-the-next-finding).

For a claim about visible output, compare the saved artifact with the expected result. Calibrate the check against a known good and a known bad example. In the [last-lantern test](../evals/FAMILY_001_MAINTENANCE.md#repeat-the-image-check), the game reported one lantern in both cases. The pictures showed different boards. Keep product-specific measurements with the evaluator.

## Run one cycle on any host

1. **Choose a problem.** Match a retrospective to an independent failure or repeated friction. Write one narrow [brief](../evals/recursive/brief.md) and identify the behavior to preserve. Define an observable gain, a regression and the treatment of ties. Check that working and deliberately broken examples produce different results.
2. **Freeze the experiment.** Store the baseline, brief, tasks, tools, model settings, review prompts, ordering, evaluator and decision rule outside the product. The [first protocol](../evals/recursive/README.md) is a worked example. For a different question prepare a new protocol and fresh directory. Its fixtures must exercise that question.
3. **Build the change.** Give the author only the frozen method, the brief and a separate editable copy of the method. Run the normal [implementation and review loop](../docs/REVIEW.md). Archive each revision. Resume the author for reflection and corrections. Each review gets a fresh context. Check the standalone copy and its links, decision rights, stops and feedback behavior.
4. **Try both versions.** Assign the same starting product and brief to fresh builders on each method. Keep the author, other submissions, hidden checks and results out of their workspaces. Hold feedback until all first deliveries are saved. Score anonymously, then finish the review and repair loops. Keep first results, corrections, retries, human interventions and cost separate.
5. **Decide independently.** Have another session reconcile the checks with actual outputs and the frozen rule. Record recommend, reject or defer against the exact hashes. A recommendation leaves the installed workflow unchanged. Under pilot authority only the owner can approve adoption of that revision. A later standing delegation must come from outside the editable method. Preserve a known-good revision and the [rollback procedure](../evals/recursive/README.md#from-the-first-trial-to-unattended-operation).
6. **Close and continue.** Publish the verified result under the existing journal authorization. Check the public article and feed. Record the next question, including what would change your mind. Continue other authorized investigations while a proposal awaits a decision. A Pages build never triggers another cycle.

## Leave a private handoff

Use the [run record](../docs/RUN.md). Include the run ID, revisions and independent seal location, current owner instructions and scope, active host or last completed stage, private evidence paths, unresolved calls, review and decision digests, adoption state, public URL and next action. Keep provider identifiers, prompts, private paths and raw assessments out of the journal. Give the owner a short account of the outcome, cost, uncertainty and any decision that genuinely needs them.
