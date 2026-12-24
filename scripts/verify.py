#!/usr/bin/env python3
"""Ply24 review-pack verification.

Runs static checks against the built site in ./public and prints a report.
Usage: python3 scripts/verify.py [public_dir]
Exit code 0 = every check passed.
"""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "public"
BASE = "https://ply24.github.io"
GUIDE = "games/sample-game-guide/index.html"

results: list[tuple[bool, str, str]] = []


def check(ok: bool, name: str, detail: str = "") -> None:
    results.append((bool(ok), name, detail))


def read(rel: str) -> str:
    return (PUBLIC / rel).read_text(encoding="utf-8", errors="replace")


def strip_comments(html: str) -> str:
    return re.sub(r"<!--.*?-->", "", html, flags=re.S)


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


# ---------- 1. Required pages and files ----------

required_pages = {
    "index.html": "home",
    "about/index.html": "/about/",
    "privacy/index.html": "/privacy/",
    "contact/index.html": "/contact/",
    "terms/index.html": "/terms/",
    "categories/index.html": "/categories/",
    "categories/category-one/index.html": "/categories/category-one/",
    "categories/category-two/index.html": "/categories/category-two/",
    "games/index.html": "/games/",
    GUIDE: "/games/sample-game-guide/",
}
missing = [rel for rel in required_pages if not (PUBLIC / rel).is_file()]
check(not missing, "Required pages built", f"{len(required_pages) - len(missing)}/{len(required_pages)} present" + (f"; missing: {missing}" if missing else ""))

for name in ("sitemap.xml", "robots.txt", "ads.txt", "favicon.svg"):
    check((PUBLIC / name).is_file(), f"File exists: {name}")

ads_size = (PUBLIC / "ads.txt").stat().st_size if (PUBLIC / "ads.txt").is_file() else -1
check(ads_size == 0, "ads.txt is empty (0 bytes)", f"size={ads_size}")

# Search-engine verification files (copied verbatim from static/)
gsc_file = PUBLIC / "googleb403ab28aa8c2b3e.html"
check(
    gsc_file.is_file()
    and gsc_file.read_text(encoding="utf-8") == "google-site-verification: googleb403ab28aa8c2b3e.html",
    "GSC verification file present with exact body",
    gsc_file.read_text(encoding="utf-8") if gsc_file.is_file() else "missing",
)
bing_file = PUBLIC / "BingSiteAuth.xml"
bing_ok = False
if bing_file.is_file():
    bing_src = (ROOT / "static/BingSiteAuth.xml").read_bytes()
    bing_ok = (
        bing_file.read_bytes() == bing_src
        and b"<user>C700C425CF72489967E11AE748672D10</user>" in bing_src
    )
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

# ---------- 1b. Category pages and static pages ----------

for idx, (slug, title) in enumerate((("category-one", "[Category Name]"), ("category-two", "[Sub-category]")), start=1):
    html = read(f"categories/{slug}/index.html")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    h1_text = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else ""
    check(h1_text == title, f"Category page /categories/{slug}/ has correct H1", h1_text)
    check("/games/sample-game-guide/" in html and 'class="guide-card"' in html, f"Category page /categories/{slug}/ lists the sample guide")
    check('class="breadcrumb"' in html and "BreadcrumbList" in html, f"Category page /categories/{slug}/ has breadcrumb nav + JSON-LD")

cats_index = read("categories/index.html")
check(cats_index.count('class="cat-card"') == 2, "Category index /categories/ shows 2 category cards", f"cards={cats_index.count('class=\"cat-card\"')}")
check("/categories/category-one/" in cats_index and "/categories/category-two/" in cats_index, "Category index links to both category pages")
check('class="guide-card"' in read("games/index.html"), "Guides index /games/ lists the sample guide")

