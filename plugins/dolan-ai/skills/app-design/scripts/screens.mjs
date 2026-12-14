#!/usr/bin/env node
// Renders an app's screens at two phone sizes in light and dark, saves the first screenful and the full page of each,
// and measures what a person meets: tap targets under 44 by 44, text under 13px, a page wider than the phone, emoji
// and exclamation marks in the text, actions that are plain colored text, screenfuls tall, and the numbers in the
// first screenful. With --before <report.json>, a page that grew in screenfuls or numbers fails unless --allow-denser.
//
// Usage: node screens.mjs --url <address> [--routes /,/settings] [--out <folder>] [--size iphone=393x852 --size android=412x915]
//                         [--themes light,dark] [--before <report.json>] [--allow-denser] [--wait <ms>]
// Needs the playwright or playwright-core package (resolved from the current folder, then APP_PLAYWRIGHT_DIR) and a
// Chrome or Edge browser. Exit 0 = pass, 1 = a failure, 2 = usage, 3 = NOT RUN.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";

const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf(k); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const all = (k) => argv.flatMap((a, i) => (a === k && i + 1 < argv.length ? [argv[i + 1]] : []));
const url = opt("--url");
if (!url) { console.log("usage: node screens.mjs --url <address> [--routes /,/x] [--out folder]"); process.exit(2); }
const routes = opt("--routes", "/").split(",").map((r) => r.trim()).filter(Boolean);
const out = path.resolve(opt("--out", "_shots"));
const themes = opt("--themes", "light,dark").split(",");
const waitMs = Number(opt("--wait", "600"));
const sizes = (all("--size").length ? all("--size") : ["iphone=393x852", "android=412x915"]).map((s) => {
  const [name, wh] = s.includes("=") ? s.split("=") : [s, s];
  const [w, h] = wh.split("x").map(Number);
  return { name, w, h };
});

function load() {
  const bases = [path.join(process.cwd(), "package.json")];
  if (process.env.APP_PLAYWRIGHT_DIR) bases.push(path.join(process.env.APP_PLAYWRIGHT_DIR, "package.json"));
  for (const b of bases) {
    const req = createRequire(b);
    for (const m of ["playwright", "playwright-core", "@playwright/test"]) {
      try { return req(m); } catch { /* next */ }
    }
  }
  return null;
}

function browsers() {
  const list = [];
  if (process.env.APP_BROWSER) list.push(process.env.APP_BROWSER);
  list.push("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/microsoft-edge",
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe",
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe", "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge");
  return list.filter((p) => fs.existsSync(p));
}

const pw = load();
if (!pw) { console.log("NOT RUN: no playwright package. In the app's folder run: npm i -D playwright-core"); process.exit(3); }
let browser = null;
for (const exe of [null, ...browsers()]) {
  try { browser = await pw.chromium.launch(exe ? { executablePath: exe } : {}); break; } catch { /* next */ }
}
if (!browser) { console.log("NOT RUN: no Chrome or Edge browser was found. Set APP_BROWSER to its path."); process.exit(3); }

const MEASURE = () => {
  const vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight;
  const vis = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== "hidden" && s.display !== "none" && s.opacity !== "0"; };
  const name = (el) => (el.innerText || el.getAttribute("aria-label") || el.value || el.tagName).trim().replace(/\s+/g, " ").slice(0, 40);
  const inSentence = (el) => { const p = el.parentElement; return p && /^(P|LI|SPAN|TD|LABEL)$/.test(p.tagName) && (p.innerText || "").trim().length > (el.innerText || "").trim().length + 15; };
  const acts = [...document.querySelectorAll("button, a[href], [role=button], input:not([type=hidden]), select, textarea, summary, [onclick]")].filter(vis);
  const small = [], plain = [];
  for (const el of acts) {
    const r = el.getBoundingClientRect();
    if ((r.height < 44 || r.width < 44) && !inSentence(el) && !(el.type === "checkbox" || el.type === "radio")) small.push(`${name(el)} (${Math.round(r.width)}x${Math.round(r.height)})`);
    const s = getComputedStyle(el);
    const bg = s.backgroundColor, bw = parseFloat(s.borderTopWidth) + parseFloat(s.borderBottomWidth);
    if ((bg === "rgba(0, 0, 0, 0)" || bg === "transparent") && bw === 0 && !inSentence(el) && el.tagName !== "INPUT" && el.tagName !== "SELECT" && el.tagName !== "TEXTAREA") {
      const p = el.parentElement, pbg = p ? getComputedStyle(p).backgroundColor : "";
      if (!el.querySelector("svg, img") && (pbg === "rgba(0, 0, 0, 0)" || pbg === "transparent")) plain.push(name(el));
    }
  }
  const tiny = new Set();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let nums = 0, txt = "";
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const t = n.textContent.trim(); const el = n.parentElement;
    if (!t || !el || !vis(el) || el.closest("svg, canvas, [data-chart], script, style, noscript")) continue;
    txt += " " + t;
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 13) tiny.add(`${t.slice(0, 30)} (${fs}px)`);
    const r = el.getBoundingClientRect();
    if (r.top < vh && r.bottom > 0) nums += (t.match(/\d[\d,.:%]*/g) || []).length;
  }
  const emoji = txt.match(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B50}]/gu) || [];
  const bang = txt.match(/[A-Za-z][^.!?]{0,60}!/g) || [];
  return { screenfuls: Math.round((document.documentElement.scrollHeight / vh) * 10) / 10, numbers_first_screen: nums,
    actions: acts.length, small_targets: small.slice(0, 20), small_text: [...tiny].slice(0, 20), wider_than_phone: document.documentElement.scrollWidth > vw + 1,
    emoji: [...new Set(emoji)].slice(0, 10), exclamations: bang.slice(0, 10), plain_text_actions: plain.slice(0, 20) };
};

