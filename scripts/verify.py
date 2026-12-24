#!/usr/bin/env python3
"""Ply24 review-pack verification (first 4 real guides, 2 real categories).

Runs static checks against the built site in ./public, exercises the GA4
production gate with a throwaway production build, and runs the Playwright
horizontal-overflow sweep across viewports.

Usage: python3 scripts/verify.py [public_dir]
Exit code 0 = every check passed.
"""
from __future__ import annotations

import html as htmlmod
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "public"
BASE = "https://ply24.github.io"
TODAY = "2026-12-24"

GUIDES = {
    "minesweeper-tips-strategy": {
        "title": "Minesweeper Tips & Strategy",
        "category": "minesweeper-deduction",
        "category_title": "Minesweeper & Deduction",
        "genre": "Deduction",
        "diagrams": 2,
        "faq": [
            "Why is this Minesweeper board a 50/50?",
            "Why does Minesweeper say the numbers are wrong after I lose?",
            "How do I flag on a phone without blowing up a mine?",
            "How do I chord on a touchpad or phone?",
        ],
        "game_name": "Minesweeper",
        "play_url": "https://danheskett.com/dist/opensweeper/",
    },
    "google-minesweeper-guide": {
        "title": "How to Play Google Minesweeper",
        "category": "minesweeper-deduction",
        "category_title": "Minesweeper & Deduction",
        "genre": "Deduction",
        "diagrams": 0,
        "faq": [
            "Is Google Minesweeper always guess-free?",
            "Why doesn't long-press flag on my phone?",
            "Why did my first click only open one number?",
            "Can I make a custom board size in Google Minesweeper?",
        ],
        "game_name": "Google Minesweeper",
        "play_url": "https://www.google.com/fbx?fbx=minesweeper",
    },
    "sokoban-rules-strategy": {
        "title": "Sokoban: Rules, How to Play & Solving Strategy",
        "category": "grid-logic-puzzles",
        "category_title": "Grid & Logic Puzzles",
        "genre": "Box-pushing",
        "diagrams": 1,
        "faq": [
            "Why is my box stuck in a corner? Can I pull it out?",
            "How do I know if my Sokoban level is already unsolvable?",
            "What is the difference between moves and pushes?",
            "Why did my character push two spaces on my phone?",
        ],
        "game_name": "Sokoban",
        "play_url": "https://sokobang.obfusk.dev/",
    },
    "pipe-puzzle-guide": {
        "title": "Pipe Puzzle: Rules & How to Solve",
        "category": "grid-logic-puzzles",
        "category_title": "Grid & Logic Puzzles",
        "genre": "Pipe-connection",
        "diagrams": 1,
        "faq": [
            "I connected all the pipes but nothing happened — why?",
            "Can I rotate the source tile, or is it fixed?",
            "Do I have to connect every single pipe?",
            "Why does one tap turn the wrong pipe on my phone?",
        ],
        "game_name": "Pipe Puzzle",
        "play_url": "https://tassaron.com/game/pipe-puzzle",
    },
}

CATEGORIES = {
    "minesweeper-deduction": {
        "title": "Minesweeper & Deduction",
        "guides": ["minesweeper-tips-strategy", "google-minesweeper-guide"],
    },
    "grid-logic-puzzles": {
        "title": "Grid & Logic Puzzles",
        "guides": ["sokoban-rules-strategy", "pipe-puzzle-guide"],
    },
}

PLACEHOLDER_TOKENS = [
    "[Category Name]",
    "[Sub-category]",
    "[Game Name]",
    "[Developer Name]",
    "[Related Guide Title]",
    "[Confirm]",
    "[Placeholder]",
    "[brackets]",
    "sample-game-guide",
    "coming soon",
    "placeholder",
]
PLACEHOLDER_RE = re.compile(
    r"\[(?:Category Name|Sub-category|Game Name|Developer Name|Related Guide Title|Confirm|Placeholder|brackets)\]",
    re.I,
)

results: list[tuple[bool, str, str]] = []


def check(ok: bool, name: str, detail: str = "") -> None:
    results.append((bool(ok), name, detail))


def read(rel: str) -> str:
    return (PUBLIC / rel).read_text(encoding="utf-8", errors="replace")


def strip_comments(html: str) -> str:
    return re.sub(r"<!--.*?-->", "", html, flags=re.S)


def strip_tags(fragment: str) -> str:
    return htmlmod.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def norm(text: str) -> str:
    return " ".join(htmlmod.unescape(strip_tags(text)).split()).strip()


