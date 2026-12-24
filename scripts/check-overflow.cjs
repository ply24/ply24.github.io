#!/usr/bin/env node
/*
 * Horizontal-overflow sweep for every built page across viewports.
 * Prints one JSON array on stdout: [{route,width,overflowX,...}]
 * Usage: node scripts/check-overflow.cjs
 */
const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
const PUBLIC_DIR = path.join(ROOT, "public");
const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".svg": "image/svg+xml",
  ".xml": "application/xml; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".png": "image/png",
  ".webp": "image/webp",
  ".ico": "image/x-icon",
};

const ROUTES = [
  "/",
  "/games/",
  "/categories/",
  "/categories/minesweeper-deduction/",
  "/categories/grid-logic-puzzles/",
  "/games/minesweeper-tips-strategy/",
  "/games/google-minesweeper-guide/",
  "/games/sokoban-rules-strategy/",
  "/games/pipe-puzzle-guide/",
  "/about/",
  "/contact/",
  "/privacy/",
  "/terms/",
];
const WIDTHS = [320, 360, 390, 768, 1024, 1440];

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
      let filePath = path.join(PUBLIC_DIR, urlPath);
      if (urlPath.endsWith("/")) filePath = path.join(filePath, "index.html");
      fs.readFile(filePath, (err, data) => {
        if (err) {
          res.writeHead(404, { "content-type": "text/plain" }).end("not found");
          return;
        }
        res.writeHead(200, { "content-type": MIME[path.extname(filePath)] || "application/octet-stream" });
        res.end(data);
      });
    });
    server.listen(0, "127.0.0.1", () => resolve(server));
  });
}

(async () => {
  const server = await startServer();
  const base = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({ args: ["--no-sandbox"] });
  const results = [];
  try {
    for (const width of WIDTHS) {
      const mobile = width < 768;
      const context = await browser.newContext({
        viewport: { width, height: 900 },
        isMobile: mobile,
        hasTouch: mobile,
        deviceScaleFactor: 1,
      });
      const page = await context.newPage();
      const external = [];
      page.on("request", (r) => {
        const u = new URL(r.url());
        if (u.hostname !== "127.0.0.1") external.push(r.url());
      });
      for (const route of ROUTES) {
        await page.goto(base + route, { waitUntil: "networkidle" });
        const m = await page.evaluate(() => ({
          scrollWidth: document.documentElement.scrollWidth,
          innerWidth: window.innerWidth,
        }));
        results.push({
          route,
          width,
          overflowX: m.scrollWidth - m.innerWidth,
          externalRequests: external.length,
        });
      }
      await context.close();
    }
  } finally {
    await browser.close();
    server.close();
  }
  console.log(JSON.stringify(results));
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
