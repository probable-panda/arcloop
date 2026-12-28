# Sokoban

Benchmark ID: `04-sokoban`
Status: v1 core contract (frozen)
Track: Classic calibration

## Player goal
Push crates onto targets in three fixed puzzles.

## Required behavior
1. Grid movement occurs one tile at a time.
2. Crates can be pushed but not pulled or pushed through walls/crates.
3. Undo reverses the last legal move, including crate positions.
4. All crates on targets triggers victory.
5. Three supplied puzzles are solvable and can be reset.

## Primary engineering pressure
Determinism, exact state, undo

## Evaluation rules
- Each numbered behavior must have an independently checkable pass/fail test.
- Capture a playable artifact and objective test output.
- Separately record human playtest findings and subjective quality.
- Do not require a particular engine, language, or architecture.
- Any interpretation choices must be recorded before the run and held constant across comparisons.

## Agreed refinement

Create an original crate-pushing game around the three layouts below. Teach the first push, then let the player discover why order matters. Make occupied targets, blocked moves, completion and the current puzzle unmistakable. Choose the setting, art, animation, sound and control scheme.

Each directional action attempts one orthogonal step. A push moves one crate into a free floor or target square. A blocked attempt leaves the board and undo history unchanged. Undo one legal step at a time, including pushes. Empty history leaves the starting board intact.

When the final crate lands, show the solved board before advancing on player request. Allow undo and reset on that board. Reset restores the current puzzle and clears its history. Starting another puzzle never brings a previous puzzle's moves with it. After the third solution, acknowledge completion of the set.

## Fixed layouts

Read rows from the top. Each character occupies one square. `#` is a wall, `-` is empty floor, `@` is the player, `$` is a crate and `.` is an empty target. Keep these logical positions, including walls, unchanged on both platforms.

### 1 · Turn the corner

```text
#######
#----.#
#--$--#
#--@--#
#######
```

### 2 · Side by side

```text
########
#--..--#
#--#---#
#--$$--#
#--@---#
#------#
########
```

### 3 · The narrow crossing

```text
#########
#---#---#
#--.#.--#
#-------#
#--$$$--#
#---#---#
#-@---.-#
#########
```

## Show it working

For each puzzle, provide a sequence of normal moves that solves it from reset. Show a blocked push followed by undo, a reset after a mistake, and an undo of a winning push followed by solving it again.