class TextExtractor(HTMLParser):
    def __init__(self, skip_svg: bool = True) -> None:
        super().__init__()
        self.out: list[str] = []
        self.skip = 0
        self.skip_svg = skip_svg

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in ("script", "style") or (self.skip_svg and tag == "svg"):
            self.skip += 1
        if tag in (
            "h1", "h2", "h3", "h4", "p", "li", "td", "th", "tr",
            "figcaption", "blockquote", "div", "br", "section",
        ):
            self.out.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style") or (self.skip_svg and tag == "svg"):
            self.skip -= 1

    def handle_data(self, data: str) -> None:
        if not self.skip:
            self.out.append(data)

    def text(self) -> str:
        return "".join(self.out)


def word_count(fragment: str, skip_svg: bool = True) -> int:
    p = TextExtractor(skip_svg=skip_svg)
    p.feed(fragment)
    return len(p.text().split())


def jsonld_blocks(html: str) -> list[dict]:
    out = []
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        out.append(json.loads(b))
    return out


# ---------- 1. Required pages and files ----------

required_pages = {
    "index.html": "/",
    "about/index.html": "/about/",
    "privacy/index.html": "/privacy/",
    "contact/index.html": "/contact/",
    "terms/index.html": "/terms/",
    "categories/index.html": "/categories/",
    "categories/minesweeper-deduction/index.html": "/categories/minesweeper-deduction/",
    "categories/grid-logic-puzzles/index.html": "/categories/grid-logic-puzzles/",
    "games/index.html": "/games/",
}
for slug in GUIDES:
    required_pages[f"games/{slug}/index.html"] = f"/games/{slug}/"

missing = [rel for rel in required_pages if not (PUBLIC / rel).is_file()]
check(not missing, "Required pages built (4 guides, 2 categories, static pages)",
      f"{len(required_pages) - len(missing)}/{len(required_pages)} present" + (f"; missing: {missing}" if missing else ""))

# sample guide removed from output and source
check(not (PUBLIC / "games/sample-game-guide").exists() and not (PUBLIC / "games/sample-game-guide/index.html").exists(),
      "sample-game-guide removed from public/")
check(not (ROOT / "content/games/sample-game-guide.md").exists(), "sample-game-guide.md removed from content/")
check(not (PUBLIC / "categories/category-one").exists() and not (PUBLIC / "categories/category-two").exists(),
      "old placeholder category-one/category-two removed from public/")
extra_guide_dirs = sorted(
    p.name for p in (PUBLIC / "games").iterdir() if p.is_dir() and p.name not in GUIDES
)
check(not extra_guide_dirs, "Only the 4 real guides exist under /games/", ", ".join(extra_guide_dirs) or "exactly 4")

for name in ("sitemap.xml", "robots.txt", "ads.txt", "favicon.svg"):
    check((PUBLIC / name).is_file(), f"File exists: {name}")

ads_size = (PUBLIC / "ads.txt").stat().st_size if (PUBLIC / "ads.txt").is_file() else -1
check(ads_size == 0, "ads.txt is empty (0 bytes)", f"size={ads_size}")
check((ROOT / "static/ads.txt").is_file() and (ROOT / "static/ads.txt").stat().st_size == 0,
      "static/ads.txt is empty (0 bytes)")

gsc_file = PUBLIC / "googleb403ab28aa8c2b3e.html"
check(
    gsc_file.is_file()
    and gsc_file.read_text(encoding="utf-8") == "google-site-verification: googleb403ab28aa8c2b3e.html",
    "GSC verification file present with exact body",
)
bing_file = PUBLIC / "BingSiteAuth.xml"
bing_ok = False
if bing_file.is_file():
    bing_src = (ROOT / "static/BingSiteAuth.xml").read_bytes()
    bing_ok = bing_file.read_bytes() == bing_src and b"<user>C700C425CF72489967E11AE748672D10</user>" in bing_src
check(bing_ok, "BingSiteAuth.xml present verbatim with exact user token")

home_html = read("index.html")
check(
    '<meta name="google-site-verification" content="JT3ISTNukWC_801HFaZNogREIs-HomT9Vz-UDf4xB4s" />' in home_html,
    "Home has google-site-verification meta tag",
)
check(
    '<meta name="msvalidate.01" content="C700C425CF72489967E11AE748672D10" />' in home_html,
    "Home has msvalidate.01 meta tag",
)
check('<meta name="description" content="Ply24 publishes clear, original guides for browser puzzle games' in home_html
      and "[Category Name]" not in home_html,
      "Home meta description is real (no [Category Name])")

# ---------- 2. Categories ----------

