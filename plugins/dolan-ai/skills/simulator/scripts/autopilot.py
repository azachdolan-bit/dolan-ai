#!/usr/bin/env python3
"""Autopilot: open a built simulator in headless Chrome or Edge, drive it with this script's own driver through
the page's buttons (never the page's own test code), and judge what the page did against the screen map file.

The driver walks every guided task (checking the highlighted key before each press and that a wrong key is
refused), then presses every key on every screen in free mode.

Fails on: a guided task that is missing, does not complete, highlights the wrong key, or lands on the wrong
screen, a wrong key that is not refused, a screen the page shows that is not in the map, display text that
differs from the map, a map screen the page cannot reach, a dead end (a screen with no way back to the start),
a key that goes somewhere the map does not say, an undocumented key that moves the screen, an embedded map that
differs from the map file, and any network reference in the page. With --source, the map's text is also checked
against the manual or transcription.

Usage: python3 autopilot.py <simulator.html> --map <screen-map.json> [--source <manual>]
Exit 0 pass, 1 fail, 2 no browser."""
import argparse, html, json, os, pathlib, re, shutil, subprocess, sys, tempfile
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_lib as L

DRIVER = r"""
<script>
(function () {
  const MAP = __MAP__;
  const out = { paths: [], visited: {}, edges: [], refusals: [], buttons: [], entryAt: {}, fidelity: "", errors: [] };
  const ALL = MAP.keypad.flat().map(k => k.id);
  let turn = 0;
  const arrows = { up: "ArrowUp", down: "ArrowDown", left: "ArrowLeft", right: "ArrowRight" };
  const kbdFor = id => { const k = MAP.keypad.flat().find(x => x.id === id); if (!k) return null; if (k.kbd) return k.kbd; if (/^[0-9]$/.test(id)) return id; return arrows[id.toLowerCase()] || arrows[String(k.label).toLowerCase()] || null; };
  const typeKey = name => document.body.dispatchEvent(new KeyboardEvent("keydown", { key: name, bubbles: true, cancelable: true }));
  const entryText = () => { const e = document.getElementById("entry"); return e ? e.textContent : ""; };
  const q = s => document.querySelector(s);
  const state = () => { const el = document.getElementById("screen"); return { id: el ? el.dataset.screen : null, text: el ? Array.from(el.querySelectorAll(".line")).map(x => x.textContent) : [] }; };
  const click = k => { const b = document.querySelector('[data-key="' + CSS.escape(k) + '"]'); if (!b) return false; b.click(); return true; };
  const mode = m => { const b = q('[data-mode="' + m + '"]'); if (!b) { out.errors.push("no " + m + " mode control"); return false; } b.click(); return true; };
  const restart = () => { const b = document.getElementById("reset"); if (b) b.click(); else out.errors.push("no restart control"); };
  const choose = id => { const s = document.getElementById("path-select"); if (!s) return false; s.value = id; s.dispatchEvent(new Event("change")); return s.value === id; };
  try {
    if (mode("guided")) {
      for (const p of MAP.paths) {
        if (!choose(p.id)) { out.paths.push({ id: p.id, offered: false }); continue; }
        const r = { id: p.id, offered: true, landings: [], badHighlight: null, missing: null };
        for (const s of p.steps) {
          for (const k of s.keys) {
            const others = ALL.filter(x => x !== k);
            if (others.length) {
              const wrong = others[turn++ % others.length];
              const before = state().id + "|" + entryText();
              if (click(wrong)) out.refusals.push({ path: p.id, key: wrong, stayed: state().id + "|" + entryText() === before });
            }
            const hl = Array.from(document.querySelectorAll("[data-key].next")).map(b => b.dataset.key);
            if (r.badHighlight === null && (hl.length !== 1 || hl[0] !== k)) r.badHighlight = { want: k, got: hl };
            if (!click(k)) { r.missing = k; break; }
          }
          if (r.missing) break;
          r.landings.push(state().id);
        }
        const n = document.getElementById("note");
        r.complete = !!n && /complete/i.test(n.textContent);
        out.paths.push(r);
      }
    }
    out.buttons = Array.from(document.querySelectorAll("#keypad [data-key]")).map(b => b.dataset.key);
    if (mode("free")) {
      const keys = Array.from(new Set(MAP.keypad.flat().map(k => k.id).concat(out.buttons)));
      const routes = {}; routes[MAP.start] = [];
      const queue = [MAP.start];
      restart();
      if (state().id !== MAP.start) out.errors.push("restart does not show the start screen");
      while (queue.length) {
        const sid = queue.shift();
        restart(); routes[sid].forEach(click);
        const here = state();
        if (here.id !== sid) { out.edges.push([sid, "(replay)", here.id]); continue; }
        out.visited[sid] = here.text;
        out.entryAt[sid] = entryText();
        const tries = keys.concat(Array.from(document.querySelectorAll('[data-key^="event:"]')).map(b => b.dataset.key));
        for (const k of tries) {
          restart(); routes[sid].forEach(click);
          if (!click(k)) { out.errors.push("no button for key " + k); continue; }
          const now = state();
          out.edges.push([sid, k, now.id]);
          if (!(now.id in routes)) { routes[now.id] = routes[sid].concat([k]); queue.push(now.id); out.visited[now.id] = now.text; }
          const name = k.startsWith("event:") ? null : kbdFor(k);
          if (name) { restart(); routes[sid].forEach(click); document.activeElement && document.activeElement.blur && document.activeElement.blur(); typeKey(name); out.edges.push([sid, "kbd:" + k, state().id, "", entryText()]); }
        }
        const ent = MAP.screens[sid] && MAP.screens[sid].entry;
        if (ent && ent.keys && ent.keys.length) {
          for (const k of tries) {
            restart(); routes[sid].forEach(click); click(ent.keys[0]);
            if (!click(k)) continue;
            out.edges.push([sid, k, state().id, ent.keys[0]]);
          }
        }
      }
    }
    const fl = document.getElementById("fidelity");
    out.fidelity = fl ? fl.textContent : "";
  } catch (e) { out.errors.push(String(e)); }
  const pre = document.createElement("pre"); pre.id = "sim-driver-out"; pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
})();
</script>
"""


