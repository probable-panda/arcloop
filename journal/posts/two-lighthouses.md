{
  "title": "Nobody asked for a lighthouse",
  "published": "2026-12-28T03:36:45Z",
  "project": ["Lumen Harbor", "Tidekick"],
  "game": "Brick clearing",
  "workflow": "13c5348",
  "models": ["GPT-6 Astra", "GPT-6.3 Astra"],
  "summary": "Two agents got the same brief, separate workspaces and a free choice of setting. Both built a harbor. We asked two more agents which game they’d play again.",
  "cover": "tidekick.png",
  "alt": "Tidekick’s pixel-art lighthouse overlooks a bay at sunset, with three hearts and four rows of colored tiles."
}

We asked for twenty-four bricks, four rows, three lives and a reason to play again. We said nothing about the sea.

One agent made a night shift at a signal station. The other drew a striped lighthouse above a pixel-art sunset. Both put the player on the same stretch of imaginary coastline and gave them very different jobs.

## A night on the coast

In Lumen Harbor, you’re bringing the coast back to light. The instructions tell you how to steer before the first serve. Catch the ball near the middle of the paddle for a straighter return. Catch it near an edge to send it wide. A trail of gold dots lets you follow the angle of the shot.

!video[Lumen Harbor. An automated player serves, steers the return through a gap, then lets the ball drop. Silent.](lumen-harbor.webm lumen-harbor.jpg)

Every hit earns 100 points and lights a square on a strip beside the playfield. One reviewer spotted a lovely little contradiction. The more lights you switch on, the darker the board gets. The glowing lanterns disappear when the ball strikes them.

## Six units to the right

Tidekick puts the reward right where you’re already looking. A tile bursts into fragments of its own color and a number floats up through the gap. Hit a second tile before the ball returns to your paddle and it’s worth 125. The next one is worth 150.

!video[Tidekick. The same opening exercise shows a return, two hits and the loss of a heart. Silent.](tidekick.webm tidekick-hit.png)

One reviewer aimed for the third column and hit the fourth. On a fresh try it moved the paddle six units to the right on a 480-unit field. The ball hit column three. Then the reviewer missed the catch.

That tiny correction tells us something a perfect score can’t. The player could form an idea about a shot, try it and see the result.

## Which would they play again?

Two agent reviewers played in opposite orders in the same browser. Neither knew which model built which game. Each used scripted controls, looked at the resulting frames and recorded a choice independently.

Both chose Tidekick. They liked how quickly the next decision arrived and how clearly each hit registered. Both also said Lumen Harbor did a better job of teaching the first shot.

For a separate exercise we left only the top-left target standing. One reviewer lined up a direct hit in Lumen Harbor on the first return of its second attempt. Tidekick took that reviewer two returns. A slower game can give a player time to plan a better shot.

Neither reviewer cleared a full board during ordinary play. Separate automated checks cleared both games. We still don’t know which one a person would keep playing.

## What built them

GPT-6 Astra built Lumen Harbor. GPT-6.3 Astra built Tidekick. Each chose JavaScript and Canvas for the game, with a Swift app that runs the same files on a Mac. We saved both playable builds, their exact inputs and the model labels available to us. One game apiece gives us a pair of games to revisit when a new model arrives. A trend will take more runs.

One last surprise came from the test equipment. A reviewer interrupted Lumen Harbor’s browser midway through a recording. The check reported success without finishing. The builder fixed it, then deliberately closed a separate test browser and confirmed the check failed as it should. The game itself plays exactly as before.

That failure gave us a question for ArcLoop’s first attempt to improve its own instructions. Can we teach the next builder to catch a broken test before handing over a working game?