cats_index = read("categories/index.html")
check(cats_index.count('class="cat-card"') == 2, "Category index shows 2 category cards",
      f"cards={cats_index.count('class=\"cat-card\"')}")
check("/categories/minesweeper-deduction/" in cats_index and "/categories/grid-logic-puzzles/" in cats_index,
      "Category index links to both real categories")
check("category-one" not in cats_index and "category-two" not in cats_index, "Category index has no old category links")

for slug, meta in CATEGORIES.items():
    html = read(f"categories/{slug}/index.html")
    h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    h1_text = norm(h1_m.group(1)) if h1_m else ""
    check(h1_text == meta["title"], f"/categories/{slug}/ H1 is '{meta['title']}'", h1_text)
    check('class="breadcrumb"' in html and "BreadcrumbList" in html,
          f"/categories/{slug}/ has breadcrumb nav + JSON-LD")
    cards = html.count('class="guide-card"')
    check(cards == len(meta["guides"]), f"/categories/{slug}/ lists its {len(meta['guides'])} guides", f"cards={cards}")
    for gslug in meta["guides"]:
        check(f'href="/games/{gslug}/"' in html, f"/categories/{slug}/ links guide {gslug}")
    intro_m = re.search(r'<div class="prose category-intro">(.*?)</div>', html, re.S)
    intro_words = word_count(intro_m.group(1)) if intro_m else -1
    check(150 <= intro_words <= 250, f"/categories/{slug}/ has a unique 150–250 word intro", f"{intro_words} words")
    check(html.count('tag--genre') >= len(meta["guides"]) and f"Updated Dec 24, 2026" in html,
          f"/categories/{slug}/ cards show genre tag + updated date")
    check(html.count("tag--genre") >= 2, f"/categories/{slug}/ cards carry genre tags")

# ---------- 3. sitemap.xml + robots.txt ----------

sitemap = read("sitemap.xml")
locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
expected_urls = [
    f"{BASE}/",
    f"{BASE}/categories/",
    f"{BASE}/categories/minesweeper-deduction/",
    f"{BASE}/categories/grid-logic-puzzles/",
    f"{BASE}/games/",
    *[f"{BASE}/games/{s}/" for s in GUIDES],
    f"{BASE}/about/",
    f"{BASE}/privacy/",
    f"{BASE}/contact/",
    f"{BASE}/terms/",
]
missing_urls = [u for u in expected_urls if u not in locs]
check(not missing_urls, "sitemap.xml lists all 12 required URLs",
      f"{len(locs)} URLs; missing: {missing_urls}" if missing_urls else f"{len(locs)} URLs")
check("sample-game-guide" not in sitemap and "category-one" not in sitemap and "category-two" not in sitemap,
      "sitemap.xml has no sample guide or old category URLs")

robots = read("robots.txt")
check("Sitemap: https://ply24.github.io/sitemap.xml" in robots and "User-agent: *" in robots,
      "robots.txt references the sitemap", robots.strip().replace("\n", " | "))

# ---------- 4. Global: placeholders, ads, external requests, GA gate ----------

html_files = sorted(PUBLIC.rglob("*.html"))

hits: dict[str, list[str]] = {t: [] for t in PLACEHOLDER_TOKENS}
for f in [*html_files, PUBLIC / "sitemap.xml", PUBLIC / "robots.txt"]:
    body = f.read_text(encoding="utf-8", errors="replace")
    low = body.lower()
    for tok in PLACEHOLDER_TOKENS:
        if tok.lower() in low:
            hits[tok].append(str(f.relative_to(PUBLIC)))
check(all(not v for v in hits.values()),
      "Zero placeholder tokens anywhere in built output (html + sitemap + robots)",
      "; ".join(f"{k}={len(v)}" for k, v in hits.items() if v) or "0 of " + str(len(PLACEHOLDER_TOKENS)) + " tokens found")
regex_hits = []
for f in [*html_files, PUBLIC / "sitemap.xml"]:
    body = f.read_text(encoding="utf-8", errors="replace")
    for m in PLACEHOLDER_RE.finditer(body):
        regex_hits.append(f"{f.relative_to(PUBLIC)}:{m.group(0)}")
check(not regex_hits, "Zero bracketed placeholder strings ([Category Name], [Confirm], ...)", ", ".join(regex_hits[:8]))

script_tags: list[tuple[str, str]] = []
for f in html_files:
    for m in re.finditer(r"<script\b[^>]*>", f.read_text(encoding="utf-8")):
        script_tags.append((str(f.relative_to(PUBLIC)), m.group(0)))
