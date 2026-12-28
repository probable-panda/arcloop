# Compare drafts · native desktop draft

An editor has two versions of a document and wants to combine selected changes without losing the originals. Build a standalone native desktop application. Use macOS for the initial evaluation. The toolkit and language are open.

1. Open two local UTF-8 text files with the system file picker or by dropping files from the desktop. Show the file names, a readable comparison and a separate result that starts with the first file's contents.
2. Let the editor move between changed sections, accept individual changes from the second file and undo or redo each decision. Support keyboard use and preserve selections when the window resizes.
3. Use the system save dialog to write a new file. Keep both source files intact. Handle cancellation and failed saves without discarding edits or marking them saved.
4. If another program changes the saved result before the next save, warn the editor before overwriting it. Offer a way to save the current work separately.
5. Closing a window with unsaved work must offer save, discard and cancel. Reopening the saved document must recover exactly the chosen text.

## Example acceptance case

Use three paragraphs separated by blank lines. The second file corrects the first paragraph and replaces the last one. Accept both changes, undo the last, resize and save. The result should contain the corrected opening and the original ending. Verify both input files byte for byte.

Edit the saved result from a separate process while a new change is pending. Attempt a save, cancel and then save a copy. Verify both versions survive. Exercise the real desktop controls with disposable files and check whether the editor can tell which version will be saved.
