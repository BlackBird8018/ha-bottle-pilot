// SPDX-FileCopyrightText: 2026 BlackBird8018
// SPDX-License-Identifier: Apache-2.0
//
// README screenshots: node tools/screenshots/shoot.js (needs Playwright with Chromium
// and Python with Pillow). Writes docs/images/overview.png and docs/images/phone.png.
const { chromium } = require("playwright");
const { execFileSync } = require("child_process");
const fs = require("fs");
const http = require("http");
const os = require("os");
const path = require("path");

const root = path.resolve(__dirname, "../..");
const work = fs.mkdtempSync(path.join(os.tmpdir(), "bp-shots-"));
fs.copyFileSync(path.join(__dirname, "page.html"), path.join(work, "page.html"));
fs.copyFileSync(path.join(root, "custom_components/bottle_pilot/frontend/bottle-pilot-card.js"), path.join(work, "card.js"));
execFileSync("python3", ["-I", path.join(__dirname, "demo_data.py"), work], { stdio: "inherit" });

const server = http.createServer((req, res) => {
  const file = path.join(work, path.basename(req.url.split("?")[0]));
  fs.existsSync(file) ? res.end(fs.readFileSync(file)) : res.writeHead(404).end();
}).listen(8765);

(async () => {
  const browser = await chromium.launch();
  const now = new Date(JSON.parse(fs.readFileSync(path.join(work, "data.json"))).now);
  const jobs = [ // name, snapshot, layout, dark, tab, width, height
    ["warmer", "heating", "tabs", false, "warmer", 390, 700],
    ["log", "idle", "tabs", false, "log", 390, 700],
    ["stats", "idle", "tabs", false, "stats", 390, 700],
    ["night", "heating", "tabs", true, "warmer", 390, 700],
    ["wide", "heating", "wide", false, null, 1180, 720],
  ];
  for (const [name, kind, layout, dark, tab, width, height] of jobs) {
    const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2,
      timezoneId: "Europe/Berlin", locale: "en-GB", colorScheme: dark ? "dark" : "light" });
    const page = await ctx.newPage();
    await page.clock.setFixedTime(now);
    await page.goto("http://localhost:8765/page.html");
    await page.evaluate((a) => show(...a), [kind, layout, dark, tab]);
    await page.waitForTimeout(400);
    await page.screenshot({ path: path.join(work, `${name}.png`) });
    await ctx.close();
  }
  await browser.close();
  server.close();
  const out = path.join(root, "docs/images");
  execFileSync("python3", ["-I", "-c", `
import sys
from PIL import Image
work, out = sys.argv[1], sys.argv[2]
Image.open(f"{work}/wide.png").save(f"{out}/overview.png")
ims = [Image.open(f"{work}/{n}.png") for n in ("warmer", "log", "stats", "night")]
c = Image.new("RGB", (sum(i.width for i in ims) + 72, max(i.height for i in ims)), "white")
x = 0
for i in ims:
    c.paste(i, (x, 0)); x += i.width + 24
c.resize((c.width * 3 // 4, c.height * 3 // 4), Image.LANCZOS).save(f"{out}/phone.png")
`, work, out], { stdio: "inherit" });
  fs.rmSync(work, { recursive: true });
  console.log("written to", out);
})();
