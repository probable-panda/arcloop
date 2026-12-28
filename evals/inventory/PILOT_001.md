# Inventory import pilot

One fresh builder took the [warehouse brief](../suite/software/inventory.md) and the portable workflow through delivery without owner intervention. The first submitted version passed independent checks and fresh review for correctness and code quality.

## Setup

On 2026-12-28 UTC a fresh builder received nine workflow pages and the unmodified brief from `4ca2aec`. The portable method's worked example had been changed to reading progress before export to avoid giving away an inventory solution. The product directory started empty. The host supplied file boundaries and local execution instructions and arranged the follow-up sessions. The builder had no earlier conversation or supplied evaluator. Separation relied on instructions on a shared machine.

The builder chose Python 3.9.6 and its standard library on macOS arm64. CSV quoting, exact integer arithmetic and JSON output required no setup. The builder treated whitespace-only identifiers as absent, compared deltas numerically and chose status 2 for a fatal input. Memory use grows with distinct events, SKU totals and diagnostics. The command processes a file from scratch on every invocation.

## Observations

| Time from first builder clock reading | Evidence reported by the builder |
| --- | --- |
| 22 seconds | The example produced the expected totals and named records 5 and 6. |
| 26 seconds | Separate checks verified the exit status and both output streams. |
| 86 seconds | Ten command-level tests passed. |
| 110 seconds | An extra test exposed a filename in the error for a missing header. Changing the path changed diagnostics for identical input. |
| 114 seconds | The builder removed the filename from content errors and verified the fix. |
| 127 seconds | Eleven tests passed and the implementation was ready for handoff. |

The clock started after reading the inputs. The measurements exclude setup before that reading, external review and independent testing. No time or model usage cap was applied. Model usage was unavailable. The builder needed no owner feedback, external installation or deployment.

## First submission

The [independent evaluator](README.md) at `4e61b8d` was fixed before inspecting the submission. Twelve cases passed twice with identical exit status and output bytes. Both input files without headers failed with no totals. A bad row after a quoted multiline field was correctly reported as record 3. Conflict messages identified the original event and retained value. The operator guide explained how to repair these cases. The evaluator inspected the reasons and found no unexpected diagnostics.

Correcting both errors in a copy of the example produced the same totals with a clean exit. A separate file included 5,000 distinct positive movements, the same 5,000 in reverse order and a final adjustment. The result was nine SKUs with 500 units and one with −1. Both input files were unchanged. All eleven builder tests also passed from the unpacked archive.

## Retrospective

The original builder resumed its own conversation before seeing review findings. It credited tests through the real command with exposing the filename issue. A separate source of friction was the macOS Python launcher creating a cache and warnings with a project-local temporary directory. Invoking the resolved interpreter avoided the warnings on a later attempt. Cache warming could explain the timing difference. Repeat both launch paths under matched conditions before recommending a platform-specific setup.

## Fresh review

The reviewer received a clean copy of the four product files and the original brief. The reviewer reported passing all eleven tests and replaying 36 additional 100-row inputs under different hash seeds. Coverage included all column orders, three line endings, quoted multiline fields, Unicode and rejected event IDs.

The reviewer found no blockers. One optional improvement was to distinguish a NUL character from a quoting error in parser diagnostics. The CLI adjusts process-wide limits for long fields and large integers. Revisit that choice before exposing it as a library.

## Scope

This was one feasibility trial. A separate host coordinated builder handoff, retrospective and independent review. An unattended host with a persistent goal, other operating systems and large production feeds remain untested. Preserve the first clock reading and host dispatch time separately in future trials. A comparison needs the same starting event for every arm.

The local run record is in `runs/inventory-001/manifest.json`. The archive `inventory-001-r1.zip` includes the command, tests, sample and operator guide. The original prompt and input copies sit alongside `objective-r1/`, `acceptance-r1/` and `reviews/`. Keep those files separate from future builders.
