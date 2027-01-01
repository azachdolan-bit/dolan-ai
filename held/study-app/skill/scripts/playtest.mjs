#!/usr/bin/env node
// Plays a built study app the way a learner would, in a real browser at phone size, and judges what it did against
// the content spec. It reads every learn card, plays every drill with one deliberate miss, checks the score, the next
// step under the score, the medal on five in a row, practice misses, saving across a reload, the merge of two saved
// copies, the final check and the top rank, and the app opening with no network. It sends real touch scrolls that drift
// sideways and proves the card stays put, then proves a clear sideways swipe turns it. Where the spec has them, it
// plays the recaps, the sort drills, the speed drills (to three misses, and to the end of the clock), the timed final,
// and the pictures, including with no network. Then it saves shots in light and dark.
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
  const ids = (s) => s.units.flatMap((u) => [...u.cards.map((c) => c.id + "|" + JSON.stringify([c.body, c.list, c.compare, c.picture])), ...u.drills.map((d) => d.id + "|" + JSON.stringify([d.options, d.answer, d.pairs, d.steps, d.bins, d.items, d.why, d.speed, d.picture]))]);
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
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".webmanifest": "application/manifest+json", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".json": "application/json" };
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

const pics = Object.fromEntries((spec.pictures || []).map((p) => [p.id, p]));
const loaded = () => page.evaluate(async () => { const im = document.querySelector("#app .pic img"); if (!im) return null; try { await im.decode(); } catch { return { w: 0 }; } const r = im.getBoundingClientRect(); return { w: im.naturalWidth, skew: Math.abs(r.width / r.height - im.naturalWidth / im.naturalHeight) }; });
async function picture(id, label) {
  if (!pics[id].file) return ok((await text("#app .nopic")).trim() === "No image available", `${label} says there is no picture`, "the words 'No image available' are missing");
  const im = await loaded();
  ok(im && im.w > 0, `${label} shows its picture`, "the picture did not load");
  ok(im && im.skew < 0.03, `${label} keeps the picture's proportions`, "the picture is stretched");
  ok((await text("#app .pic figcaption")).includes(pics[id].author), `${label} credits its picture`, "no author under the picture");
}
async function play(d, miss) {
  if (d.type === "choice" || d.type === "fill") await act(`pick:${miss ? (d.answer + 1) % d.options.length : d.answer}`);
  else if (d.type === "match") { if (miss) { await act("ml:0"); await act("mr:1"); } for (let k = 0; k < d.pairs.length; k++) { await act(`ml:${k}`); await act(`mr:${k}`); } }
  else if (d.type === "sort") for (let k = 0; k < d.items.length; k++) {
    const t = (await text(".sortitem")).trim(), right = d.items.find((i) => i[0] === t)[1];
    await act(`bin:${miss && k === 0 ? (right + 1) % d.bins.length : right}`);
  } else { if (miss) await act("ord:1"); for (let k = 0; k < d.steps.length; k++) await act(`ord:${k}`); }
}
const cards = spec.units.flatMap((u) => u.cards);
let recaps = 0;
async function recap() {
  if (!(await page.locator('[data-act="recap"]').count())) return;
  await act("recap");
  const gap = (await text("#gap")).trim().toLowerCase(), opts = await page.locator('[data-act^="rec:"]').allTextContents();
  const k = opts.findIndex((o) => cards.some((c) => c.body.toLowerCase() === gap.replace("_____", o.trim().toLowerCase())));
  ok(k >= 0, "a recap is one of the unit's own cards with its key phrase taken out", `no option fills '${gap.slice(0, 50)}'`);
  await act(`rec:${Math.max(0, k)}`);
  ok(await page.locator(".opt.right").count() === 1 && !(await page.locator(".opt.wrong").count()), "a recap marks the right phrase", "the right phrase was not marked right");
  if (!recaps) await snap("recap - light");
  recaps++;
}
// Real touches, sent through the browser so it scrolls as a phone does
async function touches(points) {
  const cdp = await ctx.newCDPSession(page);
  const at = (p) => [{ x: Math.round(p[0]), y: Math.round(p[1]) }];
  await cdp.send("Input.dispatchTouchEvent", { type: "touchStart", touchPoints: at(points[0]) });
  for (const p of points.slice(1)) { await cdp.send("Input.dispatchTouchEvent", { type: "touchMove", touchPoints: at(p) }); await page.waitForTimeout(16); }
  await cdp.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] });
  await cdp.detach(); await page.waitForTimeout(120);
}
const path_ = (x, y, dx, dy, n = 12) => Array.from({ length: n + 1 }, (_, i) => [x + (dx * i) / n, y + (dy * i) / n]);
async function gestures(u) {
  const where = async () => (await text(".meta span:last-child")).trim();
  for (const [h, kind] of [[360, "a page that scrolls"], [H, "a page that fits"]]) {
    await page.setViewportSize({ width: W, height: h });
    await page.goto(base + "#/units"); await act(`learn:${u.id}`); await act("next");
    const second = await where();
    const drift = async (dx, dy) => { await page.evaluate(() => window.scrollTo(0, 0)); const b = await page.locator("#swipe").boundingBox(); const y = Math.min(h - 40, b.y + b.height - 20);
      await touches(path_(W / 2, dy < 0 ? y : b.y + 20, dx, dy)); };
    await drift(-70, -110); ok((await where()) === second, `on ${kind}, scrolling down with sideways drift keeps the card`, `moved from '${second}' to '${await where()}'`);
    await drift(70, 110); ok((await where()) === second, `on ${kind}, scrolling up with sideways drift keeps the card`, `moved from '${second}' to '${await where()}'`);
    const bx = await page.locator("#swipe").boundingBox(), y0 = Math.min(h - 40, bx.y + bx.height - 20);
    await touches([[W / 2, y0], ...path_(W / 2 - 20, y0 - 3, -55, -110)]);
    ok((await where()) === second, `on ${kind}, a scroll that starts sideways keeps the card`, `moved from '${second}' to '${await where()}'`);
    await drift(-35, -4); ok((await where()) === second, `on ${kind}, a wobbly tap keeps the card`, `moved to '${await where()}'`);
    await drift(130, -8); ok((await where()) !== second, `on ${kind}, a clear sideways swipe turns the card`, "the card did not turn");
  }
  await page.setViewportSize({ width: W, height: H });
}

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
      const c = u.cards[i];
      if (c.picture) { await picture(c.picture, c.id); await snap(`card ${c.id} - light`); }
      if (c.list) ok(JSON.stringify((await page.locator("ul.group b").allTextContents())) === JSON.stringify(c.list.map((x) => x.item)), `${c.id} lists what belongs in its group`, "the list on the card differs from the spec");
      if (c.compare) ok(await page.locator(".vs div").count() === 2, `${c.id} shows its two sides`, "no side by side panel");
      if ((c.list || c.compare) && ui === 0) await snap(`card ${c.id} - light`);
      ok((await text(".card .src")).trim().length > 0, `${u.cards[i].id} names its source and place`, "no source line");
      if (ui === 0 && i === 0) { await snap("learn - light"); ok(await page.locator(`[data-act="quiz:${u.id}"]`).count() === 1, "the first card offers a way straight to the questions", "no skip button"); }
      await recap();
      await act(i === u.cards.length - 1 ? `quiz:${u.id}` : "next");
    }
    let right = 0, run = 0, expectMedal = 0;
    for (let j = 0; j < u.drills.length; j++) {
      const d = u.drills[j];
      const miss = ui === 0 && j === 0;
      if (d.picture) { await picture(d.picture, d.id); ok((await page.locator("#app .pic img").getAttribute("alt")) === "Picture for this question", `${d.id} does not name its picture`, "the picture's description gives the answer away"); }
      if (d.type === "sort") await snap(`sort ${d.id} - light`);
      await play(d, miss);
      const fb = (await text(".fb")).trim();
      ok(fb.startsWith(miss ? "Not quite." : "Right."), `${d.id} marks the answer ${miss ? "wrong" : "right"}`, `feedback reads '${fb.slice(0, 30)}'`);
      const q = (d.quotes || [d.quote]).map((x) => x.text)[0];
      ok(fb.replace(/\s+/g, " ").includes(q.replace(/\s+/g, " ").slice(0, 40)), `${d.id} shows its quote`, "the quote is not in the feedback");
      if (ui === 0 && j === 0) await snap("drill feedback - light");
      if (miss) run = 0; else { right++; run++; if (run % 5 === 0) expectMedal++; }
      if (await page.locator(".medal").count()) { medals++; await page.locator(".medal [data-act=closemedal]").click(); }
      await act("adv");
    }
    if (ui === 0) {
      ok((await text(".meta span:last-child")).includes("missed"), "a miss comes back at the end of the same quiz", `shows '${await text(".meta span:last-child")}'`);
      await play(u.drills[0], true); await act("adv");
      ok((await text(".meta span:last-child")).includes("missed"), "it keeps coming back until it is right", `shows '${await text(".meta span:last-child")}'`);
      await play(u.drills[0], false); await act("adv");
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
      await play(d, false);
      await act("adv");
      ok((await text(".big")).trim() === "1 of 1", "practice misses replays the missed item", `shows '${await text(".big")}'`);
    }
  }
  // Closing the app in the middle of a quiz keeps the place, and the day's count goes up
  {
    const u = spec.units[0];
    const before = await page.evaluate(() => Object.values(window.STUDY.state().days).reduce((a, b) => a + b, 0));
    await page.goto(base + "#/units"); await act(`learn:${u.id}`);
    for (let k = 1; k < u.cards.length; k++) { await recap(); await act("next"); }
    await recap(); await act(`quiz:${u.id}`);
    await play(u.drills[0], false); if (await page.locator(".medal").count()) await page.locator(".medal [data-act=closemedal]").click();
    await page.goto(base, { waitUntil: "load" }); await page.reload({ waitUntil: "load" });
    ok(/\d+ of \d+ questions|goal is done/.test(await text(".today")), "home shows today's goal", "no goal on the home screen");
    await snap("home - light, in use");
    await act("cont");
    const d = u.drills[1], where = await text(".meta span:last-child");
    ok(where.includes("question 2 of"), "closing the app in the middle of a quiz keeps the place", `it opened at '${where}'`);
    const after = await page.evaluate(() => Object.values(window.STUDY.state().days).reduce((a, b) => a + b, 0));
    ok(after === before + 1, "every answer counts toward the day", `went from ${before} to ${after}`);
    if (d.not && d.type === "choice" || d.type === "fill" && d.not) { const w = d.not.findIndex((x) => x); await act(`pick:${w}`); ok((await text(".fb")).includes(d.not[w]), "a wrong choice says why it is wrong", "the reason is missing"); }
    if (spec.test_date) {
      const eve = new Date(spec.test_date + "T00:00").getTime() - 86400000;
      const late = await page.evaluate((e) => Object.values(window.STUDY.state().items).filter((s) => s.at < e && s.due > e).length, eve);
      ok(!late, "nothing waits past the day before the test", `${late} items come back after the test`);
    }
  }
  // A round from the home screen, and leaving in the middle of it
  {
    const drills = spec.units.flatMap((u) => u.drills), size = Math.min(10, drills.length);
    await page.goto(base, { waitUntil: "load" }); await act("round"); await page.locator(".bars").first().waitFor({ timeout: 5000 });
    ok(await page.locator(".bars i").count() === size, "a round from the home screen is a short mixed quiz", `${await page.locator(".bars i").count()} questions, expected ${size}`);
    await snap("round - light");
    const asked = () => page.evaluate(() => { const o = window.STUDY.state().open; return o && o.ids[o.i]; });
    await page.waitForFunction(() => (window.STUDY.state().open || {}).kind === "round", null, { timeout: 5000 });
    const first = await asked();
    await play(drills.find((d) => d.id === first), false);
    if (await page.locator(".medal").count()) await page.locator(".medal [data-act=closemedal]").click();
    await act("nav:"); ok((await text("h1")).trim() === spec.title, "a quiz can be left from any question", "it did not go home");
    await act("cont"); ok((await text(".meta span:last-child")).includes("question 2 of"), "a quiz that was left opens where it stopped", `it opened at '${await text(".meta span:last-child")}'`);
  }
  // The final check is open before any unit is done
  {
    const fresh = await browser.newContext({ viewport: { width: W, height: H } }), p3 = await fresh.newPage();
    await p3.goto(base + "#/units", { waitUntil: "load" }); await p3.locator('[data-act="nav:final"]').click(); await p3.locator('[data-act^="pick:"]').first().waitFor({ timeout: 5000 }).catch(() => {});
    ok(await p3.locator('[data-act^="pick:"]').count() > 1, "the final check is open from the first day", "no question showed");
    await fresh.close();
  }
  // Saving
  await page.reload({ waitUntil: "load" });
  const st = await page.evaluate(() => window.STUDY.state());
  ok(Object.keys(st.seen).length === cards.length, "every card read is saved across a reload", `${Object.keys(st.seen).length} of ${cards.length}`);
  ok(spec.units.every((u) => st.units[u.id] && st.units[u.id].best != null), "every unit's best score is saved across a reload", "a unit lost its score");
  const merged = await page.evaluate(() => {
    const a = window.STUDY.state(); const b = JSON.parse(JSON.stringify(a));
    const ids = Object.keys(a.items); a.items[ids[0]].right += 5; a.items[ids[0]].at += 10000; b.seen["extra.card"] = 1; b.at = a.at + 5; a.speed["sprint:x"] = 9; b.speed["sprint:x"] = 4;
    const m = window.STUDY.mergeState(a, b); return m.items[ids[0]].right === a.items[ids[0]].right && m.seen["extra.card"] === 1 && m.speed["sprint:x"] === 9;
  });
  ok(merged, "two saved copies merge without losing either side", "the merge dropped an item or a card");
  await gestures(spec.units[0]);
  // Speed drills
  const speed = spec.units.flatMap((u) => u.drills).filter((d) => d.speed);
  await page.goto(base + "#/units");
  ok((await page.locator(`[data-act="nav:speed"]`).count() > 0) === (speed.length > 0), "speed drills show only when the spec has them", "the Speed drills row does not match the spec");
  if (speed.length) {
    const now = async () => { const q = (await text("#app h2")).trim(); return speed.find((d) => (d.prompt || d.text.replace("___", "_____")) === q); };
    await act("nav:speed"); await snap("speed drills - light"); await act("race:waves"); await page.locator("#clock").waitFor({ timeout: 5000 });
    for (let k = 0; k < 6; k++) { const d = await now(); await act(`hit:${d.answer}`); await page.waitForTimeout(450); }
    ok((await text(".meta span")).trim() === "Wave 2", "the second wave starts after five questions", `shows '${await text(".meta span")}'`);
    await snap("waves - light");
    for (let k = 0; k < 3; k++) { const d = await now(), bad = (d.answer + 1) % d.options.length; await act(`hit:${bad}`); await act(`hit:${bad}`); }
    const end = (await text(".big").catch(() => "no score screen")).trim();
    ok(end === "6 right", "three misses end Waves with the score", `shows '${end}'`);
    await page.reload({ waitUntil: "load" });
    ok((await page.evaluate(() => window.STUDY.state().speed["waves:all"])) === 6, "the best Waves score is saved", "no best score after a reload");
    const p2 = await ctx.newPage();
    await p2.clock.install();
    await p2.goto(base + "#/speed", { waitUntil: "load" });
    await p2.locator('[data-act="race:sprint"]').click(); await p2.clock.runFor(60000);
    ok(await p2.locator('[data-act="stop"]').count() === 1, "Sprint is still running after 60 seconds", "it ended early");
    await p2.clock.runFor(31000);
    ok(/right/.test((await p2.locator(".big").textContent({ timeout: 5000 }).catch(() => "")) || ""), "Sprint ends at 90 seconds", "it did not end");
    await p2.close();
  }
  // Browse
  await page.goto(base + "#/browse");
  const all = cards.length + (spec.pictures || []).length;
  ok(await page.locator("[data-hay]:visible").count() === all, "Browse lists every card and picture", `${await page.locator("[data-hay]:visible").count()} of ${all}`);
  await snap("browse - light");
  await page.locator("#find").fill(cards[0].key);
  const hits = await page.locator("[data-hay]:visible").count();
  ok(hits > 0 && hits < all, "Browse finds a card by its words", `${hits} of ${all} left after a search`);
  for (const p of spec.pictures || []) { await page.goto(base + "#/look/" + p.id); await picture(p.id, `Browse, ${p.name},`); }
  // Final check and the top rank
  await page.goto(base + "#/units");
  await act("nav:final");
  await page.waitForFunction(() => (window.STUDY.state().open || {}).kind === "final", null, { timeout: 5000 });
  if (spec.final && spec.final.minutes) ok(/left/.test(await text("#clock")), "the final check shows its clock", "no clock on the final check");
  await snap("final check - light");
  const per = (spec.final && spec.final.per_unit) || 2;
  const pool = spec.units.map((u) => u.drills.filter((d) => d.type === "choice" || d.type === "fill"));
  const size = pool.reduce((n, x) => n + Math.min(per, x.length), 0);
  for (let k = 0; k < size; k++) {
    const id = await page.evaluate(() => { const o = window.STUDY.state().open; return o.ids[o.i]; }), d = pool.flat().find((x) => x.id === id);
    await act(`pick:${d.answer}`); if (await page.locator(".medal").count()) await page.locator(".medal [data-act=closemedal]").click(); await act("adv");
  }
  const lead = (await text(".lead")).trim();
  const ranks = spec.ranks || ["Learner", "Practiced", "Expert"];
  ok(lead.includes("passed") && lead.includes(ranks[2]), "the final check passes and reaches the top rank", `reads '${lead}'`);
  // Offline
  await ctx.setOffline(true);
  await page.goto(base, { waitUntil: "load" }).catch(() => {});
  ok(((await page.locator("h1").first().textContent({ timeout: 5000 }).catch(() => "")) || "").trim() === spec.title, "the app opens with no network", "home did not load offline");
  for (const p of (spec.pictures || []).filter((x) => x.file)) { await page.goto(base + "#/look/" + p.id); const im = await loaded(); ok(im && im.w > 0, `${p.name} shows with no network`, "the picture did not load offline"); }
  await ctx.setOffline(false);
  ok(!errors.length, "no script errors", errors.slice(0, 3).join(" | "));
  // Dark shots
  if (shots) {
    const dctx = await browser.newContext({ viewport: { width: W, height: H }, colorScheme: "dark", hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
    const dp = await dctx.newPage();
    for (const [name, h] of [["home", ""], ["units", "#/units"], ["learn", `#/learn/${spec.units[0].id}`], ["progress", "#/progress"], ["browse", "#/browse"], ["settings", "#/settings"]]) {
      await dp.goto(base + h, { waitUntil: "load" }); await dp.waitForTimeout(150); await dp.screenshot({ path: path.join(shots, `${name} - dark.png`) });
    }
    await dctx.close();
  }
} catch (e) {
  fails.push("the play-through stopped: " + String(e).split("\n")[0]);
}
await browser.close();
server.close();
console.log(`PLAYTEST: ${passes.length + fails.length} checks, ${recaps} recaps played${shots ? ", shots in " + shots : ""}`);
for (const f of fails) console.log("  FAIL  " + f);
console.log(`-> ${fails.length ? fails.length + " fail" : "PASS"}`);
process.exit(fails.length ? 1 : 0);
