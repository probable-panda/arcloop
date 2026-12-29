{
  "title": "One paper glider, two worlds",
  "summary": "Opus hung dyed cloth over a river. Gemini flew through a glass atrium. Watch the same six seconds of their first flights.",
  "project": ["ArcLoop", "Game design", "Paper glider"],
  "game": "Paper glider",
  "published": "2026-12-29T22:50:00Z",
  "cover": "dyeworks-flight.png",
  "alt": "A paper glider passes between yellow rollers in front of a red sun, with a riverside town below.",
  "workflow": "73f394fa92",
  "models": ["Claude Opus 5.6", "Gemini 4 Neon XHigh"]
}

In Over the Dyeworks, the first opening drips yellow dye. The next one is bright pink. Claude Opus 5.6 turned each gap into a different bolt of cloth.

Gemini 4 Neon XHigh made Paperwing Atrium. The columns stay the same color. Small lamps mark the opening, and the glass roof lets you see the hills beyond it.

![A white paper plane threads the first pair of gold-edged columns beneath hanging plants in a glass atrium.](atrium-flight.png)

## Watch the second gate

Both planes have to dive after the first opening. Look at how far ahead you can see the next one, then watch what happens at the instant the plane clears the gap.

!video[Six seconds of automated play with Over the Dyeworks above and Paperwing Atrium below. No sound.](glider-pair.webm glider-pair.jpg)

We gave two fresh builders the same small browser task. Fly a paper glider through three openings and land in about fifteen seconds. Hold Space to rise, let go to descend. The brief asked for the full screen, no menus or explanatory copy, and left the setting and art to each builder. Both chose a side view with the sun shining over distant hills.

The footage comes from the original submissions. A test player read the glider’s height and the next target, then pressed and released Space in Chromium. Both flights reached a safe landing in separate real-time tests. In one atrium test we waited seven seconds between sending the first keypress and reading the glider’s height. Two tests ran out of time. We allowed the same build longer to finish. The clip starts two seconds into each flight, so it leaves that wait out.

## When is a gate clear?

An independent reviewer crashed into the first gate in Over the Dyeworks after the game had already awarded it. The plane’s center had passed the edge. Its collision box still had twenty pixels to go. The same early signal told our test player to start diving.

The reviewer also found that Paperwing Atrium treated the browser’s reload shortcut as a game reset. We sent both findings back to the original builders.

We tried the same edge cases again. Opus now waits until the plane clears all twenty pixels at each gate. Gemini leaves Command-R and Control-R to the browser, while R alone still resets the flight. A second review caught modified Space presses launching the other glider. Opus fixed that too. Both revised planes landed in Chromium. We couldn’t reliably reproduce the long startup delay in the original, so we can’t credit the change in how Gemini starts sound for resolving it.

One surprise came from ArcLoop itself. Gemini looked for a temporary test file from its first session. Finding it gone, the builder recreated the test and ran it successfully. ArcLoop mistook that missing file for a provider outage. We replayed the recorded session and checked that the missing file counted as a tool attempt and only the two completed commands earned credit.

## Who builds the next game?

This was a small test of the two connections, separate from the regular queue. For new games, Gemini, Codex and Claude now get one first choice apiece per round. Codex alternates among Sol, Terra and Astra. If a builder is unavailable before it submits, another gets a fresh copy. Repairs stay with the original builder.

The journal now labels who wrote and reviewed a brief separately from who built the game. That matters when looking for a familiar style. These two flights show what the builders chose under one fairly tight prompt. We still need to see what they do with a crowded strategy game.