non_ld = [t for t in script_tags if 'type="application/ld+json"' not in t[1] or "src=" in t[1]]
check(not non_ld, "Zero executable/external <script> tags (JSON-LD only)",
      f"{len(script_tags)} script tags, all application/ld+json" if not non_ld else f"unexpected: {non_ld[:5]}")

forbidden = {
    "adsbygoogle": "AdSense script",
    "googlesyndication": "Google Ads domain",
    "pagead2": "AdSense host",
    "fonts.googleapis": "Google Fonts",
    "fonts.gstatic": "Google Fonts CDN",
    "@font-face": "web font",
    'rel="stylesheet"': "external stylesheet",
    "<iframe": "iframe",
    "googletagmanager": "GTM (must be absent from local build)",
    "google-analytics.com": "GA domain",
    "G-YLS0FQE07X": "GA4 measurement id (must be absent from local build)",
    "gtag(": "gtag loader (must be absent from local build)",
}
for token, label in forbidden.items():
    found = []
    for f in [*html_files, *sorted(PUBLIC.rglob("*.css")), PUBLIC / "robots.txt", PUBLIC / "sitemap.xml"]:
        body = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
        if token.lower() in body.lower():
            found.append(str(f.relative_to(PUBLIC)))
    check(not found, f"Zero occurrences in local build: {label}", ", ".join(found[:5]))

img_tags: list[tuple[str, str]] = []
for f in html_files:
    body = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
    for tag in re.findall(r"<img\b[^>]*>", body):
        img_tags.append((str(f.relative_to(PUBLIC)), tag))
external_imgs = [(rel, t) for rel, t in img_tags if re.search(r'src="(?:https?:)?//', t)]
check(not external_imgs, "Zero external/hotlinked <img> tags (all covers are local WebP)",
      ", ".join(f"{r}: {t[:80]}" for r, t in external_imgs[:4]) or f"{len(img_tags)} local img tags")
missing_imgs: list[str] = []
bad_imgs: list[str] = []
for rel, tag in img_tags:
    m = re.search(r'src="([^"]+)"', tag)
    src = m.group(1) if m else ""
    if not src.startswith("/") or ".." in src:
        bad_imgs.append(f"{rel}:{src}")
        continue
    if not (PUBLIC / src.lstrip("/")).is_file():
        missing_imgs.append(f"{rel} -> {src}")
    if not re.search(r'alt="[^"]*"', tag) or "width=" not in tag or "height=" not in tag:
        bad_imgs.append(f"{rel}:{src} (missing alt/width/height)")
check(not missing_imgs, "Every <img> source resolves to a built local file",
      ", ".join(missing_imgs[:6]) or f"{len(img_tags)} img tags checked")
check(not bad_imgs, "Every <img> uses a root-local src with alt + width/height",
      ", ".join(bad_imgs[:4]) or "ok")
covers = ["/images/games/hexapipes.webp", "/images/games/sokobang.webp", "/images/games/kaboom.webp"]
missing_covers = [c for c in covers if not (PUBLIC / c.lstrip("/")).is_file()]
check(not missing_covers, "3 real gameplay WebP covers exist under /images/games/",
      ", ".join(missing_covers) or "hexapipes.webp, sokobang.webp, kaboom.webp")
home_covers = re.findall(r'class="game-card__img" src="([^"]+)"', home_html)
check(home_covers == covers, "Homepage Featured Games cards use the 3 local gameplay covers",
      ", ".join(home_covers))
guide_covers = re.findall(r'class="guide-card__cover" src="([^"]+)"', read("games/index.html"))
check(len(guide_covers) == 3 and all(c in covers for c in guide_covers),
      "Guide cards reuse the 3 real gameplay covers (Google guide keeps its inline SVG)",
      ", ".join(guide_covers))

first_guide_html = read(f"games/{next(iter(GUIDES))}/index.html")
style_m = re.search(r"<style>(.*?)</style>", first_guide_html, re.S)
css = style_m.group(1) if style_m else ""
check(css and "url(" not in css, "Inlined CSS has zero url() references (no external assets/fonts)", f"css chars={len(css)}")
check("top:84px" in css.replace(" ", ""), "Desktop sticky sidebar uses top: 84px")
check("min-height:288px" in css and "min-height:280px" in css and "min-height:600px" in css,
      "Ad slot min-heights in CSS (mobile 288 / desktop in-article 280 / sidebar 600)")
check("max-width:767px" in css and "min-width:768px" in css, "Ad slot responsive breakpoint 768px")