for slug, title in (("about", "About Ply24"), ("privacy", "Privacy Policy"), ("contact", "Contact"), ("terms", "Terms of Use")):
    html = read(f"{slug}/index.html")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    h1_text = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else ""
    check(h1_text == title, f"Static page /{slug}/ has H1 '{title}'", h1_text)
    check('class="breadcrumb"' in html and "BreadcrumbList" in html, f"Static page /{slug}/ has breadcrumb nav + JSON-LD")

pex = TextExtractor(skip_svg=True)
pex.feed(read("privacy/index.html"))
privacy_text = " ".join(pex.text().split())
check("Google advertising" in privacy_text and "Google AdSense" in privacy_text, "Privacy page names future Google advertising (AdSense)")
check("third-party game advertising platforms" in privacy_text and "GameDistribution" in privacy_text, "Privacy page names third-party game advertising platforms")
check("cookies" in privacy_text.lower() and "opt out" in privacy_text.lower(), "Privacy page covers cookies and opt-out")
check("noga=1" in privacy_text, "Privacy page explains the ?noga=1 opt-out")

# ---------- 2. sitemap.xml ----------

sitemap = read("sitemap.xml")
locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
expected_urls = [
    f"{BASE}/",
    f"{BASE}/categories/",
    f"{BASE}/categories/category-one/",
    f"{BASE}/categories/category-two/",
    f"{BASE}/games/sample-game-guide/",
    f"{BASE}/about/",
    f"{BASE}/privacy/",
    f"{BASE}/contact/",
    f"{BASE}/terms/",
]
missing_urls = [u for u in expected_urls if u not in locs]
check(not missing_urls, "sitemap.xml lists required URLs", f"{len(locs)} URLs; missing: {missing_urls}" if missing_urls else f"{len(locs)} URLs: " + ", ".join(locs))

# ---------- 3. robots.txt ----------

robots = read("robots.txt")
check(
    "Sitemap: https://ply24.github.io/sitemap.xml" in robots and "User-agent: *" in robots,
    "robots.txt references the sitemap",
    robots.strip().replace("\n", " | "),
)

# ---------- 4. Global: no ad scripts, no external fonts, no iframes, no <img> ----------

html_files = sorted(PUBLIC.rglob("*.html"))
script_tags: list[tuple[str, str]] = []
for f in html_files:
    for m in re.finditer(r"<script\b[^>]*>", f.read_text(encoding="utf-8")):
        script_tags.append((str(f.relative_to(PUBLIC)), m.group(0)))
non_ld = [t for t in script_tags if 'type="application/ld+json"' not in t[1] or "src=" in t[1]]
check(not non_ld, "Zero executable/external <script> tags (JSON-LD only)", f"{len(script_tags)} script tags, all application/ld+json" if not non_ld else f"unexpected: {non_ld[:5]}")

forbidden = {
    "adsbygoogle": "AdSense script",
    "googletagmanager": "GTM",
    "googlesyndication": "Google Ads domain",
    "google-analytics.com": "GA domain",
    "pagead2": "AdSense host",
    "fonts.googleapis": "Google Fonts",
    "fonts.gstatic": "Google Fonts CDN",
    "@font-face": "web font",
    'rel="stylesheet"': "external stylesheet",
    "<iframe": "iframe",
}
for token, label in forbidden.items():
    hits = []
    for f in [*html_files, *sorted(PUBLIC.rglob("*.css"))]:
        body = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
        if token.lower() in body.lower():
            hits.append(str(f.relative_to(PUBLIC)))
    check(not hits, f"Zero occurrences: {label} ({token})", ", ".join(hits[:5]))

img_tags = []
for f in html_files:
    body = strip_comments(f.read_text(encoding="utf-8", errors="replace"))
    img_tags.extend(re.findall(r"<img\b[^>]*>", body))
check(not img_tags, "Zero <img> tags (all visuals are hand-drawn inline SVG)", f"{len(img_tags)} img tags")

# CSS specifics
css_html = read(GUIDE)
style = re.search(r"<style>(.*?)</style>", css_html, re.S)
css = style.group(1) if style else ""
check(css and "url(" not in css, "Inlined CSS has zero url() references (no external assets/fonts)", f"css chars={len(css)}")

