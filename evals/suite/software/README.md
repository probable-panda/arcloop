# Proposed software evaluations

These are draft tasks. Their identifiers and acceptance checks are open to revision. The eight v1 game contracts remain separate.

| Task | Starting point | First observable outcome | Risk exposed |
| --- | --- | --- | --- |
| [Inventory import](inventory.md) | Empty directory | One valid file reconciled into exact counts | Silent data loss and misleading diagnostics |
| [Room reservations](reservations.md) | Empty service project | A reservation survives a restart | Double bookings, retries and stale state |
| [Issue triage](triage.md) | Existing application with saved data | A keyboard user can reopen a saved view | Regressions, accessibility and data compatibility |

Start with the importer. Its expected totals are easy to check independently, so a discrepancy is easy to explain in a spoken report. The service adds concurrent operations and the application adds maintenance of someone else's code.

Before comparative runs, pin the input fixtures, host, public interface, failure semantics, evaluator version and quality thresholds. Supply a versioned starter for issue triage. Keep at least one input variation outside the builder packet. Report correctness, usability, implementation effort and review findings separately. Preserve the first attempt and the revision that passed review.
