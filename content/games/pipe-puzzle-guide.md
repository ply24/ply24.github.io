---
title: "Pipe Puzzle: Rules & How to Solve"
description: "Pipe Puzzle rules and fixes: what counts as solved, why connected pipes do nothing, fixed source tiles, and phone tips."
date: 2026-12-24
lastmod: 2026-12-24
weight: 4
categories: ["grid-logic-puzzles"]
genre: "Pipe-connection"
image: "/images/games/hexapipes.webp"
faq:
  - q: "I connected all the pipes but nothing happened — why?"
    a: "Check four things: a loose end pointing into a wall or empty tile, especially on a branch; a second network not joined to the source; a closed loop if the rules forbid loops; and, in Pipe Mania-style versions, whether the path reaches the exit arrow. Connected pipes that miss the exit are not solved."
  - q: "Can I rotate the source tile, or is it fixed?"
    a: "It depends on the version. In most single-network puzzles the source or fixed tiles cannot be rotated and are marked with a lock or a different colour; if a tile does not turn when tapped, build around it. In some games the valve tile rotates like any other piece."
  - q: "Do I have to connect every single pipe?"
    a: "That depends on the rule set. In single-network games such as Net or Pipes, yes: every pipe tile must join one network with no loose ends and no loops. In Pipe Mania or Pipe Dream-style games, no: only a path from source to exit is needed, and spare pipes can be ignored."
  - q: "Why does one tap turn the wrong pipe on my phone?"
    a: "Small tiles sit next to each other, so a finger a few pixels off turns the neighbour. Zoom in if the page allows it, tap the centre slowly, and check after each tap. Landscape rotation helps if the game supports it."
game:
  name: "Pipe Puzzle"
  genre: "Pipe-connection puzzle"
  platform: "Web browser (mouse or touchscreen)"
  developer: "Pipe Puzzle by tassaron (MIT)"
  controls: "Click or tap a pipe tile to rotate or place it; pause button; mouse or touchscreen"
  play_url: "https://tassaron.com/game/pipe-puzzle"
  play_label: "Play Pipe Puzzle (MIT, open source)"
  checked: "2026-12-24"
---

{{< quickref title="Quick Reference — 3 steps" >}}
1. **Lock the dead ends and corners.** A corner has only one orientation that matches its walls. Rotate corners and single-end pieces first.
2. **Connect the straight runs.** Work outward from the source or the locked corners, joining tiles one junction at a time so every open end has a partner.
3. **Scan the whole board for a missed loose end.** Check every branch, edge and isolated pipe tile before you decide the puzzle is broken. One loose end stops the win.
{{< /quickref >}}

The number one pipe puzzle complaint is not difficulty. It is "I connected everything and nothing happened". Usually the game is right and one end of one pipe is still open off the main path. This guide explains what "solved" means across the pipe puzzle families, shows how one hidden loose end fails a finished-looking board, and covers the controls behind the rest of the frustration.

## What Counts as Solved? (Rules Vary by Version)

"Pipe puzzle" is a family name, not one rule set. Check which family you are playing first.

**Single-network rotation puzzles (Net, Pipes, "rotate the pipes" games).** You rotate tiles in place. To win, all pipe tiles must form **one connected network** with no open ends and, in most versions, **no closed loops**. Every pipe end must meet a matching end on the neighbouring tile. Fixed tiles cannot rotate.

**Pipe Mania / Pipe Dream-style games.** You place or rotate pieces while a countdown runs; water then flows from the source and you win by guiding it to the exit arrow. Not every pipe needs to be connected — only the path the water travels.

Hybrid variants exist too: some allow loops, some require every tile. Check the goal text or the loose-end counter on your version.

## Why "Connected Everything" Still Does Nothing

{{< diagram name="pipe-puzzle-solved-vs-loose" caption="Figure 1 — Left: a completed connection, with every pipe end matched between the fixed source and the exit. Right: the same main path reaches the exit, but a branch ends in an open edge pointing into an empty cell. That single loose end fails the check." >}}

When the board looks finished but the game does not react, check:

1. **Loose end.** Scan every pipe opening and branch, not just the main line. The missed end is usually on the far side of the grid or on a short branch.
2. **Second network.** Some tiles may form their own group that never joins the source.
3. **Closed loop.** In no-loop versions, a ring with all ends matched is still a failure.
4. **Source and exit.** The source must be in the network; Pipe Mania-style games also need the path to reach the exit arrow.
5. **Isolated tile.** A pipe tile touching nothing is a loose end.

## Fixed vs Rotatable: Source Tiles and Locked Pieces

Most rotation puzzles mark immovable tiles. The source, the goal tile or any piece with a lock symbol stays put and keeps its direction; tapping does nothing, so build around it. Some games hide it: the tile with a circle or valve rotates like any other. Test one tap before planning. A long press may lock a tile rather than rotate it.

## Clockwise-Only Taps and Other Interface Quirks

Many pipe games rotate only **clockwise** on each tap, so a 90-degree turn the other way takes three taps and a reversal takes two. Count taps and watch the pipe turn; blind tapping knocks correct tiles out of place. Use pause or reset before making things worse.

## Phone Tips: Small Grids and Wrong-Tile Taps

- **Zoom if you can.** Pinch-zoom the page, or rotate to landscape for a wider grid.
- **Tap the centre and lift.** One tap, check, next tap; fast tapping on adjacent tiles causes mis-taps.
- **Work from the edges inward.** Corners are bigger targets with fewer orientations.
- **Avoid dragging across the grid** if long press marks edges.

## A Solving Order That Works

Start with the fewest legal orientations: corners, dead ends and fixed pieces. Connect outward along straight runs, keeping one end matched before starting the next. Junctions come last. Trace the network from the source after every few tiles; that catches the hidden loose end before you press reset.

## Game Facts

{{< game-facts >}}

## FAQ

{{< faq >}}

## Related Guides

{{< related-guides >}}
