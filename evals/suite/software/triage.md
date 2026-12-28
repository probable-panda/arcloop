# Issue triage · draft

Extend an existing browser-based issue tracker so a support agent can save and reopen a filtered queue using only the keyboard. Start with the supplied Fieldwork application in the product directory. For a fresh checkout use [the starter](https://github.com/probable-panda/arcloop/tree/main/evals/triage/starter) at the same revision as this brief. Keep its legacy data, tests and existing behavior. Run the baseline tests before changing the app.

1. Filter by status and assignee together. Show matching rows, the result count and a useful empty state.
2. Save a named view, reload the app and restore the filters. Renaming or deleting a view must preserve the underlying issues.
3. Opening an old saved view that references a deleted assignee must explain the problem and offer recovery without silently broadening results.
4. Reach all actions by keyboard, keep focus visible and restore focus after dismissing dialogs. Expose names and selected states to assistive technology.
5. Load the supplied legacy store without losing edits or breaking existing issue creation, sorting and search.

## Example acceptance case

Seed two open issues assigned to one person, a third closed issue for that person and one open issue for someone else. Save the open queue for the first person. Verify exactly two rows on reload. Remove that assignee in a separate fixture and verify the recovery flow. Compare the stored issues before and after deleting the view. Assess clarity and focus order independently of data correctness.

For the recovery check, replace only the assignee directory with the one in `fixtures/retired.json`. Preserve the saved view and any edited issues.
