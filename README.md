# Ply24 — review pack (local build, NOT pushed)

English browser mini-game guide site for **Ply24** · https://ply24.github.io/

- Built locally with **Hugo v0.173.0** into `public/` (10 HTML pages).
- **Not committed, not pushed.** No remote was modified.
- Theme: `{{CATEGORY}}` browser mini-game guides — every category/game/developer value is a clearly marked placeholder (`[Category Name]`, `[Sub-category]`, `[Game Name]`, `[Developer Name]`).
- Review artifacts (screenshots, verification logs) are in `review/` and are excluded from git by `.gitignore`.

## Repository status — `ply24/ply24.github.io`

Checked read-only with `gh api repos/ply24/ply24.github.io` on 2026-12-24 (08:40 SGT):

| Item | Result |
| --- | --- |
| Repo exists / visible | Yes — public repo `ply24/ply24.github.io` (owner account `ply24`), created 2026-12-24T00:23:09Z |
| Default branch | `main` |
| Contents | **Empty** (no commits, no branches, no files, GitHub Pages not enabled yet) |
| Current GitHub connection | `@subricx` — `permissions: {pull: true, push: false}` |
| Push access | **Not granted.** The connected account `@subricx` is not listed with write access; read-only is possible because the repo is public |

To push after the site owner says「发」, write access must first be granted to the account/app that will push (add `@subricx` as a collaborator on `ply24/ply24.github.io`, or install/authorize the Pickle GitHub App on the `ply24` account with write permission). After the first push to `main`, enable **Settings → Pages → Source: GitHub Actions** once so the workflow can deploy.

## File tree

```
ply24/
├── .github/workflows/deploy.yml     GitHub Actions → GitHub Pages (on push to main)
├── .gitignore                       ignores public/, resources/, review/
├── hugo.toml                        site config (baseURL, params, taxonomies, TOC levels)
├── assets/css/main.css              single stylesheet (inlined at build; system fonts only)
├── content/
│   ├── about.md                     /about/
│   ├── privacy.md                   /privacy/  (Google advertising + third-party game ad platforms)
│   ├── contact.md                   /contact/
│   ├── terms.md                     /terms/
│   ├── games/
│   │   ├── _index.md                /games/  (all guides)
│   │   └── sample-game-guide.md     /games/sample-game-guide/  (sample guide, 682 words md)
│   └── categories/
│       ├── category-one/_index.md   /categories/category-one/  → "[Category Name]"
│       └── category-two/_index.md   /categories/category-two/  → "[Sub-category]"
├── data/
│   └── featured_games.toml          empty `games = []` → homepage Featured Games block stays hidden; add entries to turn it on
├── layouts/
│   ├── baseof.html                  base template
│   ├── home.html                    home: hero, category cards, latest guides, guide anatomy + hidden Featured Games slot
│   ├── page.html                    guide layout (if Section == games) + static page layout
│   ├── section.html                 /games/ list
│   ├── taxonomy.html                /categories/ index
│   ├── term.html                    /categories/<term>/ list
│   ├── robots.txt                   robots.txt template (Sitemap → https://ply24.github.io/sitemap.xml)
│   ├── partials/
│   │   ├── head.html                meta, canonical, OG, inline CSS, JSON-LD trigger, ?noga=1 guard (conditional)
│   │   ├── header.html · footer.html
│   │   ├── breadcrumbs.html         visible breadcrumb nav + BreadcrumbList JSON-LD
│   │   ├── schema-article.html      Article JSON-LD (guide pages)
│   │   ├── game-area.html           reserved "Play area" (external link now + embed slot comment)
│   │   ├── toc-mobile.html          mobile-only native <details> "On this page" collapsible TOC (zero JS)
│   │   ├── ad-slot.html             reserved ad container (hidden until enabled)
│   │   ├── guide-card.html · cat-card.html
│   │   └── svg/                     hand-drawn SVGs: logo, hero, controls diagram, guide thumb, category icons
│   ├── shortcodes/
│   │   ├── controls-diagram.html    {{< controls-diagram >}} → figure + inline SVG
│   │   └── related-guides.html      {{< related-guides >}} → 2 placeholder cards (link to categories)
├── static/
│   ├── ads.txt                      EMPTY (0 bytes) — waiting for owner's ad line
│   └── favicon.svg                  hand-drawn 64×64 SVG
├── scripts/
│   ├── verify.py                    86 automated checks on public/ (run: python3 scripts/verify.py)
│   ├── screenshot.cjs               serves public/, captures the 4 review screenshots (Playwright)
│   └── extra-shots.cjs              optional QC shots for other pages
├── review/                          (local only, gitignored)
│   ├── home-desktop-1440.png
│   ├── home-mobile-390.png
│   ├── guide-desktop-1440.png
│   ├── guide-mobile-390.png
│   ├── verification.txt             86/86 checks PASS
│   ├── noga-guard-test.txt          ?noga=1 guard / ad-slot toggle test record
│   └── placeholder-inventory.txt    every placeholder token with file + line
├── public/                          Hugo build output (gitignored)
└── README.md
```

