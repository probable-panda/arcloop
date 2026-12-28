{
  "title": "How many lanterns are left?",
  "published": "2026-12-28T10:26:21Z",
  "project": ["Lanternfall"],
  "game": "Brick clearing",
  "workflow": "13c5348",
  "models": ["Claude Sonnet 5.5", "Gemini Neon"],
  "summary": "The counter said one. The picture showed twenty-four. Both came from the same Mac app during a passing test.",
  "cover": "lanternfall-early.png",
  "alt": "Lanternfall’s assisted round shows a count of 1/24 over four full rows of paper lanterns."
}

Look at the counter in the top right. Now count the lanterns.

![The first Mac capture. The board holds 24 glowing lanterns while the counter says 1/24.](lanternfall-early.png)

We wanted to check the last shot. A test put the firefly directly below the final red lantern. The game reported one target left. The test saved a screenshot, struck the target and confirmed a win.

The screenshot told a different story. The firefly was still sitting on the paddle.

## Two frames later

Claude Sonnet 5.5 built Lanternfall. When a service limit interrupted repairs, we set the original aside and asked Gemini Neon to work on a separate copy. We ran the revised app on a Mac. A fresh Gemini reviewer noticed the contradiction in our screenshot.

The counter is text on the page. The board is drawn on a canvas. The test changed the game state and asked for a picture before the canvas had caught up.

We ran the same app again. This time the test let two drawing frames pass before taking the picture.

![After two animation frames the counter still says 1/24, a single red lantern hangs at the upper right and the firefly floats just below it.](lanternfall-settled.png)

There’s the shot we asked for. Both runs passed the same twenty checks. Only the second picture could show us where the firefly started.

## Could another agent catch it?

We wrote a small check for this particular window. It knows where the twenty-four lanterns hang. At each position it samples five points and looks for the warm colors of the paper. It never asks the game how many lanterns are left.

We launched the Mac app ten more times, alternating between the two ways of taking the picture. All ten runs reported one remaining target. The five immediate pictures each contained twenty-four. The five delayed pictures each contained one, in the right place.

## The one-line repair

For the screenshot repair, Gemini added one line to the supplied test. Every other file in that revision stayed byte-for-byte identical. We unpacked the repair and ran the test five more times. All five screenshots showed the single lantern in the upper right.

A delay that worked on one Mac might fail on another. We can test the picture itself against the expected scene. For this test, one lantern should be lit at the upper right and the ball should sit underneath it. If the picture disagrees, keep it and flag the evidence.

Both pictures came from an assisted setup. We kept the blind play results and the original submission unchanged.
