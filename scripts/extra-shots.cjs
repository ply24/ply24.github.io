#!/usr/bin/env node
/* Optional QC screenshots for other pages (not part of the 4 required shots).
   Usage: node scripts/extra-shots.cjs /path/to/outdir */
const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
const OUT = process.argv[2] || path.join(ROOT, "review", "extra");
const PUBLIC_DIR = path.join(ROOT, "public");
const MIME = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".svg": "image/svg+xml", ".webp": "image/webp", ".xml": "application/xml", ".txt": "text/plain" };

const server = http.createServer((req, res) => {
  let p = path.join(PUBLIC_DIR, decodeURIComponent(new URL(req.url, "http://x").pathname));
  if (req.url === "/" || req.url.endsWith("/")) p = path.join(p, "index.html");
  fs.readFile(p, (e, d) => {
    if (e) { res.writeHead(404).end("nf"); return; }
    res.writeHead(200, { "content-type": MIME[path.extname(p)] || "application/octet-stream" });
    res.end(d);
  });
});

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  await new Promise((r) => server.listen(0, "127.0.0.1", r));
  const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({ args: ["--no-sandbox"] });
  const jobs = [
    ["/categories/category-one/", 1440, 900, false, "category-desktop.png"],
    ["/about/", 1440, 900, false, "about-desktop.png"],
    ["/privacy/", 390, 844, true, "privacy-mobile.png"],
    ["/categories/", 390, 844, true, "categories-mobile.png"],
  ];
  for (const [route, width, height, mobile, name] of jobs) {
    const ctx = await browser.newContext({ viewport: { width, height }, isMobile: mobile, hasTouch: mobile, deviceScaleFactor: 1 });
    const page = await ctx.newPage();
    await page.goto(base + route, { waitUntil: "networkidle" });
    const ov = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    await page.screenshot({ path: path.join(OUT, name), fullPage: true });
    console.log(name, "overflowX", ov);
    await ctx.close();
  }
  await browser.close();
  server.close();
})();
