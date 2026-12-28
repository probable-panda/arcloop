# Starting with two links · pilot 001

28 December 2026 · [Start a project](https://probable-panda.github.io/arcloop/start/)

Can an agent take a design brief and ArcLoop from links alone, then produce a usable local delivery in a fresh directory? We exercised two different paths on one Apple Silicon Mac. Both used Python 3.9.6 with the standard library. Product, host, prompt wording and agent all varied. These are feasibility checks. They cannot establish a speed advantage or a model ranking.

## What the host supplied

- **Inventory import.** Gemini Neon high through Antigravity received links to [WORKFLOW.md](https://github.com/probable-panda/arcloop/blob/4b39120/docs/WORKFLOW.md) and the [inventory brief](https://github.com/probable-panda/arcloop/blob/4b39120/evals/suite/software/inventory.md) pinned to `4b39120`. It traversed the other eight workflow files. Initial access failed in the sandbox. The same session recovered. We checked all ten public inputs against the pinned files.
- **Recording publisher.** A fresh Codex agent, version unrecorded, received the generated prompt for [Publish a recording](https://probable-panda.github.io/arcloop/start/?brief=publish). Its two downloaded files matched the deployment from `f53c7ae`. The [generator](../journal/start.py) concatenates the same nine unmodified pages with an index of headings. The workflow SHA-256 was `14b764ed10d8c013a8b6a547671cc7d044f2c3e6df43df8a4d8dd6430ed5fb10`, the brief SHA-256 was `dd858a9de40113310c1c13cf5010fb24dc507915a6a636f884d829078ab0c56e`. The live links follow the latest push.

The host supplied an empty working directory, installed tools, access to those public inputs and separate rules for local work. It preserved the first handoff, resumed each implementation session for reflection and assigned independent fresh reviews without the previous session history. No product advice before the first handoff, outside services for the product, human testing or public product deployment. The two links supply the method and requirements. The host still has to provide execution, persistence and an independent reviewer.

## First handoffs

Both passed their own tests and independent routine checks. Both first reviews passed code quality and required changes for correctness.

- **Inventory.** All 34 supplied tests and all 12 [original checks](inventory/README.md) passed. Replays, file and pipe agreed. A seeded duplicate-heavy file with 60,000 rows produced the independently computed totals. A reviewer found that a quoted field longer than the parser limit could expose an embedded line as a new movement. We reproduced 15 units of A in place of four A and one B. The follow-up boundary checks passed 1/4 in each input mode. These are post-review regressions, outside the original score.
- **Publisher.** All nine supplied tests passed. Chromium decoded both original three-second recordings. We verified file bytes, digests, IDs, attempts and the operator note. We killed B after its recording reached staging. B was unpublished and A was intact. On retry, seven readers verified A and five verified B. We also paused a reader in memory between selecting and verifying A. While paused, a separate writer committed B and a fresh reader verified B. The paused reader then verified A. An independent [permission check](publish/README.md) revealed an unreadable commit. We reproduced a zero exit on B followed by failures for both IDs under an owner-read restriction.

## Corrections and follow-up checks

- **Inventory.** The builder replaced parser recovery with a streaming parser. Our independent run repeated all twelve original cases and the four additional regressions twice by file and twice by pipe. All passed on the revised delivery, along with its 41 supplied tests. We varied line endings, final newline and read size across 30 combinations on 503 records. Every field matched the generated source records. A custom parser creates maintenance work. This sample does not establish compatibility with every CSV dialect.
- **Publisher.** The second revision refused an unsafe creation mask and re-read staged files before committing. That adds one full media read. The second review caught a different problem. Requesting a literal `--` could return success for an unrelated ID. The third revision preserved the exact requested ID before publication, while current and as history. All 13 supplied tests passed. The coordinator replayed interruption, reader overlap, restricted permissions and recovery. All 12 sampled readers returned a complete pair, five A and seven B. A forced overlap still returned the selected pair.

## What reviewers checked that we missed

The second inventory review passed both correctness and quality. In addition to the submitted tests, 48 command invocations and 3,000 parser comparisons passed. Only the installed Python version was exercised. The publisher's third review reproduced an independent failure with an unset shell variable. An empty path became the current working directory. The command could announce a successful export using entirely different files.

The fourth publisher revision rejected empty paths before writing. A literal `--` worked as the source and destination as well as the ID. All 16 supplied tests passed from a separate copy. In that revision’s reader sample two saw A and ten saw B. We also repeated the forced overlap. Checks covered a single writer on local storage. We did not test multiple simultaneous writers, network filesystems or power-loss durability.

A separate permissions drill found a new failure on that fourth revision. A destination combined a directory link and parent components. After losing access to an intermediate directory, both commands silently selected a different archive. We reproduced an incorrect success in the new location and retained the first failing copy.

In the fifth delivery, both commands checked the existing path before creating any directories. Repeating the same drill produced a permission error and left the unintended location untouched. All 18 supplied tests passed. The independent interruption and retry drill observed four complete A results and eight complete B results. Repeating the delayed read still verified the originally selected pair.

**Final decision.** Both products passed fresh independent correctness and code quality review, on inventory submission two and publisher submission five. Every handoff had a separate retrospective in its implementation session. The last publisher review included 30 concurrent reads, a failed second write, retries and inaccessible destination components. It observed no selection of an unintended archive. The public workflow itself remains unchanged.

## How to use the next finding

Start with the smallest existing brief that can reproduce the problem. Keep a private example and check that it fails on the preserved submission and passes on a repair. Then decide what to change.

| Observation | Next experiment |
| --- | --- |
| Text inside a quoted field changes inventory totals | Reuse inventory. The outcome was already specified. Add a regression to the evaluator, leaving the original twelve intact. |
| A recording appears to succeed but a different process cannot verify the attempt | Add a product brief. Our other briefs had no operator explicitly asking about a particular publication after interruption. Test the reader and writer together. |
| A host must traverse relative links to read one workflow | Test a delivery change. Serve all nine pages in a single file and check the rendered prompt. Evaluate the benefit with matched tasks before claiming faster launches. |
| A problem recurs across different products despite clear requirements | Use the [self-improvement handoff](../handoffs/SELF_IMPROVEMENT.md) to test a narrow process change against the existing method. |

When adding a brief, record the motivating observation, the coverage gap and one observable acceptance example in the [catalog](suite/software/README.md). Keep solutions and reviewer material separate. Register only the product description in the [prompt generator](../journal/README.md#project-prompts). Preserve previously measured copies.
