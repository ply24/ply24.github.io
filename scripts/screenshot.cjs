#!/usr/bin/env node
/*
 * Local preview screenshots for the Ply24 review pack.
 *
 * Serves ./public on a random localhost port, opens it with Playwright
 * Chromium, and writes four full-page captures into ./review/.
 *
 * Run from the repo root:
 *   NODE_PATH=/path/to/node_modules node scripts/screenshot.cjs
 */
const http = require("http");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
const PUBLIC_DIR = path.join(ROOT, "public");
const REVIEW_DIR = path.join(ROOT, "review");

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
  ".xml": "application/xml; charset=utf-8",
  ".txt": "text/plain; charset=utf-8",
  ".png": "image/png",
  ".ico": "image/x-icon",
  ".json": "application/json",
};

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
      let filePath = path.join(PUBLIC_DIR, urlPath);
      if (urlPath.endsWith("/")) filePath = path.join(filePath, "index.html");
      if (!filePath.startsWith(PUBLIC_DIR)) {
        res.writeHead(403).end("forbidden");
        return;
      }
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

async function capture(browser, baseUrl, opts) {
  const { route, width, height, mobile, out } = opts;
  const context = await browser.newContext({
    viewport: { width, height },
    deviceScaleFactor: 1,
    isMobile: mobile,
    hasTouch: mobile,
    locale: "en-US",
  });
  const page = await context.newPage();
  const problems = [];
  const external = [];
  page.on("pageerror", (e) => problems.push(`pageerror: ${e.message}`));
  page.on("console", (m) => {
    if (m.type() === "error") problems.push(`console: ${m.text()}`);
  });
  page.on("request", (r) => {
    const u = new URL(r.url());
    if (u.hostname !== "127.0.0.1") external.push(r.url());
  });
  await page.goto(baseUrl + route, { waitUntil: "networkidle" });
  await page.emulateMedia({ reducedMotion: "reduce" });
  const metrics = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
    scrollHeight: document.documentElement.scrollHeight,
    title: document.title,
  }));
  await page.screenshot({ path: out, fullPage: true });
  await context.close();
  return {
    route,
    out: path.relative(ROOT, out),
    viewport: `${width}x${height}`,
    fullPage: `${metrics.scrollWidth}x${metrics.scrollHeight}`,
    overflowX: metrics.scrollWidth - metrics.innerWidth,
    externalRequests: external,
    problems,
    title: metrics.title,
  };
}

(async () => {
  fs.mkdirSync(REVIEW_DIR, { recursive: true });
  const server = await startServer();
  const port = server.address().port;
  const baseUrl = `http://127.0.0.1:${port}`;
  const browser = await chromium.launch({ args: ["--no-sandbox"] });
  const jobs = [
    { route: "/", width: 1440, height: 900, mobile: false, out: path.join(REVIEW_DIR, "home-desktop-1440.png") },
    { route: "/", width: 390, height: 844, mobile: true, out: path.join(REVIEW_DIR, "home-mobile-390.png") },
    { route: "/games/sample-game-guide/", width: 1440, height: 900, mobile: false, out: path.join(REVIEW_DIR, "guide-desktop-1440.png") },
    { route: "/games/sample-game-guide/", width: 390, height: 844, mobile: true, out: path.join(REVIEW_DIR, "guide-mobile-390.png") },
  ];
  let failed = false;
  try {
    for (const job of jobs) {
      const info = await capture(browser, baseUrl, job);
      const size = fs.statSync(path.join(ROOT, info.out)).size;
      console.log(JSON.stringify({ ...info, bytes: size }));
      if (info.overflowX > 0 || info.externalRequests.length || info.problems.length) failed = true;
    }
  } finally {
    await browser.close();
    server.close();
  }
  process.exit(failed ? 1 : 0);
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
