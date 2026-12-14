#!/usr/bin/env node
// Plays a built study app the way a learner would, in a real browser at phone size, and judges what it did against
// the content spec. It reads every learn card, plays every drill with one deliberate miss, checks the score, the next
// step under the score, the medal on five in a row, practice misses, saving across a reload, the merge of two saved
// copies, the final check and the top rank, and the app opening with no network. Then it saves shots in light and dark.
//
// Usage: node playtest.mjs <built app folder> --spec <spec.json> [--shots <folder>] [--size 393x852]
// Needs the playwright or playwright-core package (resolved from the current folder, then APP_PLAYWRIGHT_DIR) and a
// Chrome or Edge browser. Exit 0 = pass, 1 = a failure, 2 = usage, 3 = NOT RUN.
import { createRequire } from "node:module";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";

const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf(k); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const dir = argv[0] && !argv[0].startsWith("--") ? path.resolve(argv[0]) : null;
const specPath = opt("--spec");
if (!dir || !specPath || !fs.existsSync(path.join(dir, "index.html")) || !fs.existsSync(specPath)) {
  console.log("usage: node playtest.mjs <built app folder> --spec <spec.json> [--shots <folder>]"); process.exit(2);
}
const shots = opt("--shots") ? path.resolve(opt("--shots")) : null;
const [W, H] = opt("--size", "393x852").split("x").map(Number);
const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));
const fails = [], passes = [];
const ok = (c, label, why) => { (c ? passes : fails).push(c ? label : `${label}: ${why}`); return c; };