# ---------- 5. Per-guide checks ----------

all_guides_ok = True
for slug, meta in GUIDES.items():
    html = read(f"games/{slug}/index.html")
    no_comments = strip_comments(html)
    article_m = re.search(r'<article class="guide">(.*?)</article>', html, re.S)
    article = article_m.group(1) if article_m else ""
    prose_m = re.search(r'<div class="prose">(.*?)</div>\s*<aside', html, re.S)
    prose = prose_m.group(1) if prose_m else ""

    # canonical + OG
    can = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    check(can is not None and can.group(1) == f"{BASE}/games/{slug}/", f"[{slug}] canonical URL")
    og = {k: (re.search(rf'<meta property="{k}" content="([^"]*)"', html) or [None, ""])[1]
          for k in ("og:title", "og:description", "og:type", "og:url", "og:site_name")}
    check(all(og.values()) and og["og:type"] == "article", f"[{slug}] Open Graph tags (og:type=article)")

    # h1 / heading clutter
    check(len(re.findall(r"<h1\b", html)) == 1, f"[{slug}] exactly one <h1>")
    check(not re.search(r"<h[4-6]\b", no_comments), f"[{slug}] no <h4>–<h6> clutter")

    # TOC: mobile details directly under title, before game-area
    hdr_end = html.find("</header>")
    toc_pos = html.find('<details class="toc-toggle">')
    ga_pos = html.find('id="game-area"')
    check(hdr_end != -1 and toc_pos > hdr_end and toc_pos < ga_pos,
          f"[{slug}] mobile collapsible <details> TOC sits directly under title (before Play area)")
    check('<nav class="toc"' in html and 'class="guide-layout__side"' in html,
          f"[{slug}] desktop sticky sidebar TOC present")
    check("top:84px" in css.replace(" ", "") and "@media(min-width:1024px)" in css.replace(" ", ""),
          f"[{slug}] sidebar sticky at top: 84px (>=1024px)")

    # JSON-LD
    try:
        ld = jsonld_blocks(html)
        parse_ok = True
    except json.JSONDecodeError as e:
        ld, parse_ok = [], False
        check(False, f"[{slug}] JSON-LD parses", str(e))
    if parse_ok:
        types = [b.get("@type") for b in ld]
        check(all(t in types for t in ("Article", "BreadcrumbList", "VideoGame", "FAQPage")),
              f"[{slug}] JSON-LD has Article + BreadcrumbList + VideoGame + FAQPage", ", ".join(map(str, types)))
        art = next((b for b in ld if b.get("@type") == "Article"), {})
        check(all(art.get(k) for k in ("headline", "description", "datePublished", "dateModified", "author", "publisher", "mainEntityOfPage")),
              f"[{slug}] Article JSON-LD required fields present")
        check(art.get("author", {}).get("@type") == "Organization", f"[{slug}] Article.author is Organization")
        check(art.get("headline") == meta["title"], f"[{slug}] Article.headline matches title", str(art.get("headline")))
        crumb = next((b for b in ld if b.get("@type") == "BreadcrumbList"), {})
        items = crumb.get("itemListElement", [])
        check(len(items) == 3 and items[-1].get("item") == f"{BASE}/games/{slug}/" and items[-2].get("item") == f"{BASE}/categories/{meta['category']}/",
              f"[{slug}] BreadcrumbList has 3 items (Home > category > guide)", f"{len(items)} items")
        vg = next((b for b in ld if b.get("@type") == "VideoGame"), {})
        check(vg.get("gamePlatform") == "Web Browser" and vg.get("applicationCategory") == "Game"
              and vg.get("name") == meta["game_name"],
              f"[{slug}] VideoGame: gamePlatform=Web Browser, applicationCategory=Game, name={meta['game_name']}",
              json.dumps({k: vg.get(k) for k in ("name", "gamePlatform", "applicationCategory")}))
        faq_ld = next((b for b in ld if b.get("@type") == "FAQPage"), {})
        qs = faq_ld.get("mainEntity", [])
        check(len(qs) == 4 and [q.get("name") for q in qs] == meta["faq"] and all(q.get("acceptedAnswer", {}).get("text") for q in qs),
              f"[{slug}] FAQPage JSON-LD has the 4 required questions", str(len(qs)) + " Q&As")

    # visible breadcrumb
    check('<nav class="breadcrumb"' in html and f'href="/categories/{meta["category"]}/"' in html,
          f"[{slug}] visible breadcrumb includes Home > category > guide")

    # Quick reference box first in prose
    check(re.match(r'\s*<aside class="quickref"', prose) is not None,
          f"[{slug}] Quick Reference box is the first element in the prose")
    qr_m = re.search(r'<aside class="quickref"[^>]*>(.*?)</aside>', prose, re.S)
    qr_text = norm(qr_m.group(1)) if qr_m else ""
    check("Quick Reference" in qr_text and len(qr_text.split()) >= 40, f"[{slug}] Quick Reference box has real content")

    # diagrams
    svg_count = prose.count('<svg class="diagram__svg"')
    svg_accessible = len(re.findall(r'<svg class="diagram__svg"[^>]*role="img"[^>]*aria-labelledby="[^"]+"', prose))
    svg_titles = len(re.findall(r"<title id=\"[^\"]+\">", prose))
    check(svg_count == meta["diagrams"] and svg_accessible == svg_count and svg_titles >= svg_count,
          f"[{slug}] {meta['diagrams']} inline SVG diagram(s), role=\"img\" + <title>",
          f"svgs={svg_count} role_img={svg_accessible} titles={svg_titles}")
    if meta["diagrams"] > 0:
        check('class="diagram"' in prose and "<figcaption>" in prose, f"[{slug}] diagram figure + figcaption present")

    # game facts table
    facts_m = re.search(r'<table class="facts-table">(.*?)</table>', prose, re.S)
    facts = facts_m.group(1) if facts_m else ""
    check(bool(facts), f"[{slug}] Game facts table present")
    for label in ("Genre", "Platform", "Developer / licence", "Controls", "Official play link", "Checked"):
        check(f">{label}<" in facts, f"[{slug}] Facts table row: {label}")
    play_m = re.search(r'<a href="([^"]+)" target="_blank" rel="noopener">([^<]+)</a>', facts)
    check(play_m is not None and play_m.group(1) == meta["play_url"],
          f"[{slug}] Official play link has rel=noopener and correct URL", play_m.group(1) if play_m else "missing")
    check(f"{TODAY}" in facts, f"[{slug}] Facts table checked date is {TODAY}")

    # game-area
    ga = re.search(r'<section id="game-area".*?</section>', no_comments, re.S)
    ga_html = ga.group(0) if ga else ""
    check(bool(ga_html) and 'target="_blank"' in ga_html and 'rel="noopener"' in ga_html
          and f'href="{meta["play_url"]}"' in ga_html,
          f"[{slug}] Play area external link uses the official URL with rel=noopener")
    check("GAME EMBED SLOT" in html and "<iframe" not in no_comments.lower(),
          f"[{slug}] No iframe; future embed slot comment intact")

    # ad slots
    ad_slots = re.findall(r'<aside class="ad-slot ad-slot--([a-z]+)"[^>]*data-ad-slot="([a-z]+)"[^>]*>', html)
    hidden_slots = re.findall(r'<aside class="ad-slot ad-slot--([a-z]+)"[^>]*\bhidden\b', html)
    check(len(ad_slots) == 3 and len(hidden_slots) == 3, f"[{slug}] 3 reserved ad slots, all hidden",
          f"slots={len(ad_slots)} hidden={len(hidden_slots)}")

    # FAQ visible = JSON-LD verbatim
    faq_q = meta["faq"]
    faq_h = prose.find(">FAQ</h2>")
    rel_h = prose.find(">Related Guides</h2>")
    faq_block = prose[faq_h:rel_h] if faq_h != -1 and rel_h != -1 else ""
    vis_faq = re.findall(r"<h3[^>]*>(.*?)</h3>\s*<p>(.*?)</p>", faq_block, re.S)
    vis_q = [norm(q) for q, _ in vis_faq]
    check(vis_q == faq_q, f"[{slug}] visible FAQ has the 4 required questions", " | ".join(vis_q))
    check(len(vis_faq) == 4, f"[{slug}] FAQ has 4 Q&As", f"{len(vis_faq)}")
    if parse_ok:
        faq_ld = next((b for b in ld if b.get("@type") == "FAQPage"), {})
        qs = faq_ld.get("mainEntity", [])
        match = len(vis_faq) == len(qs) and all(
            norm(v[0]) == norm(q.get("name", "")) and norm(v[1]) == norm(q.get("acceptedAnswer", {}).get("text", ""))
            for v, q in zip(vis_faq, qs)
        )
        check(match, f"[{slug}] visible FAQ Q&As match FAQPage JSON-LD verbatim")

    # related guides: 3 cards to the other guides
    rel_part = prose[rel_h:] if rel_h != -1 else ""
    rel_cards = re.findall(r'<a class="related-card" href="(/games/[^/]+/)"', rel_part)
    other_expected = sorted(f"/games/{g}/" for g in GUIDES if g != slug)
    check(sorted(rel_cards) == other_expected, f"[{slug}] Related Guides links the other 3 guides",
          ", ".join(rel_cards))

    # internal links inside article 6-12
    internal = re.findall(r'href="(/[^"#?]*)"', article)
    check(6 <= len(internal) <= 12, f"[{slug}] 6–12 internal links in the article", f"{len(internal)} links")
    for other in GUIDES:
        if other != slug:
            check(f"/games/{other}/" in article, f"[{slug}] cross-links to {other}")

    # word count
    wc = word_count(prose)
    check(800 <= wc <= 1100, f"[{slug}] word count 800–1,100 (rendered prose, excl. SVG)", f"{wc} words")

    if not (800 <= wc <= 1100 and vis_q == faq_q and svg_count == meta["diagrams"]):
        all_guides_ok = False

