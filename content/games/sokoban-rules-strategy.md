---
title: "Sokoban: Rules, How to Play & Solving Strategy"
description: "Sokoban rules and strategy: push-only movement, moves vs pushes, the three classic deadlocks, and phone double-push fixes."
date: 2026-12-24
lastmod: 2026-12-24
weight: 3
categories: ["grid-logic-puzzles"]
genre: "Box-pushing"
image: "/images/games/sokobang.webp"
faq:
  - q: "Why is my box stuck in a corner? Can I pull it out?"
    a: "No. In Sokoban you can push boxes but never pull them. A box in a corner touches two walls, so there is no square to stand on to push it out. If it is not on a goal, the level can no longer be completed. Undo to before the push, or restart."
  - q: "How do I know if my Sokoban level is already unsolvable?"
    a: "Check every box for the three classic deadlocks: a box in a corner that is not a goal, a box against a wall edge you cannot get behind, and a 2x2 block of boxes. If any box can no longer reach a goal, the level is unsolvable, even with no warning."
  - q: "What is the difference between moves and pushes?"
    a: "A move is one step your character takes. A push is a move that moves a box. Walking around a box adds moves but no pushes. Versions may score by moves, pushes, or both, so a perfect route usually means the fewest pushes first."
  - q: "Why did my character push two spaces on my phone?"
    a: "Holding a key or on-screen arrow makes the input repeat, so the character steps again and pushes the box one square further, often into a wall or corner. Tap once and lift, use the single-step arrow buttons, and press undo straight away when it happens."
game:
  name: "Sokoban"
  genre: "Sokoban / box-pushing puzzle"
  platform: "Web browser (keyboard, mouse or touch)"
  developer: "Sokobang by FC Stegerman (AGPL-3.0+)"
  controls: "Arrow keys or on-screen arrows to move; click or tap beside the keeper to move; U to undo"
  play_url: "https://sokobang.obfusk.dev/"
  play_label: "Play Sokobang (AGPL-3.0+, open source)"
  checked: "2026-12-24"
---

{{< quickref >}}
- **Push, never pull.** One box at a time, only from behind.
- **Win condition:** every box on a goal square.
- **Moves vs pushes:** any step is a move; a step that moves a box is a push.
- **Before every push, ask:** can this box still reach a goal from the square it will land on?
- **Stuck?** Undo to the last push, or restart. A deadlocked board never tells you it is dead.
{{< /quickref >}}

Sokoban has one of the simplest rule sets in puzzle games: push boxes onto goals. The difficulty is that one push can quietly make a level impossible, and most versions let you keep walking inside that dead position. This guide covers the rules, the three deadlocks, and when to undo instead of fighting on.

## Sokoban Rules in Plain English

A level is a grid of walls, floor, goals, boxes and your character, the warehouse keeper. You move one square at a time and cannot walk through walls or boxes. Stepping toward a box pushes it one square in that direction, if the square behind it is empty floor or a goal.

Three limits define the game. You **push but never pull**. You **push only one box at a time**; a wall or second box behind it blocks the push. And **a level is solved when every box sits on a goal**, wherever your character stands. Goals do not lock a box on most versions, so you can still push one off by mistake.

## Moves vs Pushes

Every step is a **move**. A step that moves a box is also a **push**, so pushes are a subset of moves. Walking around a box adds moves but no pushes. Clients may grade pushes, moves or both; the best route means the fewest pushes, then the fewest wasted steps.

## The Three Classic Deadlocks

A deadlock is a position from which no sequence of pushes can put every box on a goal. These three shapes cause most wasted hours.

{{< diagram name="sokoban-deadlocks" caption="Figure 1 — The three classic Sokoban deadlocks: corner trap (two walls meet), frozen wall edge (you cannot stand in the wall to push the box away), and the 2×2 block (every push is blocked by a box)." >}}

**Corner trap.** A corner is two perpendicular walls. A box pushed into it has no square behind it on either axis. Unless the corner is a goal, the box and the level are finished.

**Frozen wall edge.** A box against a straight wall with no goal under that wall can never be pushed away from it, because pushing away means standing inside the wall. It can slide along the wall but never leave the wall row. If no goal lies ahead on that row, it is dead — the deadlock players miss most, because the box still moves.

**2×2 box block.** Four boxes in a two-by-two square cannot move: pushing any one means stepping into a square held by another. Unless all four squares are goals, it is over until you undo.

## How to Solve a Level Without Deadlocking

Work backwards. For each goal, ask **which direction its box must arrive from**. A corner goal can only be filled by a push along one axis; a wall goal needs a box already on that wall row.

Check the space around a box before touching it: room behind to stand, room in front for every push. A box pushed past its goal in a one-tile corridor can never come back. Keep boxes away from walls until you are ready to finish them, and fill corners and wall goals first.

## When to Undo vs When to Restart

Undo is for one bad push. If your version supports it (Sokobang uses the `U` key), undo as soon as a box lands where it cannot leave. Restart is for a broken position or a plan wrong from the start; there is no prize for rescuing a level that died twenty moves ago.

## Phone Controls: Avoiding the Accidental Double Push

A held key repeats, and a long press on an on-screen arrow or an over-long swipe can add a second step before you lift your finger. That second step is a push. Tap once and lift, or use single-step arrow buttons, and after any push near a wall or corner, check the box before the next step.

## Game Facts

{{< game-facts >}}

## FAQ

{{< faq >}}

## Related Guides

{{< related-guides >}}
