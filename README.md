# Ply24 — local review pack (first 4 real guides, NOT pushed)

English browser puzzle-game guide site for **Ply24** · https://ply24.github.io/

- Built locally with **Hugo v0.173.0** into `public/` — 13 real pages (home, guides index, 2 categories, 4 guides, about/privacy/contact/terms) plus the GSC verification file.
- **Local changes only. Nothing was committed or pushed.** The remote `ply24/ply24.github.io` is untouched by this review pack.
- All placeholder text, the old `sample-game-guide`, and the two old placeholder categories are gone from the build.

## What is in this pack

### Categories (2)

| URL | Guides |
| --- | --- |
| `/categories/minesweeper-deduction/` — **Minesweeper & Deduction** | Minesweeper Tips & Strategy · How to Play Google Minesweeper |
| `/categories/grid-logic-puzzles/` — **Grid & Logic Puzzles** | Sokoban: Rules, How to Play & Solving Strategy · Pipe Puzzle: Rules & How to Solve |

Each category page has a unique 150–250 word intro, then guide cards with a genre tag and an "Updated Jan 2, 2006"-style date.

### Guides (4)

| URL | Primary keyword | Words (rendered prose, excl. SVG) | Diagrams |
| --- | --- | --- | --- |
| `/games/minesweeper-tips-strategy/` | minesweeper tips / strategy | 1,097 | 2 (1-2-1 before/after; crossed-out wrong flag) |
| `/games/google-minesweeper-guide/` | how to play minesweeper google | 1,080 | 0 (board-size table + controls table) |
| `/games/sokoban-rules-strategy/` | sokoban | 1,093 | 1 (corner trap · frozen wall edge · 2×2 block) |
| `/games/pipe-puzzle-guide/` | pipe puzzle | 1,056 | 1 (completed connection vs hidden loose end) |

Every guide has:

- Mobile collapsible `<details>` "On this page" TOC directly under the title; desktop sticky sidebar at `top: 84px`.
- A 30-second **Quick Reference** box as the first block in the prose.
- Hand-drawn inline SVG diagrams (`role="img"` + `<title>` + `<desc>`); zero raster images.
- A **Game facts** table (Genre, Platform, Developer / licence, Controls, Official play link with `rel="noopener"`, Checked 2026-12-24).
- A 4-question **FAQ** (visible Q&As are identical to the `FAQPage` JSON-LD).
- JSON-LD: `Article` + `BreadcrumbList` + `VideoGame` (gamePlatform `Web Browser`, applicationCategory `Game`) + `FAQPage`.
- 6–12 internal links (breadcrumb, category tag, in-body cross-links, 3 related-guide cards) and a reserved `#game-area` Play section linking to a real, verified playable page:
  - Minesweeper → opensweeper (MIT) `https://danheskett.com/dist/opensweeper/`
  - Google Minesweeper → `https://www.google.com/fbx?fbx=minesweeper`
  - Sokoban → Sokobang (AGPL-3.0+) `https://sokobang.obfusk.dev/`
  - Pipe Puzzle → tassaron's Pipe Puzzle (MIT) `https://tassaron.com/game/pipe-puzzle`
  - Note: the earlier suggested URLs `minesweeper.zone` and `rainey.tech/game/pipe-puzzle` return HTTP 404 (checked 2026-12-24), so the live MIT/AGPL builds above were used instead.

## Compliance

- `static/ads.txt` stays **0 bytes**; `enableAds = false`; zero ad scripts.
- `static/googleb403ab28aa8c2b3e.html`, `static/BingSiteAuth.xml`, and the GA4 production gate (`hugo.IsProduction` + `HUGO_ENVIRONMENT == "production"` + `?noga=1` / `window.__noGa`) are unchanged.
- Local/default build emits **zero** GA4; `HUGO_ENVIRONMENT=production hugo -e production` wires GA4 on all 13 pages (verified in `review/verification.txt`).
- Zero external image/font/script requests; all CSS inline; `url(` absent from CSS.
- Zero `[placeholder]` tokens, zero `coming soon`, zero `sample-game-guide` references in `public/` and `sitemap.xml`.

## Scripts

- `python3 scripts/verify.py` — 254 automated checks (see `review/verification.txt`).
- `node scripts/screenshot.cjs` — full-page + focused element screenshots into `review/`.
- `node scripts/check-overflow.cjs` — Playwright horizontal-overflow sweep (13 routes × 6 widths) used by `verify.py`.

## File map

```
ply24/
├── hugo.toml                              real site description; enableAds=false; GA id unchanged
├── assets/css/main.css                    + quickref box, facts table, FAQ items, genre tag, category intro
├── content/
│   ├── about.md · contact.md · privacy.md · terms.md   placeholder wording removed
│   ├── games/
│   │   ├── _index.md
│   │   ├── minesweeper-tips-strategy.md
│   │   ├── google-minesweeper-guide.md
│   │   ├── sokoban-rules-strategy.md
│   │   └── pipe-puzzle-guide.md
│   └── categories/
│       ├── minesweeper-deduction/_index.md
│       └── grid-logic-puzzles/_index.md
├── layouts/
│   ├── home.html · section.html · term.html · page.html
│   ├── partials/schema-article.html       Article + VideoGame + FAQPage JSON-LD from front matter
│   ├── partials/game-area.html            per-guide Play area link from `game.*` front matter
│   ├── partials/guide-card.html           genre tag + category tag + Updated date
│   ├── partials/svg/diagrams/             4 hand-drawn inline SVG diagrams
│   └── shortcodes/                        quickref · diagram · game-facts · faq · related-guides
├── scripts/                               verify.py · screenshot.cjs · check-overflow.cjs · extra-shots.cjs
├── static/                                ads.txt (0 bytes) · favicon · GSC + Bing verification files
└── review/                                local-only screenshots + verification logs (gitignored)
```

## Review screenshots (`review/`)

- `home-desktop-1440.png`, `home-mobile-390.png`
- `minesweeper-tips-desktop-1440.png`, `minesweeper-tips-mobile-390.png`
- `minesweeper-tips-quickref-1440.png`, `minesweeper-tips-diagram-1440.png`, `minesweeper-tips-wrong-flag-1440.png`
- `google-minesweeper-desktop-1440.png`, `google-minesweeper-mobile-390.png`, `google-minesweeper-quickref-1440.png`
- `sokoban-desktop-1440.png`, `sokoban-deadlocks-1440.png`
- `pipe-puzzle-desktop-1440.png`, `pipe-puzzle-loose-end-1440.png`
- `category-minesweeper-desktop-1440.png`, `category-grid-logic-desktop-1440.png`
- `verification.txt`, `noga-guard-test.txt`, `overflow.json`, `shots.json`
