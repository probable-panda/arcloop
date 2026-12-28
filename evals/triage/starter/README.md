# Fieldwork

A small, offline issue tracker for one support desk. Open `index.html` in a current browser with local storage enabled. No build, package installation or account is needed. Use the same browser, profile and location to see earlier edits. File URL storage varies by browser. You can also serve this directory from an existing static web server with a stable origin.

## Use the desk

- Tab to **New issue** or an issue title and press Enter. Fill in the title, details, status and assignee. Use **Save issue** to keep the change. Escape or **Cancel** discards it.
- Focus returns to the button that opened the editor. If an edit removes a search match, focus moves to search. Creating an issue clears search.
- Search matches part of the title, description or numeric ID, ignoring case. Try `CSV`, `#103` or `billing`. Sort results by most recent update, oldest update or title. Search and sorting reset on reload.
- If a write fails, the editor keeps the draft open for retry. The app won't replace unreadable data on startup. Check browser storage permissions and the stored JSON before reloading.

## Data and fixtures

The browser stores a single JSON object under `fieldwork.issues.v1` in localStorage. Use one active tab. Concurrent edits to the same store can overwrite each other.

On first launch, `fixtures/legacy.js` supplies the version 1 store. It contains a workspace name, an assignee directory and four issues. Mira Chen owns open issues #104 and #102 and closed issue #101. Jo Ellis owns open issue #103. An issue has a positive numeric ID, a title and description, an open or closed status, an assignee ID or null, and an ISO update time. Imported source labels are retained.

`fixtures/retired.json` contains the same four issues after Mira left the directory. In a disposable browser profile, paste its JSON into the local storage entry and reload. Existing assignments display **Former member (mira)**. Editing another field preserves the assignment. New issues can only use current members or **Unassigned**.

## Verify

Run `node --test` in this directory with Node 20 or newer. The suite uses the built-in test runner and separate in-memory stores.

For a keyboard check, enable keyboard navigation for all controls in your browser. Tab to **New issue**, press Enter, verify focus in **Title**, then Tab to **Description** and press Escape. Check that focus returns to **New issue**. Search for `March`, edit the one matching title to drop that word, and save. Focus should return to search. Clear the search and reload to verify the edited issue remains.
