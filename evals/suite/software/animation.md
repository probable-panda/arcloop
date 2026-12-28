# Frame-by-frame animation · iPad draft

An artist wants to sketch a sequence by hand on an iPad and see it move while drawing. Make it easy to move between the current drawing, adjacent frames and playback without losing the artist's place.

The owner proposed an iPad drawing app for frame-by-frame animation. The interaction details and checks below are proposals for a first evaluation.

## Drawing and playback

1. Draw and erase on the current frame with Apple Pencil. Keep marks under the tip as the artist zooms and pans with fingers. A resting hand should leave no strokes. Allow undo and redo without changing neighboring frames.
2. Show a timeline with thumbnails and a clear current frame. Insert a blank frame, duplicate, reorder and delete frames. Editing a duplicate must leave the original intact.
3. Offer onion skinning. Show faint versions of the previous and next drawings in distinct colors so the artist can position the next stroke. Let the artist turn either reference off. Keep these guides out of the drawing and playback.
4. Scrub through frames and play the sequence in a loop at a chosen frame rate. Hold a drawing for extra beats without redrawing it. Pause on a frame, change a stroke and replay immediately.
5. Save the editable project locally, including frame order, holds and playback speed. Restore it after closing or backgrounding the app. Export a playable animation and inspect it outside the app.

## Example acceptance case

Draw a bouncing ball in three poses. Use the neighboring drawings to add an in-between pose. Duplicate a frame, squash the ball in the copy and undo and redo the stroke. Reorder the frames and hold the landing pose for two beats. At six frames per second the five drawings with one extra beat should play for one second per loop.

Reopen the project and compare playback with the export. Check the order, timing, untouched source drawing and absence of guides. Pause on a drawing, edit it and confirm that only that pose changes.

## What needs an iPad

An automated run can check the timeline, persistence and exported frames. Record the device, input method, artwork size and playback settings. On physical hardware, assess fast curves, contact near the edge, drawing with a resting palm and switching between Pencil and finger gestures. Leave any unmeasured drawing feel and latency open when using simulated input.
