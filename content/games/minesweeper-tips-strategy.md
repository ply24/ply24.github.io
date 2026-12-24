---
title: "Minesweeper Tips & Strategy"
description: "Minesweeper strategy: the 1-2-1 and 1-2-2-1 patterns, reading the mine counter, chording, and spotting a real 50/50."
date: 2026-12-24
lastmod: 2026-12-24
weight: 1
categories: ["minesweeper-deduction"]
genre: "Deduction"
image: "/images/games/kaboom.webp"
faq:
  - q: "Why is this Minesweeper board a 50/50?"
    a: "When two or more mine layouts fit every number equally, no logic separates them. Count the remaining mines first: if both layouts need the same number, it is a real guess; if one needs fewer, the counter points to the other. Re-check the edges and flags first."
  - q: "Why does Minesweeper say the numbers are wrong after I lose?"
    a: "Usually the numbers are correct. After a loss the game draws a crossed-out bomb on every flag you put on a safe tile. That icon is not a mine and does not count toward neighbouring numbers. A 1 beside one real mine and one crossed-out flag is telling the truth."
  - q: "How do I flag on a phone without blowing up a mine?"
    a: "Use the flag toggle when your version has one: switch to flag mode, check the on-screen indicator, then tap the tile. If your version uses long press, hold still until the flag appears and only then lift. Lifting early counts as a tap and opens the tile."
  - q: "How do I chord on a touchpad or phone?"
    a: "On a desktop mouse, press left and right together on the number, or middle-click it. Trackpads have no two-button chord, so use a mouse or a version with tap-to-chord. On touch screens: opensweeper chords when you tap a number; Google Minesweeper mobile (December 2026) needs a tap on the number, then the shovel icon above it."
game:
  name: "Minesweeper"
  genre: "Puzzle / deduction"
  platform: "Web browser (desktop and mobile)"
  developer: "Classic rules; open-source build: opensweeper (MIT)"
  controls: "Left click or tap to reveal, right click or long-press to flag, middle click or left+right to chord"
  play_url: "https://danheskett.com/dist/opensweeper/"
  play_label: "Play opensweeper (MIT, open source)"
  checked: "2026-12-24"
---

{{< quickref >}}
- **Counter first.** Mines left minus flags placed. At 0, all remaining covered tiles are safe; negative means you over-flagged.
- **Subtract before you guess.** A number minus its confirmed flags leaves the mines still hidden around it.
- **1-2-1 on a wall** means the two outside tiles are mines and the middle one is safe.
- **1-2-2-1 on a wall:** the two middle tiles are mines, the outside two are safe.
- **Never chord on unproven flags.** One wrong flag turns a safe click into a loss.
{{< /quickref >}}

Most Minesweeper losses are one missed pattern, one unchecked flag, or a click that came a moment too early. This guide covers deduction: reading the numbers, clearing finished areas fast, and recognising the few positions where no logic can help. New to Google's version? Start with [How to Play Google Minesweeper](/games/google-minesweeper-guide/).

## Reading the Remaining Mine Counter

The counter at the top shows **total mines minus flags placed**. Check it whenever your deduction stalls. If it reads 0, every covered tile left is safe and you can open them in any order. If it goes negative, you have placed more flags than mines, so at least one flag is wrong.

The counter also breaks late-game ties: if two covered groups each need a mine and two mines remain, both really do hold one. If one mine remains across two identical groups, it is not a 50/50. One warning: the counter counts flags, not correct flags, so a board at 0 can still hide a wrong flag.

## Edge Subtraction and the 1-2-1 Patterns

Every number counts mines in the eight surrounding cells. **Subtract** proven flags from a number and the remainder applies only to the covered neighbours left. If a number equals the covered tiles touching it, all of those are mines; if the remainder is 0, they are all safe.

**Wall patterns** come from numbers sharing the same small set of covered neighbours.

{{< diagram name="minesweeper-121" caption="Figure 1 — The 1-2-1 pattern against a wall: three numbers share only the three covered tiles below them; the outside two are mines and the middle is safe." >}}

In **1-2-1** against a wall, the three numbers only see A, B and C. The left 1 needs one of A and B, the right 1 needs one of B and C, and the 2 needs two of the three. The only layout that fits is A and C as mines with B safe. **1-2-2-1** works the same: the two middle tiles are mines and the outside two are safe. **1-1** against a wall makes the far covered tile safe, and **2-2** on an edge usually proves one mine in each pair.

## Chording on Desktop, Trackpad and Phone

Chording uses a number to open all its remaining neighbours at once.

- **Mouse:** click left and right together on a number whose mines are all flagged, or middle-click it.
- **Trackpad:** no real two-button chord; use a mouse or a version with tap-to-chord.
- **Phone:** opensweeper chords when you tap a number. Google Minesweeper mobile (December 2026) asks you to tap the number, then tap the shovel icon above it.

Chord only when the flags are proven: one wrong flag turns the chord into the mine. When unsure, open safe tiles one by one.

## Real 50/50 or a Pattern You Missed?

Before you accept a guess, check:

1. **Counter:** remaining mines equal to covered tiles means all are mines; zero means all are safe.
2. **Pockets:** a group touching no number is unconstrained but still uses its share of the counter.
3. **Edges:** look again for 1-2-1, 1-2-2-1, 1-1 or 2-2.
4. **Flags:** a wrong flag makes correct numbers look inconsistent.

If two layouts fit every number and use the same number of mines, it is a real guess. No tip turns a true 50/50 into a deduction, and losing to one is not bad play.

{{< diagram name="minesweeper-wrong-flag" caption="Figure 2 — What a lost board looks like. The crossed-out flag is a flag on a safe tile, not a mine, and does not count toward the 1." >}}

## Endgame Habits That Save Runs

When the counter is small, slow down and re-count before every chord. Remove any flag you doubt at once. Open safe tiles from the outside in so each new number has fewer hidden neighbours. After a lucky guess opens a 2, read it before clicking again.

## Game Facts

{{< game-facts >}}

## FAQ

{{< faq >}}

## Related Guides

{{< related-guides >}}