check(all_guides_ok, "All 4 guides pass content invariants")

# Required content specifics
g1 = read("games/minesweeper-tips-strategy/index.html")
check("1-2-1" in g1 and "1-2-2-1" in g1 and "50/50" in g1, "[minesweeper-tips] covers 1-2-1, 1-2-2-1 and the 50/50 question")
g2 = read("games/google-minesweeper-guide/index.html")
for term in ("10 × 8", "18 × 14", "24 × 20", "6 × 12", "10 × 21", "13 × 28", "shovel", "no-guess"):
    check(term in g2, f"[google-minesweeper] covers '{term}'")
check("double-tap" in g2, "[google-minesweeper] explains that double-tap chording is outdated")
g3 = read("games/sokoban-rules-strategy/index.html")
for term in ("Corner trap", "Frozen wall edge", "2×2 box block", "Moves vs Pushes", "Sokobang", "AGPL"):
    check(term in g3, f"[sokoban] covers '{term}'")
g4 = read("games/pipe-puzzle-guide/index.html")
for term in ("Single-network", "Pipe Mania", "loose end", "clockwise", "tassaron", "MIT"):
    check(term in g4, f"[pipe-puzzle] covers '{term}'")

# ---------- 6. Internal links resolve ----------

broken: list[str] = []
checked = 0
for f in html_files:
    rel = f.relative_to(PUBLIC)
    body = strip_comments(f.read_text(encoding="utf-8"))
    for href in re.findall(r'href="(/[^"#?]*)"', body):
        checked += 1
        target = href.lstrip("/")
        candidates = [PUBLIC / target / "index.html", PUBLIC / target]
        if not any(c.is_file() for c in candidates):
            broken.append(f"{rel} -> {href}")
