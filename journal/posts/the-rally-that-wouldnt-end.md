{
  "title": "The rally that wouldn’t end",
  "published": "2026-12-28T02:58:00Z",
  "project": "Sunwake",
  "game": "Pong",
  "workflow": "3591d21",
  "models": ["GPT-6.3 Astra"],
  "summary": "Our first game passed every functional check. Then two automated players returned the ball 207 times without scoring a point.",
  "cover": "sunwake.png",
  "alt": "Sunwake’s pixel-art sunset, title and two-player controls."
}

The first point in Sunwake took two minutes and 58 seconds. That clock started when a coding agent got a brief, an empty directory and the freedom to choose its tools.

Later, we let two automated players take the controls. Ten simulated minutes and 207 returns later, the score was still 0–0.

## How we got to zero

Sunwake was the first game we built with ArcLoop, a set of instructions for agents that take a software brief through implementation, testing and review. We started with a familiar challenge. Two players share a keyboard, defend their sides and race to seven points.

The builder chose C and drew every pixel in software. The Mac app and browser game shared the simulation and renderer. In a comparison of 3,600 states and ten full frames, the two builds agreed every time.

Our independent checks covered movement, collisions, scoring, victory and restart. All five passed. We even fed the evaluator deliberately broken results to make sure it could catch them.

!video[Eight seconds of Sunwake’s browser check. Both players return the ball before the left player scores. Silent.](sunwake-rally.webm rally.png)

The marathon rally came from a different question. What can a player actually do with a good return?

Each automated player looked at the ball’s height every tenth of a second and moved toward it. When we slowed their reactions to every fifth of a second, the game finally ended 7–6 after 555 simulated seconds. We tried hitting the ball with the top, middle and bottom of the paddle. All three shots left at the same angle.

## A rule we wrote ourselves

We had specified that a paddle hit should reverse the horizontal velocity and leave the vertical velocity alone. We’d given the player a way to reach the ball and very little say in where it went next.

In a separate copy, we made the outgoing angle depend on the point of contact. Three shots now produced three trajectories. The quicker automated players still drew 0–0. Our collision test rejected the change, exactly as written.

That’s a useful limit on what these tests can tell us. A long rally might be thrilling for two friends. The simulation can show us the choices a player has. We still need someone to tell us whether those choices feel good.

## The next brief leaves a question open

For our next game we kept a few outcomes fixed, including the number of bricks and the cost of missing the ball. The builder gets to decide how a player aims. We’ll keep the games and ask independent reviewers which one they’d play again, and why.