# ---------- 5. Guide page: SEO / structured data ----------

guide = read(GUIDE)
guide_no_comments = strip_comments(guide)

canonical = re.search(r'<link rel="canonical" href="([^"]+)">', guide)
check(canonical and canonical.group(1) == f"{BASE}/games/sample-game-guide/", "Canonical link on guide", canonical.group(1) if canonical else "missing")

for og in ("og:title", "og:description", "og:type", "og:url", "og:site_name"):
    m = re.search(rf'<meta property="{og}" content="([^"]*)"', guide)
    check(bool(m and m.group(1)), f"Open Graph: {og}", m.group(1)[:80] if m else "missing")
m_type = re.search(r'<meta property="og:type" content="([^"]*)"', guide)
check(m_type and m_type.group(1) == "article", "og:type = article on guide")

jsonld_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', guide, re.S)
parsed = []
for b in jsonld_blocks:
    try:
        parsed.append(json.loads(b))
    except json.JSONDecodeError as e:
        check(False, "JSON-LD parses", str(e))
types = [p.get("@type") for p in parsed]
article = next((p for p in parsed if p.get("@type") == "Article"), None)
crumb_ld = next((p for p in parsed if p.get("@type") == "BreadcrumbList"), None)
check(article is not None, "Article JSON-LD present", json.dumps(article)[:220] if article else "missing")
if article:
    for key in ("headline", "description", "datePublished", "dateModified", "author", "publisher", "mainEntityOfPage"):
        check(bool(article.get(key)), f"Article.{key} present", str(article.get(key))[:80])
    check(article.get("author", {}).get("@type") == "Organization", "Article.author is Organization")
check(crumb_ld is not None and len(crumb_ld.get("itemListElement", [])) == 3, "BreadcrumbList JSON-LD present (3 items)", json.dumps(crumb_ld)[:220] if crumb_ld else "missing")
check('class="breadcrumb"' in guide and "<nav class=\"breadcrumb\"" in guide, "Visible breadcrumb nav on guide")

# ---------- 6. Guide page: required sections ----------

prose_match = re.search(r'<div class="prose">(.*?)</div>\s*<aside', guide, re.S)
check(prose_match is not None, "Guide prose container located")
prose = prose_match.group(1) if prose_match else ""

h2s = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<h2[^>]*>(.*?)</h2>", prose, re.S)]
expected_h2 = ["Game Intro", "Controls", "How to Play", "Stage / Level Tips", "Common Mistakes", "FAQ", "Related Guides"]
check(h2s == expected_h2, "Guide sections in required order", " > ".join(h2s))

faq_part = prose.split("<h2", 2)[-1] if "FAQ" in h2s else ""
faq_block = prose[i:j] if (i := prose.find(">FAQ<")) >= 0 and (j := prose.find(">Related Guides<")) >= 0 else ""
faq_qs = re.findall(r"<h3[^>]*>(.*?)</h3>", faq_block, re.S)
check(3 <= len(faq_qs) <= 5, "FAQ has 3–5 Q&As", f"{len(faq_qs)} questions: " + " | ".join(re.sub(r"<[^>]+>", "", q) for q in faq_qs))

check("<table>" in prose or "<table" in prose, "Controls HTML table present")
check('class="diagram__svg"' in prose, "Hand-crafted SVG controls diagram present")
check('class="diagram"' in prose and "<figcaption>" in prose, "Diagram figure + caption present")

# game area
ga = re.search(r'<section id="game-area".*?</section>', guide_no_comments, re.S)
check(ga is not None, "Reserved game-area section present")
if ga:
    ga_html = ga.group(0)
    check("https://example.com/developer-page" in ga_html, "Game area uses placeholder official URL")
    rel_ok = re.search(r'<a[^>]*rel="noopener noreferrer nofollow"', ga_html) is not None
    check(rel_ok, "Game area link has rel=noopener noreferrer nofollow")
    check("Play on Official Site" in ga_html, "Game area button label")
    check('href="https://example.com/developer-page"' in ga_html and "target=\"_blank\"" in ga_html, "Game area link opens in new tab")