check(not broken, "All internal links resolve to built files", f"{checked} links checked" + (f"; broken: {broken[:8]}" if broken else ""))

# external links (target blank rel noopener) sanity
ext_links = []
for f in html_files:
    body = strip_comments(f.read_text(encoding="utf-8"))
    for m in re.finditer(r'<a\b[^>]*href="(https?://[^"]+)"[^>]*>', body):
        tag = m.group(0)
        if "target=\"_blank\"" in tag and "noopener" not in tag:
            ext_links.append(f"{f.relative_to(PUBLIC)} -> {m.group(1)}")
check(not ext_links, "Every external _blank link has rel=noopener", "; ".join(ext_links[:5]))

# ---------- 7. Config + GA4 production gate ----------

toml = (ROOT / "hugo.toml").read_text(encoding="utf-8")
check("enableAds = false" in toml, "hugo.toml: enableAds = false")
check('gaMeasurementId = "G-YLS0FQE07X"' in toml, 'hugo.toml: gaMeasurementId = "G-YLS0FQE07X"')
head = (ROOT / "layouts/partials/head.html").read_text(encoding="utf-8")
check("noga" in head and "hugo.IsProduction" in head and "sessionStorage" in head, "noga=1 guard implemented in head partial (conditional)")
check('os.Getenv "HUGO_ENVIRONMENT"' in head and "!window.__noGa" in head,
      "GA4 loader requires HUGO_ENVIRONMENT=production + hugo.IsProduction and checks window.__noGa")


def find_bin(name: str, env: str, fallback: str) -> str | None:
    p = os.environ.get(env) or shutil.which(name)
    if p:
        return p
    return fallback if Path(fallback).is_file() else None


