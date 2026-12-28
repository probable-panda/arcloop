# Field inspection · mobile draft

A facilities worker records problems in a building with intermittent reception. Build an installable phone app for iOS or Android. The worker must be able to complete the inspection offline and send it later. Use a local test receiver and synthetic site data.

1. Choose a site, mark each item checked or needing attention and add a note to any problem. Make the checklist usable on a small touch screen and expose labels and states to a screen reader.
2. Allow an optional photo from the phone camera. Request access only when the worker chooses to take a photo. Denial or cancellation must preserve the note and permit completion without a photo.
3. Save progress locally. Background the app, terminate it and reopen it offline. Restore the site, item states, notes and any saved photo.
4. Allow completed reports to queue offline. Show whether each report is saved locally, waiting to send or confirmed by the receiver. Let the worker retry after a failure.
5. A lost acknowledgment and a subsequent retry must leave exactly one report at the receiver. Confirm delivery only after acknowledgment. Keep other queued reports intact.

## Example acceptance case

Inspect two sites offline. Deny camera access on the first and save a note. Add a test photo on the second. Restart the app with both reports queued. Reconnect and have the test receiver store the first report but drop the response. Retry and verify exactly two distinct reports, one photo attached to the correct site and no lost notes.

Exercise installation, touch input and interruption on a phone or simulator. Record any injected permissions, images and network failures. Leave physical camera behavior unverified if only a simulated capture was available. Pin the receiver protocol and failure fixture before a comparison.
