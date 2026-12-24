---
title: "How to Play Google Minesweeper"
description: "How to play Google Minesweeper: web and mobile board sizes, first-click safety, 2026 phone flagging and chording."
date: 2026-12-24
lastmod: 2026-12-24
weight: 2
categories: ["minesweeper-deduction"]
genre: "Deduction"
faq:
  - q: "Is Google Minesweeper always guess-free?"
    a: "No. Google uses a no-guessing-style generator, but the algorithm is not perfect and a few boards still force a guess. There is no separate no-guess mode or stricter setting. If two layouts fit every number and use the same number of mines, it is a real guess."
  - q: "Why doesn't long-press flag on my phone?"
    a: "On a phone browser a long press is often read as text selection or a context menu, and lifting a moment early counts as a tap that opens the tile. Use the flag toggle instead: switch to flag mode, check the indicator, then tap. If long press works, hold still until the flag appears."
  - q: "Why did my first click only open one number?"
    a: "First-click protection guarantees the first tile is safe, not that it sits in an empty area. If it borders mines, only a single number opens. Read it: a 1 limits its mine to neighbouring tiles, and you deduce outward. A fresh round is the only option if there is no safe move."
  - q: "Can I make a custom board size in Google Minesweeper?"
    a: "No. Google offers three fixed difficulties on the web and three fixed layouts on mobile, with no field for a custom width, height or mine count. For other sizes, use another Minesweeper version or an open-source client."
game:
  name: "Google Minesweeper"
  genre: "Puzzle / deduction"
  platform: "Google Search — web and mobile browsers"
  developer: "Google (free built-in minigame)"
  controls: "Desktop: left click reveal, right click flag, left+right or middle click to chord. Mobile: tap reveal, flag toggle, tap number then shovel icon to chord"
  play_url: "https://www.google.com/fbx?fbx=minesweeper"
  play_label: "Open Google Minesweeper"
  checked: "2026-12-24"
---

{{< quickref >}}
**Board sizes in Google Minesweeper**

| Device | Easy | Medium | Hard |
| --- | --- | --- | --- |
| Web | 10 × 8, 10 mines | 18 × 14, 40 mines | 24 × 20, 99 mines |
| Mobile | 6 × 12, 10 mines | 10 × 21, 35 mines | 13 × 28, 75 mines |

- **Open it:** search `minesweeper` on Google or go to `google.com/fbx?fbx=minesweeper`.
- **Desktop:** left click opens, right click flags, left+right or middle click chords.
- **Mobile:** tap opens; flag with the toggle; to chord, tap the number, then the shovel icon above it.
{{< /quickref >}}

Google Minesweeper is the free game inside Google Search: no install, no account, three difficulty buttons. The core rules match any Minesweeper board, so this page covers only what is **different** about Google's build. For deduction patterns such as 1-2-1 and 1-2-2-1, read [Minesweeper Tips & Strategy](/games/minesweeper-tips-strategy/).

## What Google's Version Changes

Google follows classic rules: numbers count mines in the eight surrounding tiles, flags mark suspects, and opening a mine ends the round. The wrapper is different: you start from the results page, difficulty is three fixed buttons, and mobile uses a taller, narrower grid. Google also protects the first click and uses a generator that tries to avoid guesses — which is where confusion starts.

## Board Sizes and Mine Counts

The web and mobile versions do not share layouts. On the **web**, Easy is 10 × 8 with 10 mines, Medium is 18 × 14 with 40 mines, and Hard is 24 × 20 with 99 mines — the classic Expert total. On **mobile**: Easy is 6 × 12 with 10 mines, Medium is 10 × 21 with 35 mines, and Hard is 13 × 28 with 75 mines. 

## First-Click Safety and the One-Number Start

Your first tile is always safe: Google places the mines after that click. The protection stops there. If the first click opens only a single number, nothing is broken; that tile borders mines, so there was no empty pocket to flood open. Read the number and deduce: a 1 limits its mine to the neighbouring covered tiles. Both a big opening and a lonely 1 are normal.

## Flagging on a Phone: What Works in 2026

Touch controls cause most of the frustration, because a tap can mean two things. Google's mobile version uses a **flag toggle**: a flag button switches the next tap between "open" and "flag" mode. Check the indicator before tapping; forgetting to switch back turns flag mode into a lost round.

Long-press flagging is the most-searched feature and the one that fails most. On Android and iOS browsers, a long press can be captured as text selection or a menu; lift a fraction early and the tile opens. If your version supports long press, hold completely still until the flag appears; if not, use the toggle. On desktop, right-click may open the browser menu instead of flagging; use the game's own control.

## Chording on Mobile and Desktop

Desktop chording is familiar: left and right click together on the number, or middle-click it. On mobile, older guides (including 2020 speedrun notes) say to double-tap a number; that no longer matches the current interface. In the build checked in late 2026, **tap the number, then the shovel icon above it**. If no shovel appears, one of its mines is not flagged yet. On a trackpad, use a mouse or a version with tap-to-chord.

## Is Google Minesweeper Guess-Free?

Google uses a no-guess-style generator, and the community's notes describe it as **not perfect**: a few boards still generate with a forced guess. There is no stricter mode, no custom board size, and no reroll short of a new game. Hard on the web, with 99 mines in 480 tiles, is where a real 50/50 is most likely.

If two layouts fit every number and use the same number of mines, it is a genuine guess. Before accepting that, count the remaining mines, re-read the edges, and check your flags, as covered in the [Minesweeper strategy guide](/games/minesweeper-tips-strategy/).

## Desktop vs Mobile Controls

| Action | Desktop web | Mobile web |
| --- | --- | --- |
| Open a tile | Left click | Tap |
| Flag a tile | Right click | Flag toggle, or supported long press |
| Chord a number | Left + right click, or middle click | Tap the number, then tap the shovel icon |
| Change difficulty | Difficulty button above the board | Difficulty button in the game panel |

## Game Facts

{{< game-facts >}}

## FAQ

{{< faq >}}

## Related Guides

{{< related-guides >}}
