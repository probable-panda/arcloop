# Proposed software evaluations

These are draft tasks. Their identifiers and acceptance checks are open to revision. The eight v1 game contracts remain separate.

| Task | Product | First observable outcome | Risk exposed |
| --- | --- | --- | --- |
| [Inventory import](inventory.md) | Command-line tool | One valid file reconciled into exact counts | Silent data loss and misleading diagnostics |
| [Room reservations](reservations.md) | HTTP service | A reservation survives a restart | Double bookings, retries and stale state |
| [Issue triage](triage.md) | Existing web app with saved data | A keyboard user can reopen a saved view | Regressions, accessibility and data compatibility |
| [Compare drafts](drafts.md) | Native desktop app | A selected change appears in a new document | File handling, undo and external edits |
| [Field inspection](inspection.md) | Mobile app | An offline observation survives a relaunch | Camera permissions, interruption and unreliable connectivity |
| [Frame-by-frame animation](animation.md) | iPad drawing app | An artist draws two poses and plays them in order | Pencil responsiveness, timing and preserving artwork |
| [Publish a recording](publish.md) | Local publishing tool | A second process verifies one complete recording | Interrupted writes, stale claims and shared files |

The publishing brief comes from [Trial 001](../../SELF_001.md) and recording failures in game projects. A command can exit correctly while its previous report misleads a reader. This task gives the reader a way to ask about one specific attempt.

Start with the importer. Its expected totals are easy to check independently, so a discrepancy is easy to explain in a spoken report. For each subsequent task, exercise the product through its intended interface. Record the actual operating system, device or simulator and any substitutions. The base briefs leave stack selection open within the product constraints. Use the [stack variants](../../stack/README.md) to test an owner preference or a binding requirement.

Before comparative runs, pin the input fixtures, host, public interface, failure semantics, evaluator version and quality thresholds. Use the [Fieldwork starter](../../triage/starter/) for issue triage. Keep at least one input variation outside the builder packet. Report correctness, usability, implementation effort and review findings separately. Preserve the first attempt and the revision that passed review.