def run_page(browser, page, m):
    tmp = tempfile.mkdtemp(prefix="sim-autopilot-")
    try:
        src = open(page, encoding="utf-8").read()
        drv = DRIVER.replace("__MAP__", json.dumps(m).replace("</", "<\\/"))
        i = src.lower().rfind("</body>")
        copy = (src[:i] + drv + src[i:]) if i >= 0 else src + drv
        path = os.path.join(tmp, "page.html")
        open(path, "w", encoding="utf-8").write(copy)
        p = subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                            f"--user-data-dir={os.path.join(tmp, 'profile')}", "--virtual-time-budget=30000", "--dump-dom",
                            pathlib.Path(path).as_uri()],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    hit = re.search(r'<pre id="sim-driver-out">(.*?)</pre>', p.stdout, re.S)
    return json.loads(html.unescape(hit.group(1))) if hit else None


def screenshots(browser, page, folder):
    os.makedirs(folder, exist_ok=True)
    base = os.path.splitext(os.path.basename(page))[0]
    made = []
    for tag, size in (("desktop", "1100,900"), ("phone", "600,1400")):
        out = os.path.abspath(os.path.join(folder, f"{base} - {tag}.png"))
        prof = tempfile.mkdtemp(prefix="sim-shot-")
        url = pathlib.Path(os.path.abspath(page)).as_uri()
        try:
            if tag == "phone":
                # Headless windows do not go below about 500 pixels, so the phone view is a 390 pixel frame.
                frame = os.path.join(prof, "phone.html")
                open(frame, "w", encoding="utf-8").write(
                    '<!doctype html><body style="margin:0;background:#888"><iframe src="' + html.escape(url) +
                    '" style="width:390px;height:1380px;border:0;background:#fff"></iframe></body>')
                url = pathlib.Path(frame).as_uri()
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={os.path.join(prof, 'p')}",
                            "--allow-file-access-from-files", f"--window-size={size}", f"--screenshot={out}", url],
                           capture_output=True, timeout=120)
        finally:
            shutil.rmtree(prof, ignore_errors=True)
        if os.path.exists(out):
            made.append(out)
    return made