// 1. Static: the page carries exactly the spec's content
const html = fs.readFileSync(path.join(dir, "index.html"), "utf8");
const m = html.match(/<script type="application\/json" id="content">([\s\S]*?)<\/script>/);
let emb = null;
try { emb = JSON.parse(m[1].replace(/<\\\//g, "</")); } catch { /* reported below */ }
ok(emb, "the page embeds its content", "no readable content block; rebuild with build_app.py");
if (emb) {
  const ids = (s) => s.units.flatMap((u) => [...u.cards.map((c) => c.id + "|" + c.body), ...u.drills.map((d) => d.id + "|" + JSON.stringify([d.options, d.answer, d.pairs, d.steps]))]);
  const a = ids(emb).join("\n"), b = ids(spec).join("\n");
  ok(a === b, "the page matches the spec card for card and drill for drill", "the page differs from the spec; rebuild it, never edit it by hand");
}
ok(!/<script[^>]+src=["']https?:|<link[^>]+href=["']https?:|@import\s+url\(\s*['"]?https?:/i.test(html), "the page loads nothing from the network", "a script, style, or font is fetched from the network");
ok(/Content-Security-Policy/.test(html), "the page carries a content security policy", "no CSP meta tag");
for (const f of ["manifest.webmanifest", "sw.js", "icon-192.png", "icon-512.png"]) ok(fs.existsSync(path.join(dir, f)), `${f} ships`, "missing");

function load() {
  const bases = [path.join(process.cwd(), "package.json")];
  if (process.env.APP_PLAYWRIGHT_DIR) bases.push(path.join(process.env.APP_PLAYWRIGHT_DIR, "package.json"));
  for (const b of bases) { const req = createRequire(b); for (const n of ["playwright", "playwright-core", "@playwright/test"]) { try { return req(n); } catch { /* next */ } } }
  return null;
}
const exes = [process.env.APP_BROWSER, "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
  "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe", "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"].filter((p) => p && fs.existsSync(p));
const pw = load();
let browser = null;
if (pw) for (const exe of [null, ...exes]) { try { browser = await pw.chromium.launch(exe ? { executablePath: exe } : {}); break; } catch { /* next */ } }
if (!browser) {
  for (const f of fails) console.log("  FAIL  " + f);
  console.log(`NOT RUN: ${pw ? "no Chrome or Edge browser was found" : "no playwright package (npm i -D playwright-core)"}. The app was not played. ${fails.length ? "Static checks failed." : ""}`);
  process.exit(fails.length ? 1 : 3);
}

// 2. Serve the folder so the service worker registers, as it will on the host
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".webmanifest": "application/manifest+json", ".png": "image/png", ".json": "application/json" };
const server = http.createServer((req, res) => {
  const p = path.join(dir, decodeURIComponent(new URL(req.url, "http://x").pathname).replace(/\/$/, "/index.html"));
  if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": TYPES[path.extname(p)] || "application/octet-stream" }); fs.createReadStream(p).pipe(res);
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const base = `http://127.0.0.1:${server.address().port}/`;
const errors = [];
const ctx = await browser.newContext({ viewport: { width: W, height: H }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
const page = await ctx.newPage();
page.on("pageerror", (e) => errors.push(String(e)));
page.on("console", (msg) => { if (msg.type() === "error") errors.push(msg.text()); });
const act = async (a) => { const b = page.locator(`[data-act="${a}"]`).first(); await b.click({ timeout: 5000 }); };
const text = async (sel) => (await page.locator(sel).first().textContent({ timeout: 5000 })) || "";
const snap = async (name) => { if (shots) { fs.mkdirSync(shots, { recursive: true }); await page.waitForTimeout(2000); await page.screenshot({ path: path.join(shots, `${name}.png`) }); } };

try {
  await page.goto(base, { waitUntil: "load" });
  ok((await text("h1")).trim() === spec.title, "home shows the title", `h1 is '${await text("h1")}'`);
  await snap("home - light");
  const swReady = await page.evaluate(() => Promise.race([navigator.serviceWorker.ready.then(() => true), new Promise((r) => setTimeout(() => r(false), 8000))]));
  ok(swReady, "the service worker registers", "not ready after 8 seconds");
  await act("cont");
  let medals = 0;
  for (let ui = 0; ui < spec.units.length; ui++) {
    const u = spec.units[ui];
    if (ui > 0) { await page.goto(base + "#/units"); await act(`learn:${u.id}`); }
    for (let i = 0; i < u.cards.length; i++) {
      const body = (await text(".card p.body")).trim();
      ok(body === u.cards[i].body, `${u.cards[i].id} shows its card`, `shows '${body.slice(0, 40)}'`);
      ok((await text(".card .src")).trim().length > 0, `${u.cards[i].id} names its source and place`, "no source line");
      if (ui === 0 && i === 0) await snap("learn - light");
      await act(i === u.cards.length - 1 ? `quiz:${u.id}` : "next");
    }
    let right = 0, run = 0, expectMedal = 0;
    for (let j = 0; j < u.drills.length; j++) {
      const d = u.drills[j];
      const miss = ui === 0 && j === 0;
      if (d.type === "choice" || d.type === "fill") {
        const k = miss ? (d.answer + 1) % d.options.length : d.answer;
        await act(`pick:${k}`);
      } else if (d.type === "match") {
        if (miss) { await act("ml:0"); await act("mr:1"); }
        for (let k = 0; k < d.pairs.length; k++) { await act(`ml:${k}`); await act(`mr:${k}`); }
      } else if (d.type === "order") {
        if (miss) await act("ord:1");
        for (let k = 0; k < d.steps.length; k++) await act(`ord:${k}`);
      }
      const fb = (await text(".fb")).trim();
      ok(fb.startsWith(miss ? "Not quite." : "Right."), `${d.id} marks the answer ${miss ? "wrong" : "right"}`, `feedback reads '${fb.slice(0, 30)}'`);
      const q = (d.quotes || [d.quote]).map((x) => x.text)[0];
      ok(fb.replace(/\s+/g, " ").includes(q.replace(/\s+/g, " ").slice(0, 40)), `${d.id} shows its quote`, "the quote is not in the feedback");
      if (ui === 0 && j === 0) await snap("drill feedback - light");
      if (miss) run = 0; else { right++; run++; if (run % 5 === 0) expectMedal++; }
      if (await page.locator(".medal").count()) { medals++; await page.locator(".medal [data-act=closemedal]").click(); }
      await act("adv");
    }
    ok(medals >= expectMedal, `${u.id}: a medal on every five in a row`, `expected ${expectMedal}, saw ${medals}`);
    medals = 0;
    const big = (await text(".big")).trim();
    ok(big === `${right} of ${u.drills.length}`, `${u.id}: the score is right`, `shows '${big}', expected '${right} of ${u.drills.length}'`);
    const next = page.locator("main .btn").first();
    const want = ui < spec.units.length - 1 ? `Next: ${spec.units[ui + 1].title}` : "Final check";
    ok(((await next.textContent()) || "").trim() === want, `${u.id}: the next step is the first button under the score`, `first button reads '${await next.textContent()}'`);
    if (ui === 0) {
      await snap("results - light");
      await act("misses");
      const d = u.drills[0];
      if (d.type === "choice" || d.type === "fill") await act(`pick:${d.answer}`);
      else if (d.type === "match") for (let k = 0; k < d.pairs.length; k++) { await act(`ml:${k}`); await act(`mr:${k}`); }
      else for (let k = 0; k < d.steps.length; k++) await act(`ord:${k}`);
      await act("adv");
      ok((await text(".big")).trim() === "1 of 1", "practice misses replays the missed item", `shows '${await text(".big")}'`);
    }
  }
  // Saving
  await page.reload({ waitUntil: "load" });
  const st = await page.evaluate(() => window.STUDY.state());
  const cards = spec.units.reduce((n, u) => n + u.cards.length, 0);
  ok(Object.keys(st.seen).length === cards, "every card read is saved across a reload", `${Object.keys(st.seen).length} of ${cards}`);
  ok(spec.units.every((u) => st.units[u.id] && st.units[u.id].best != null), "every unit's best score is saved across a reload", "a unit lost its score");
  const merged = await page.evaluate(() => {
    const a = window.STUDY.state(); const b = JSON.parse(JSON.stringify(a));
    const ids = Object.keys(a.items); a.items[ids[0]].right += 5; a.items[ids[0]].at += 10000; b.seen["extra.card"] = 1; b.at = a.at + 5;
    const m = window.STUDY.mergeState(a, b); return m.items[ids[0]].right === a.items[ids[0]].right && m.seen["extra.card"] === 1;
  });
  ok(merged, "two saved copies merge without losing either side", "the merge dropped an item or a card");
  // Final check and the top rank
  await page.goto(base + "#/units");
  await act("nav:final");
  const per = (spec.final && spec.final.per_unit) || 2;
  const fin = spec.units.flatMap((u) => u.drills.filter((d) => d.type === "choice" || d.type === "fill").slice(0, per));
  for (const d of fin) { await act(`pick:${d.answer}`); if (await page.locator(".medal").count()) await page.locator(".medal [data-act=closemedal]").click(); await act("adv"); }
  const lead = (await text(".lead")).trim();
  const ranks = spec.ranks || ["Learner", "Practiced", "Expert"];
  ok(lead.includes("passed") && lead.includes(ranks[2]), "the final check passes and reaches the top rank", `reads '${lead}'`);
  // Offline
  await ctx.setOffline(true);
  await page.goto(base, { waitUntil: "load" }).catch(() => {});
  ok(((await page.locator("h1").first().textContent({ timeout: 5000 }).catch(() => "")) || "").trim() === spec.title, "the app opens with no network", "home did not load offline");
  await ctx.setOffline(false);
  ok(!errors.length, "no script errors", errors.slice(0, 3).join(" | "));
  // Dark shots
  if (shots) {
    const dctx = await browser.newContext({ viewport: { width: W, height: H }, colorScheme: "dark", hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
    const dp = await dctx.newPage();
    for (const [name, h] of [["home", ""], ["units", "#/units"], ["learn", `#/learn/${spec.units[0].id}`], ["progress", "#/progress"], ["settings", "#/settings"]]) {
      await dp.goto(base + h, { waitUntil: "load" }); await dp.waitForTimeout(150); await dp.screenshot({ path: path.join(shots, `${name} - dark.png`) });
    }
    await dctx.close();
  }
} catch (e) {
  fails.push("the play-through stopped: " + String(e).split("\n")[0]);
}
await browser.close();
server.close();
console.log(`PLAYTEST: ${passes.length + fails.length} checks${shots ? ", shots in " + shots : ""}`);
for (const f of fails) console.log("  FAIL  " + f);
console.log(`-> ${fails.length ? fails.length + " fail" : "PASS"}`);
process.exit(fails.length ? 1 : 0);