hugo_bin = find_bin("hugo", "HUGO_BIN", "/workspace/.local/hugo/bin/hugo")
if hugo_bin:
    for label, env_extra, args, expect_ga in (
        ("default", {}, [], False),
        ("production", {"HUGO_ENVIRONMENT": "production"}, ["-e", "production"], True),
    ):
        with tempfile.TemporaryDirectory(prefix="ply24-verify-") as tmp:
            env = dict(os.environ)
            env.pop("HUGO_ENVIRONMENT", None)
            env.update(env_extra)
            proc = subprocess.run(
                [hugo_bin, "--destination", tmp, "--gc", "--quiet", *args],
                cwd=ROOT, env=env, capture_output=True, text=True, timeout=120,
            )
            ok_build = proc.returncode == 0
            check(ok_build, f"Hugo {label} build succeeds", proc.stderr.strip()[:200] if not ok_build else "ok")
            if ok_build:
                pages = sorted(p for p in Path(tmp).rglob("*.html") if p.name == "index.html")
                ga_pages = []
                missing_ga = []
                ad_pages = []
                for p in pages:
                    body = p.read_text(encoding="utf-8", errors="replace")
                    has_ga = "G-YLS0FQE07X" in body and "googletagmanager.com/gtag/js" in body and "window.__noGa" in body
                    if has_ga:
                        ga_pages.append(p)
                    else:
                        missing_ga.append(str(p.relative_to(tmp)))
                    if "adsbygoogle" in body or "pagead2" in body:
                        ad_pages.append(str(p.relative_to(tmp)))
                if expect_ga:
                    check(len(ga_pages) == len(pages) and len(pages) >= 12,
                          "Production build wires GA4 (G-YLS0FQE07X + gtag + __noGa guard) on every HTML page",
                          f"{len(ga_pages)}/{len(pages)} pages; missing: {missing_ga[:5]}")
                else:
                    check(not ga_pages, "Default Hugo build emits zero GA on every page",
                          f"{len(ga_pages)}/{len(pages)} pages with GA")
                check(not ad_pages, f"{label.capitalize()} build stays ad-script free (enableAds=false)", ", ".join(ad_pages[:5]))
else:
    check(False, "Hugo binary found for GA gate test", "set HUGO_BIN or install hugo")

# ---------- 8. Horizontal overflow sweep (Playwright) ----------

node_bin = os.environ.get("NODE_BIN") or shutil.which("node") or ("/workspace/.local/node/bin/node" if Path("/workspace/.local/node/bin/node").is_file() else None)
overflow_script = ROOT / "scripts/check-overflow.cjs"
if node_bin and overflow_script.is_file():
    env = dict(os.environ)
    env["PATH"] = str(Path(node_bin).parent) + os.pathsep + env.get("PATH", "")
    env.setdefault("NODE_PATH", "/workspace/subricx.github.io/node_modules")
    env.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/workspace/.cache/ms-playwright")
    env.setdefault("LD_LIBRARY_PATH", "/workspace/.local/pwlibs/usr/lib/x86_64-linux-gnu")
    try:
        proc = subprocess.run([node_bin, str(overflow_script)], cwd=ROOT, env=env,
                              capture_output=True, text=True, timeout=240)
        if proc.returncode != 0:
            check(False, "Playwright overflow sweep runs", (proc.stderr or proc.stdout).strip()[:300])
        else:
            rows = json.loads(proc.stdout.strip().splitlines()[-1])
            widths = sorted({r["width"] for r in rows})
            routes = sorted({r["route"] for r in rows})
            bad = [r for r in rows if r["overflowX"] > 0]
            ext = sum(r["externalRequests"] for r in rows)
            check(not bad and len(rows) >= 70,
                  "Zero horizontal overflow across all pages and viewports",
                  f"{len(rows)} page×viewport combos, widths={widths}, routes={len(routes)}, max overflow={max((r['overflowX'] for r in rows), default=-1)}")
            check(ext == 0, "Zero external network requests during browser sweep", f"external requests={ext}")
    except Exception as e:  # noqa: BLE001
        check(False, "Playwright overflow sweep runs", f"{type(e).__name__}: {e}")
else:
    check(False, "Playwright overflow sweep available", "node or scripts/check-overflow.cjs not found")

# ---------- report ----------

passed = sum(1 for ok, _, _ in results if ok)
failed = len(results) - passed
print(f"Ply24 verification — {PUBLIC}")
print(f"Hugo build: {len(html_files)} HTML pages checked")
print(f"RESULT: {passed}/{len(results)} checks passed, {failed} failed\n")
for ok, name, detail in results:
    mark = "PASS" if ok else "FAIL"
    line = f"[{mark}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
sys.exit(0 if failed == 0 else 1)