def embedded(src):
    hit = re.search(r'<script id="screen-map" type="application/json">(.*?)</script>', src, re.S)
    if not hit:
        return None
    try:
        return json.loads(hit.group(1))
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--map", required=True)
    ap.add_argument("--source")
    ap.add_argument("--png", help="folder for page images at desktop and phone width, for the visual reviewer")
    a = ap.parse_args()
    for f, what in ((a.page, "page"), (a.map, "map file"), (a.source, "source")):
        if f and not os.path.isfile(f):
            print(f"FAIL  no {what} at {f}")
            return 1
    try:
        m = L.load(a.map)
    except ValueError as e:
        print(f"FAIL  the map file is not valid JSON: {e}")
        return 1
    err, _ = L.check(m, open(a.source, encoding="utf-8").read() if a.source else None)
    if err:
        for e in err:
            print(f"FAIL  map: {e}")
        print("-> autopilot FAILED before the page ran. Fix the map with the user.")
        return 1
    browser = L.find_browser()
    if not browser:
        print("NOT RUN  no Chrome or Edge found. Open the page and click Run self test instead. Do not report the autopilot as passed.")
        return 2
    fails = []
    src = open(a.page, encoding="utf-8").read()
    if re.search(r"""(src|href)\s*=\s*["']?(https?:)?//|https?://|@import|fetch\s*\(|XMLHttpRequest|WebSocket|sendBeacon|EventSource""", src, re.I):
        fails.append("the page loads something from the network. It must work offline")
    emb = embedded(src)
    strip = lambda d: {k: v for k, v in (d or {}).items() if k != "notes"}
    if emb is None:
        fails.append("the page carries no readable screen map")
    elif strip(emb) != strip(m):
        fails.append("the page's embedded map differs from the map file (notes aside). Rebuild the page from the map")
    print(f"Autopilot: headless {os.path.basename(browser)} drives {os.path.basename(a.page)} with its own driver")
    r = run_page(browser, a.page, m)
    if r is None:
        print("FAIL  the page did not load or the driver could not run")
        return 1
    for e in r["errors"]:
        fails.append(f"driver: {e}")
    screens = m["screens"]
    labels = {k["id"]: k["label"] for row in m["keypad"] for k in row}
    ok_paths = 0
    for p in m["paths"]:
        got = next((x for x in r["paths"] if x["id"] == p["id"]), None)
        want = [s["expect"] for s in p["steps"]]
        if not got or not got.get("offered"):
            fails.append(f"path '{p['id']}' is not offered in guided mode")
            continue
        bad = []
        if got.get("missing"):
            bad.append(f"key '{got['missing']}' has no button")
        if got.get("badHighlight"):
            bad.append(f"highlighted {got['badHighlight']['got']} when the step calls for '{got['badHighlight']['want']}'")
        if got["landings"] != want:
            i = next((i for i, (g, w) in enumerate(zip(got["landings"], want), 1) if g != w), len(got["landings"]) + 1)
            bad.append(f"step {i} landed on '{got['landings'][i - 1] if i <= len(got['landings']) else 'nothing'}', the map expects '{want[i - 1] if i <= len(want) else 'nothing'}'")
        if not got.get("complete"):
            bad.append("the page never said the task was complete")
        if bad:
            fails.append(f"path '{p['id']}': " + ". ".join(bad))
        else:
            ok_paths += 1
    for x in r.get("refusals", []):
        if not x["stayed"]:
            fails.append(f"path '{x['path']}': guided mode applied a wrong key ({labels.get(x['key'], x['key'])}) instead of refusing it")
    extra = [b for b in r.get("buttons", []) if b not in labels]
    if extra:
        fails.append(f"the page has key(s) not on the map's keypad: {', '.join(extra)}")
    for k in labels:
        if k not in r.get("buttons", []):
            fails.append(f"the map's key '{labels[k]}' has no button on the page")
    for sid, text in r["visited"].items():
        if sid not in screens:
            fails.append(f"the page shows screen '{sid}' ({' / '.join(text)}), which is not in the map")
        elif text != screens[sid]["display"]:
            fails.append(f"screen '{sid}': page text {text} differs from the map {screens[sid]['display']}")
    for sid in screens:
        if sid not in r["visited"]:
            fails.append(f"screen '{sid}' is unreachable in the page")
    adj, n_doc = {}, 0
    for edge in r["edges"]:
        frm, key, to = edge[:3]
        prefix = edge[3] if len(edge) > 3 else ""
        adj.setdefault(frm, []).append(to)
        if key == "(replay)":
            fails.append(f"the key route to screen '{frm}' no longer reaches it (landed on '{to}')")
            continue
        if frm not in screens:
            continue
        how = ""
        if key.startswith("kbd:"):
            key, how = key[4:], " from the computer keyboard"
        exp, exp_entry, documented = L.press(m, frm, prefix, key)
        how += f" after typing '{prefix}'" if prefix else ""
        if len(edge) > 4 and to == exp and exp in screens:
            ent = screens[exp].get("entry")
            want_text = ((exp_entry or ent.get("hint") or "") + "_") if ent else ""
            if edge[4] != want_text:
                fails.append(f"screen '{frm}': key '{labels.get(key, key)}'{how} shows '{edge[4]}' in the entry area, the map gives '{want_text}'")
        n_doc += 1 if key in dict(L.moves(screens[frm])) and to == exp and not how else 0
        if to != exp:
            if documented:
                fails.append(f"screen '{frm}': key '{labels.get(key, key)}'{how} goes to '{to}', the map says '{exp}'")
            else:
                fails.append(f"screen '{frm}': undocumented key '{labels.get(key, key)}'{how} moved the screen to '{to}'. It must do nothing")
    for sid in r["visited"]:
        seen, dq = {sid}, deque([sid])
        while dq:
            for y in adj.get(dq.popleft(), ()):
                if y not in seen:
                    seen.add(y)
                    dq.append(y)
        if m["start"] not in seen:
            fails.append(f"screen '{sid}' is a dead end in the page: no key leads back to '{m['start']}'")
    for sid, got_entry in r.get("entryAt", {}).items():
        if sid in screens:
            ent = screens[sid].get("entry")
            want_entry = ((ent.get("hint") or "") + "_") if ent else ""
            if got_entry != want_entry:
                fails.append(f"screen '{sid}': the entry area shows '{got_entry}', the map gives '{want_entry}'")
    for n in m.get("notes") or []:
        if n not in r.get("fidelity", ""):
            fails.append(f"the map's note is not in the page's fidelity notes: '{n}'")
    fails = list(dict.fromkeys(fails))
    n_trans = sum(len(L.moves(s)) for s in screens.values())
    n_screens = sum(1 for s in screens if s in r["visited"])
    print(f"{'PASS' if ok_paths == len(m['paths']) else 'FAIL'}  {ok_paths} of {len(m['paths'])} paths completed in guided mode, right key highlighted at every press")
    if r.get("refusals"):
        ok_ref = all(x["stayed"] for x in r["refusals"])
        print(f"{'PASS' if ok_ref else 'FAIL'}  a wrong key is refused before every guided press ({len(r['refusals'])} tried, rotating through the keypad)")
    else:
        print("SKIP  wrong key refusal: the keypad has one key")
    n_kbd = sum(1 for e in r["edges"] if e[1].startswith("kbd:"))
    print(f"INFO  {n_kbd} computer keyboard presses tried")
    print(f"{'PASS' if n_screens == len(screens) else 'FAIL'}  {n_screens} of {len(screens)} screens reached in free mode")
    print(f"{'PASS' if n_doc == n_trans else 'FAIL'}  {n_doc} of {n_trans} documented transitions matched the map ({len(r['edges'])} key presses tried on every screen)")
    if a.source:
        print("PASS  every display line, key label, event, and step text is in the source")
    for f in fails:
        print(f"FAIL  {f}")
    if a.png:
        shots = screenshots(browser, a.page, a.png)
        print(f"INFO  {len(shots)} page images in {a.png} for the visual reviewer")
    print("-> autopilot " + ("FAILED. Fix the map or rebuild. Never edit the page or the report." if fails else "passed"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