## Pages & URLs

| URL | Template | Notes |
| --- | --- | --- |
| `/` | `home.html` | Site intro, 2 category cards, latest guides, "what every guide includes". No visible Coming-soon placeholder block; a hidden Featured Games section renders only when `data/featured_games.toml` has games with matching guides. |
| `/categories/` | `taxonomy.html` | Category index |
| `/categories/category-one/` | `term.html` | `[Category Name]` |
| `/categories/category-two/` | `term.html` | `[Sub-category]` |
| `/games/` | `section.html` | All guides |
| `/games/sample-game-guide/` | `page.html` | Sample guide — 7 required sections in order |
| `/about/` · `/privacy/` · `/contact/` · `/terms/` | `page.html` | Static pages |
| `/sitemap.xml` · `/robots.txt` · `/ads.txt` · `/favicon.svg` | generated/static | |

Guide URL convention: `/games/<game-slug>-guide/`. **Do not rename a guide URL after it is live.** The sample slug `sample-game-guide` is the template; real guides will use `/games/<real-game-slug>-guide/`.

## Sample guide structure (exact order verified)

1. Game Intro — placeholder notice blockquote + intro (no invented facts)
2. Controls — HTML table + hand-drawn inline SVG keyboard diagram (`Figure 1`)
3. How to Play — numbered steps
4. Stage / Level Tips — bullet tips
5. Common Mistakes — bullet list
6. FAQ — 5 Q&As (requirement: 3–5)
7. Related Guides — 2 placeholder link cards (link to the 2 category pages, no dead links)

Plus the reserved **`#game-area` section** ("Play area") right under the guide header: external button **"Play on Official Site →"** → `https://example.com/developer-page` with `target="_blank" rel="noopener noreferrer nofollow"`, and an HTML comment marking `GAME EMBED SLOT` for the future `<iframe>`.

Word count (required 600–900): markdown body **682**; rendered `.prose` **746** (795 incl. SVG labels); full `<article>` **869** (includes the mobile `<details>` TOC text) — all four measures pass.

## SEO / compliance results (run `python3 scripts/verify.py`)

- **86/86 checks passed** — full log in `review/verification.txt`.
- `public/sitemap.xml`: 10 URLs — home, `/categories/`, both category terms, `/games/`, `/games/sample-game-guide/`, about, privacy, contact, terms.
- `public/robots.txt`: `User-agent: *` / `Allow: /` / `Sitemap: https://ply24.github.io/sitemap.xml`.
- `public/ads.txt`: exists, **0 bytes**.
- Guide page: canonical → `https://ply24.github.io/games/sample-game-guide/`; OG `og:title`, `og:description`, `og:type=article`, `og:url`, `og:site_name` (+ `article:published_time`, `article:modified_time`); `Article` JSON-LD (headline, description, dates, Organization author/publisher, mainEntityOfPage, articleSection, inLanguage); `BreadcrumbList` JSON-LD with 3 items (Home → category → guide) + visible breadcrumb nav; home has `WebSite` JSON-LD; about/privacy/contact/terms, `/games/`, `/categories/` and both category pages all have a visible breadcrumb nav + `BreadcrumbList` JSON-LD.
- **Zero executable scripts**: every `<script>` in `public/` is `type="application/ld+json"` (no `src`, no inline JS). Zero matches for `adsbygoogle`, `googletagmanager`, `googlesyndication`, `google-analytics.com`, `pagead2`, Google Fonts, `@font-face`, external stylesheets, `<iframe>`, `<img>`; the inlined CSS has zero `url()` references.
- All internal links resolve (180 checked); zero horizontal overflow at 320, 360, 390, 768, 1024 and 1440px; zero external network requests when loading home/guide (Playwright request log).
- Placeholder tokens present as expected: `[Category Name]`, `[Sub-category]`, `[Game Name]`, `[Developer Name]`, `[Related Guide Title]`, `[Confirm]`, `https://example.com/developer-page`, `contact@ply24.github.io`.

