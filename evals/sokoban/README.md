# Crate puzzle checks

Use the [brief](../suite/games/04-sokoban.md) and [common procedure](../suite/README.md). Inspect the player, crates, targets and walls in grid coordinates. Compare each initial board with the supplied text. Keep these solution traces outside the builder packet.

## Independent solution traces

Start from reset. Each letter means one step up, down, left or right. Uppercase letters push a crate. Lowercase letters walk. These are reproducible examples. Players can use any legal solution.

| Puzzle | Trace | Steps | Pushes |
| --- | --- | --- | --- |
| Turn the corner | `UluRR` | 5 | 3 |
| Side by side | `rUUdLdlUUluR` | 12 | 6 |
| The narrow crossing | `rrruUddlluUUdRRUrDD` | 19 | 8 |

Run `python3 -m unittest discover -s tests -p 'test_crate_layouts.py'` to validate the fixtures against the text. Then replay through the actual controls. Passing the fixture check alone says nothing about a submission.

| Core | Exercise | Pass condition |
| --- | --- | --- |
| 1 · Steps | On puzzle 1 move left, then right. Attempt to move down. | Each legal action moves one square. The wall stops the third action. |
| 2 · Push | On puzzle 1 push up twice, then step down. On puzzle 2 walk left, up, then attempt right. | Only the first push succeeds. The wall blocks the second. Stepping back leaves the crate in place. The adjacent pair cannot move as a train. |
| 3 · Undo | Reset puzzle 1. Push up, attempt up again, then undo twice. Replay the solution and undo the last push. | First undo restores the opening board despite the blocked attempt. Empty undo changes nothing. Undo at victory restores the penultimate player and crate positions, exposes the target and resumes play. |
| 4 · Victory | Stop one step before the end of each trace, then take the final step. | Only the final push triggers victory. Reversing and repeating it works. The third solve acknowledges the full set. |
| 5 · Reset | Reset midway and after solving each puzzle. Undo immediately after reset and upon entering the next puzzle. Replay from scratch. | All three initial states are exact, history never leaks across boundaries and each trace completes. |

For the blind review, ask whether the player could predict a blocked push, distinguish occupied targets and recover from a mistake without losing their place. Record any confusion independently of the move checks.