fs.mkdirSync(out, { recursive: true });
const report = { url, shots: [] };
let failed = 0;
for (const size of sizes) for (const theme of themes) {
  const ctx = await browser.newContext({ viewport: { width: size.w, height: size.h }, colorScheme: theme, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const page = await ctx.newPage();
  for (const route of routes) {
    const target = new URL(route.replace(/^\//, ""), url.endsWith("/") ? url : url + "/").href;
    const tag = `${(route.replace(/[^a-z0-9]+/gi, "-").replace(/^-|-$/g, "") || "home")} - ${size.name} - ${theme}`;
    const shot = { route, size: size.name, theme };
    try {
      await page.goto(target, { waitUntil: "load", timeout: 30000 });
      await page.waitForTimeout(waitMs);
      Object.assign(shot, await page.evaluate(MEASURE));
      await page.screenshot({ path: path.join(out, `${tag} - first screen.png`) });
      await page.screenshot({ path: path.join(out, `${tag} - full.png`), fullPage: true });
    } catch (e) { shot.error = String(e).split("\n")[0]; }
    const why = [];
    if (shot.error) why.push(`did not load: ${shot.error}`);
    if (shot.small_targets?.length) why.push(`tap targets under 44 by 44: ${shot.small_targets.join("; ")}`);
    if (shot.small_text?.length) why.push(`text under 13px: ${shot.small_text.join("; ")}`);
    if (shot.wider_than_phone) why.push("the page is wider than the phone");
    if (shot.emoji?.length) why.push(`emoji: ${shot.emoji.join(" ")}`);
    if (shot.exclamations?.length) why.push(`exclamation marks: ${shot.exclamations.join(" | ")}`);
    shot.fail = why;
    shot.warn = shot.plain_text_actions?.length ? [`actions that look like plain text: ${shot.plain_text_actions.join("; ")}`] : [];
    failed += why.length ? 1 : 0;
    report.shots.push(shot);
  }
  await ctx.close();
}
await browser.close();

const before = opt("--before");
if (before && fs.existsSync(before)) {
  const old = JSON.parse(fs.readFileSync(before, "utf8"));
  for (const s of report.shots) {
    const o = old.shots.find((x) => x.route === s.route && x.size === s.size && x.theme === s.theme);
    if (!o || s.error) continue;
    s.before = { screenfuls: o.screenfuls, numbers_first_screen: o.numbers_first_screen };
    if (!argv.includes("--allow-denser") && (s.screenfuls > o.screenfuls || s.numbers_first_screen > o.numbers_first_screen)) {
      s.fail.push(`denser than before: screenfuls ${o.screenfuls} -> ${s.screenfuls}, numbers on the first screen ${o.numbers_first_screen} -> ${s.numbers_first_screen}`);
      failed += 1;
    }
  }
}
fs.writeFileSync(path.join(out, "report.json"), JSON.stringify(report, null, 1));
console.log(`SCREENS: ${report.shots.length} shots in ${out}`);
for (const s of report.shots) {
  const head = `${s.route} ${s.size} ${s.theme}: ${s.screenfuls ?? "?"} screenfuls, ${s.numbers_first_screen ?? "?"} numbers first screen, ${s.actions ?? "?"} actions`;
  console.log((s.fail.length ? "  FAIL  " : "  ok    ") + head);
  for (const f of s.fail) console.log("        " + f);
  for (const w of s.warn) console.log("  WARN  " + w);
}
console.log(`-> ${failed ? "FAIL" : "PASS"}`);
process.exit(failed ? 1 : 0);