## Ads & analytics reservation

- `hugo.toml` → `[params] enableAds = false`, `gaMeasurementId = ""`.
- `layouts/partials/ad-slot.html` renders a hidden `<aside class="ad-slot ad-slot--<type>" data-ad-state="reserved" hidden aria-hidden="true">` while ads are off; it is called 3× on a guide page (2× in-article, 1× sidebar).
- CSS minimum heights once enabled (`assets/css/main.css`):
  - mobile `< 768px`: **288px**
  - desktop `≥ 768px` in-article: **280px**
  - desktop `≥ 768px` sidebar: **600px**
- `?noga=1` guard is inside `layouts/partials/head.html` and emitted **only** when `hugo.IsProduction` **and** (`enableAds == true` or `gaMeasurementId != ""`). It checks `location.search`, persists `noga` in `sessionStorage` (`noga=0` clears it), sets `window.__noGa`, and returns before any analytics/ad loader would run. Local/non-production builds never emit it.
- Toggle test results (`review/noga-guard-test.txt`):
  - current config, prod `--minify --gc` build: 0 executable scripts, 0 `noga`, 3 hidden ad slots.
  - `enableAds=true` + `gaMeasurementId="G-TESTONLY"`, `-e production`: 1 inline guard script (`noga`), ad slots active (no `hidden`).
  - same flags, `-e development`: 0 guard script, 0 `noga`.
