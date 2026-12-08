// Visual Renderer & Determinism Verifier for UltraOP OGraf Templates
// Uses playwright-core + local Edge/Chrome (zero network required)
import { createRequire } from "module";
import crypto from "crypto";
import fs from "fs";
import path from "path";

const require = createRequire("e:/Winter Minecraft overlays/package.json");
const { chromium } = require("playwright-core");

const BASE_URL = process.argv[2];
const OUT_DIR = process.argv[3];

const CASES = [
  { name: "mc-advancement-toast", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Minecraft HUD/mc-advancement-toast.js", ts: 1400 },
  { name: "mc-lifesteal-hearts", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Minecraft HUD/mc-lifesteal-hearts.js", ts: 1800 },
  { name: "mc-boss-bar", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Minecraft HUD/mc-boss-bar.js", ts: 1600 },
  { name: "mc-scoreboard", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Minecraft HUD/mc-scoreboard.js", ts: 1500 },
  { name: "rb-obby-stage-counter", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Roblox HUD/rb-obby-stage-counter.js", ts: 1400 },
  { name: "rb-pet-legendary", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Roblox HUD/rb-pet-legendary.js", ts: 1400 },
  { name: "yt-subscribe-modern-hover", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Social Media/yt-subscribe-modern.js", ts: 950 },
  { name: "yt-subscribe-modern-subscribed", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Social Media/yt-subscribe-modern.js", ts: 1350 },
  { name: "yt-subscribe-modern-bell-ring", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Social Media/yt-subscribe-modern.js", ts: 2050 },
  { name: "dc-message-notif", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Social Media/dc-message-notif.js", ts: 1400 },
  { name: "kick-follow-live", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Social Media/kick-follow-live.js", ts: 1400 },
  { name: "mc-txt-diamond", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Typography/mc-txt-diamond.js", ts: 1600 },
  { name: "sub-word-highlight", js: "resolve-plugin/ograf-templates/Edit/Titles/UltraOP - Subtitles/sub-word-highlight.js", ts: 1100 },
];

function findBrowser() {
  for (const p of [
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  ]) {
    if (fs.existsSync(p)) return p;
  }
  throw new Error("No local Edge/Chrome browser found.");
}

async function run() {
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const browser = await chromium.launch({
    executablePath: findBrowser(),
    headless: true,
    args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--proxy-bypass-list=127.0.0.1"],
  });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  const results = [];

  for (const c of CASES) {
    await page.setContent(`<!DOCTYPE html><html><body style="margin:0;width:1920px;height:1080px;background:transparent;overflow:hidden;"></body></html>`);
    const url = `${BASE_URL}/files/${encodeURI(c.js)}`;
    const tag = "test-" + c.name.replace(/[^a-z0-9]/gi, "").toLowerCase();

    await page.evaluate(async ({ url, tag, ts }) => {
      const mod = await import(url);
      let actualTag = customElements.getName ? customElements.getName(mod.default) : null;
      if (!actualTag) {
        actualTag = tag;
        if (!customElements.get(actualTag)) customElements.define(actualTag, mod.default);
      }
      const el = document.createElement(actualTag);
      document.body.appendChild(el);
      await el.load({ data: {}, renderType: "non-realtime", renderCharacteristics: { resolution: { width: 1920, height: 1080 }, frameRate: 60 } });
      await el.setActionsSchedule({
        schedule: [
          { timestamp: 0, action: { type: "playAction", params: {} } },
          { timestamp: 4500, action: { type: "stopAction", params: {} } },
        ],
      });
      window.__el = el;
      await el.goToTime({ timestamp: ts });
    }, { url, tag, ts: c.ts });

    const outPng = path.join(OUT_DIR, `${c.name}.png`);
    const buf1 = await page.screenshot({ path: outPng, omitBackground: true });

    // Seek away and seek back to exact timestamp to verify deterministic rendering
    await page.evaluate(async (ts) => {
      await window.__el.goToTime({ timestamp: 0 });
      await window.__el.goToTime({ timestamp: 4700 });
      await window.__el.goToTime({ timestamp: ts });
    }, c.ts);
    const buf2 = await page.screenshot({ omitBackground: true });

    const h1 = crypto.createHash("sha256").update(buf1).digest("hex");
    const h2 = crypto.createHash("sha256").update(buf2).digest("hex");
    results.push({ name: c.name, path: outPng, deterministic: h1 === h2, bytes: buf1.length });
  }

  await browser.close();
  console.log(JSON.stringify(results));
}

run().catch((err) => { console.error(err); process.exit(1); });