check("<iframe" not in guide_no_comments.lower(), "No iframe embedded on guide")
check("GAME EMBED SLOT" in guide, "HTML comment marks where the future iframe goes")

# ad slots
ad_slots = re.findall(r'<aside class="ad-slot ad-slot--([a-z]+)"[^>]*data-ad-slot="([a-z]+)"[^>]*>', guide)
hidden_slots = re.findall(r'<aside class="ad-slot ad-slot--([a-z]+)"[^>]*\bhidden\b', guide)
check(len(ad_slots) >= 3, "Reserved ad slots rendered on guide (in-article + sidebar)", f"{len(ad_slots)} slots: {[s[0] for s in ad_slots]}")
check(len(hidden_slots) == len(ad_slots) and len(hidden_slots) > 0, "All ad slots hidden while enableAds=false", f"hidden={len(hidden_slots)}/{len(ad_slots)}")
check("min-height:288px" in css and "min-height:280px" in css and "min-height:600px" in css, "Ad slot min-heights in CSS (mobile 288 / desktop in-article 280 / sidebar 600)")
check("max-width:767px" in css and "min-width:768px" in css, "Ad slot responsive breakpoint 768px")

# ---------- 7. Word count ----------

md = (ROOT / "content/games/sample-game-guide.md").read_text(encoding="utf-8")
md_body = md.split("---", 2)[2]
md_body = re.sub(r"\{\{<.*?>\}\}", "", md_body)
md_body = re.sub(r"^>|\*\*|`|\|", "", md_body, flags=re.M)
md_body = re.sub(r"^#+\s*", "", md_body, flags=re.M)
md_words = len(md_body.split())
prose_words = word_count(prose, skip_svg=True)
prose_words_svg = word_count(prose, skip_svg=False)
article_match = re.search(r'<article class="guide">(.*?)</article>', guide, re.S)
article_words = word_count(article_match.group(1), skip_svg=True) if article_match else -1
for label, n in (
    ("markdown body", md_words),
    ("rendered prose (excl. SVG)", prose_words),
    ("rendered prose (incl. SVG labels)", prose_words_svg),
    ("full <article> (excl. SVG)", article_words),
):
    check(600 <= n <= 900, f"Word count 600–900: {label}", f"{n} words")

# ---------- 8. Internal links ----------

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

# ---------- 9. Placeholder inventory ----------

tokens = ["[Category Name]", "[Sub-category]", "[Game Name]", "[Developer Name]", "[Related Guide Title]", "[Confirm]", "https://example.com/developer-page", "contact@ply24.github.io"]
inv = {}
for tok in tokens:
    inv[tok] = sum(
        f.read_text(encoding="utf-8").count(tok)
        for f in [*html_files, *sorted(PUBLIC.rglob("*.txt"))]
    )
check(all(v > 0 for v in inv.values()), "Placeholder tokens present in built output", "; ".join(f"{k}={v}" for k, v in inv.items()))

# ---------- 10. Static compliance checks (config/noga) ----------

toml = (ROOT / "hugo.toml").read_text(encoding="utf-8")
check("enableAds = false" in toml, "hugo.toml: enableAds = false")
check('gaMeasurementId = "G-YLS0FQE07X"' in toml, 'hugo.toml: gaMeasurementId = "G-YLS0FQE07X"')
head = (ROOT / "layouts/partials/head.html").read_text(encoding="utf-8")
check("noga" in head and "hugo.IsProduction" in head and "sessionStorage" in head, "noga=1 guard implemented in head partial (conditional)")
check(
    'os.Getenv "HUGO_ENVIRONMENT"' in head and "!window.__noGa" in head and "G-YLS0FQE07X" not in (PUBLIC / "index.html").read_text(encoding="utf-8"),
    "GA4 loader is production-gated and absent from the local build",
)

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