- Where to put the real ad/GA loaders later: inside the guard script in `layouts/partials/head.html` (after `window.__noGa = false;`, wrapped in a `if (!window.__noGa)` check), and/or inside `ad-slot.html` when `adsOn` is true. (Per the owner's rule: existing ad code is not to be edited once live.)

## Homepage Featured Games (hidden slot)

- `data/featured_games.toml` ships with `games = []`. While empty, `layouts/home.html` outputs **no section** — the homepage has no “Coming soon” / empty placeholder block (kept that way on purpose: an unfinished-looking block hurts AdSense content review and GameDistribution approval).
- After GameDistribution approval, add one inline-table entry per game to `games` in `data/featured_games.toml`: `title`, `slug` (without the `-guide` suffix), `provider`, `blurb`; the guide must exist at `/games/<slug>-guide/`. Entries whose guide page does not exist are skipped, so no broken links.
- The section then renders automatically as static `.game-card` links to `/games/<slug>-guide/` (3-column grid on desktop, 2-column at ≥640px, stacked on mobile; zero JS, no iframes on the homepage). Verified with a temporary sample entry: card rendered to `/games/sample-game-guide/` and `verify.py` stayed 86/86; file restored to `games = []` afterwards.

## Replacing placeholders (before launch)

Global search & replace across `content/` and `layouts/` (full list in `review/placeholder-inventory.txt`):

| Placeholder | Where |
| --- | --- |
| `[Category Name]` | `content/categories/category-one/_index.md`, `content/about.md`, `content/games/sample-game-guide.md`, `layouts/home.html`, `layouts/partials/footer.html`, `layouts/shortcodes/related-guides.html` |
| `[Sub-category]` | `content/categories/category-two/_index.md`, `content/about.md`, `content/games/sample-game-guide.md`, `layouts/shortcodes/related-guides.html` |
| `[Game Name]` | `content/games/sample-game-guide.md`, `layouts/partials/game-area.html`, `content/about.md`/`terms.md` (explanatory) |
| `[Developer Name]` | `content/games/sample-game-guide.md`, `layouts/shortcodes/controls-diagram.html`, `content/about.md` |
| `[Related Guide Title]` | `layouts/shortcodes/related-guides.html` (replace cards with real guide links once available) |
| `[Confirm]` | `content/games/sample-game-guide.md` FAQ answers |
| `https://example.com/developer-page` | `layouts/partials/game-area.html` (one link) |
| `contact@ply24.github.io` | `content/contact.md`, `content/privacy.md`, `content/terms.md` |

Notes:

- Category URL slugs currently follow the placeholder folder names (`category-one`, `category-two`). They can be renamed **before launch** by renaming the folders under `content/categories/` and updating the two links in `layouts/shortcodes/related-guides.html`. After launch, keep category URLs stable.
- Each new guide: copy `content/games/sample-game-guide.md` → `content/games/<game-slug>-guide.md`, replace placeholders with verified facts, set `categories: [...]`. The `game-area` link is currently one shared partial (placeholder URL); when real games arrive, make `playUrl` a front-matter field and pass it to the button.
- `static/ads.txt`: fill when the owner supplies the ad line; keep it as a plain text file at the site root.
- Category page titles/descriptions come from `content/categories/*/_index.md`; the category cards on the home page, `/categories/` and `/games/` are generated from those pages + guide front matter.

### Switching the Play area to an embedded game (after GameDistribution approval)

Only then, in `layouts/partials/game-area.html`, replace the external `<a …>` button with:

```html
<div class="game-embed">
  <iframe src="[APPROVED_EMBED_URL]" title="[Game Name] — play online"
          loading="lazy" allowfullscreen></iframe>
</div>
```

```css
.game-embed { aspect-ratio: 16 / 9; width: 100%; }
.game-embed iframe { width: 100%; height: 100%; border: 0; }
```

Keep the external link with `rel="noopener noreferrer nofollow"` until the embed is approved. Never self-host game files.

## Build & preview

```bash
# Hugo v0.173.0 (extended archive alias downloaded; since v0.170 the extended edition is merged into the standard binary)
/workspace/.local/hugo/bin/hugo --destination public --gc
# or: hugo server -D   (development server)

# preview the built site
python3 -m http.server 8080 -d public
```

Local production build summary: `Pages 12 · Static files 2 · Processed images 0 · Total in ~80 ms`, no warnings. `hugo --minify --gc` was also tested and produces the same pages with zero executable scripts.

## Screenshots (`review/`, local only)

Captured with Playwright Chromium against a temporary localhost server serving `public/`, full-page, `deviceScaleFactor: 1`, zero console errors, zero external requests, `overflowX = 0`:

| File | Viewport | Full-page size |
| --- | --- | --- |
| `review/home-desktop-1440.png` | 1440×900 | 1440×2271 |
| `review/home-mobile-390.png` | 390×844 | 390×3029 (was 4022 before mobile polish) |
| `review/guide-desktop-1440.png` | 1440×900 | 1440×4076 |
| `review/guide-mobile-390.png` | 390×844 | 390×5299 (was 5781 before mobile polish) |

Mobile polish (2026-12-24): guide page has a native `<details>` “On this page” jump menu directly below the article header (hidden ≥1024px), a scrollable `.table-wrap` around the Controls table, 44px breadcrumb/nav tap targets; home page uses tighter section padding, card padding, hero spacing and a 3-column mobile footer link row. Desktop sidebar TOC is `position: sticky; top: 24px;`. Responsive check: `overflowX = 0` on `/` and `/games/sample-game-guide/` at 320, 360, 390, 768, 1024 and 1440px; header nav stays on one line from 320px up.

## Deploy workflow (`.github/workflows/deploy.yml`)

- Trigger: push to `main` + `workflow_dispatch`.
- Steps: `actions/checkout@v4` → `peaceiris/actions-hugo@v3` (Hugo `0.173.0`) → `hugo --minify --gc` (`HUGO_ENVIRONMENT=production`) → `actions/upload-pages-artifact@v3` → `actions/deploy-pages@v4` (job `deploy`, environment `github-pages`).
- Permissions: `contents: read`, `pages: write`, `id-token: write`; concurrency group `pages`.
- Requires repo Pages source = **GitHub Actions** (one-time setting in repo Settings → Pages).
- No CNAME (user site `ply24.github.io`).

## Push gate

Per the owner's rule: **do not push until the owner explicitly says「发」and names the repository, branch, and patch name.** Nothing has been pushed. When approved: `git init -b main`, commit the site (public/ and review/ are gitignored), push to `ply24/ply24.github.io` `main`, then report the commit SHA and whether `https://ply24.github.io/` and `/sitemap.xml` return 200.
