#!/usr/bin/env python3
"""Checks a built site model page in a headless Chrome or Edge, and writes screenshots for the visual reviewer.

Static: a content security policy that blocks the network, no external script, style, import, or address in the
code, no em or en dash, under 2 MB. With --spec, the gate runs again and the page must carry exactly what a fresh
build of the spec carries (a stale page fails). Headless: the page's own self test (#selftest) must report no
script errors, the ground drawn, every building drawn in the top view and selected by a pointer click, every
building card carrying its footprint and height lineage, stripes on exactly the estimated buildings, every
footprint on the photo overlay, the pending ledger rows shown, and one list button per building.

Usage: python3 page_check.py <page.html> [--spec <site.json>] [--shots <folder>] [--label]
Exit 0 = pass, 1 = fail, 3 = no browser found (nothing was tested).
The browser runs with its own temporary profile and is ended only through its own process handle.
"""
import argparse
import html
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
DATA = r'<script id="site" type="application/json">(.*?)</script>'


def find_browser():
    env = os.environ.get("SITE_MODEL_BROWSER")
    if env and os.path.exists(env):
        return env
    for n in ("google-chrome", "chrome", "chromium", "chromium-browser", "msedge", "microsoft-edge"):
        p = shutil.which(n)
        if p:
            return p
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"):
        if os.path.exists(p):
            return p
    return None


def headless(browser, url, profile, size="1280,800", extra=()):
    """Runs one headless browser. subprocess.run ends only the process it started, on exit or timeout."""
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
           f"--user-data-dir={profile}", f"--window-size={size}", "--virtual-time-budget=20000", *extra, url]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)


def static_checks(h, want_label):
    fails = []
    code = re.sub(DATA, "", h, flags=re.S)
    code = re.sub(r"data:image/png;base64,[A-Za-z0-9+/=]+", "", code)
    if "Content-Security-Policy" not in h or "default-src 'none'" not in h:
        fails.append("no content security policy blocking the network")
    if re.search(r"<script[^>]+src=|<link[^>]+href=|@import|\bimport\s*\(|fetch\(|XMLHttpRequest|https?://", code):
        fails.append("the code references the network (script src, link, import, fetch, or an address)")
    if re.search("[\u2013\u2014]", h):
        fails.append("em or en dash in the page")
    if len(h.encode("utf-8")) >= 2_000_000:
        fails.append("page is 2 MB or more")
    if want_label and LABEL not in h:
        fails.append("label line missing")
    return fails


def compare(h, spec_path):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import build_site
    import site_check
    fails = []
    d = json.load(open(spec_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(spec_path))
    errs = site_check.check(d, base, "model")
    for w, m in errs:
        fails.append(f"site {w}: {m}")
    if errs:
        return fails
    m = re.search(DATA, h, re.S)
    got = json.loads(m.group(1)) if m else {}
    want = build_site.data(d, base)
    gb = {b["id"]: b for b in got.get("buildings", [])}
    for b in want["buildings"]:
        q = gb.pop(b["id"], None)
        if q is None:
            fails.append(f"building {b['id']}: in the site file, not on the page. Rebuild")
        elif q != b:
            diff = sorted(k for k in set(b) | set(q) if b.get(k) != q.get(k))
            fails.append(f"building {b['id']}: the page differs from the site file in {', '.join(diff)}. Rebuild")
    for bid in gb:
        fails.append(f"building {bid}: on the page, not in the site file. Rebuild")
    for k in ("sources", "ground", "ledger", "ortho", "title"):
        if got.get(k) != want.get(k):
            fails.append(f"the page's {k} differ from the site file. Rebuild")
    return fails


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--spec")
    ap.add_argument("--shots")
    ap.add_argument("--label", action="store_true")
    a = ap.parse_args()
    h = open(a.page, encoding="utf-8").read()
    fails = static_checks(h, a.label)
    if a.spec:
        fails += compare(h, a.spec)
    browser = find_browser()
    if not browser:
        for f in fails:
            print(f"FAIL  {f}")
        print("NOT TESTED  no Chrome or Edge found. The page was not opened and no screenshots exist")
        return 3
    uri = pathlib.Path(os.path.abspath(a.page)).as_uri()
    prof = tempfile.mkdtemp(prefix="sm_prof_")
    st = None
    try:
        r = headless(browser, uri + "#selftest", prof, extra=("--dump-dom",))
        m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', r.stdout, re.S)
        st = json.loads(html.unescape(m.group(1))) if m and m.group(1).strip() else None
        if not st:
            fails.append("the page's self test did not run (script error or blocked page)")
        else:
            if st.get("errors"):
                fails.append("script errors: " + " | ".join(st["errors"])[:400])
            n = st.get("buildings", 0)
            got = json.loads(re.search(DATA, h, re.S).group(1)) if re.search(DATA, h, re.S) else {"buildings": []}
            est = {b["id"]: bool(b["height"].get("estimated")) for b in got["buildings"]}
            if n != len(est) or n == 0:
                fails.append(f"the self test saw {n} buildings, the page carries {len(est)}")
            if st.get("ground", 0) <= 0:
                fails.append("the ground is not drawn")
            for bid, is_est in est.items():
                if not st.get("drawn", {}).get(bid):
                    fails.append(f"building {bid}: not drawn in the top view. Check its height and that no footprint covers it")
                if not st.get("pointer", {}).get(bid):
                    fails.append(f"building {bid}: a pointer click does not select it")
                if not st.get("card", {}).get(bid):
                    fails.append(f"building {bid}: its card does not carry its footprint and height lineage")
                if st.get("stripes", {}).get(bid) != is_est:
                    fails.append(f"building {bid}: stripes {'missing on an estimated' if is_est else 'on a sourced'} height")
            if got.get("ortho"):
                if st.get("ortho_loaded") is not True:
                    fails.append("the orthophoto did not load")
                if st.get("overlay") != n:
                    fails.append(f"the photo overlay draws {st.get('overlay')} footprints, not {n}")
            pend = sum(1 for r2 in got.get("ledger", {}).get("corrections", []) if r2.get("status") == "PENDING")
            if st.get("pending") != pend:
                fails.append(f"the ledger view shows {st.get('pending')} pending rows, not {pend}")
            if st.get("lineage_rows") != n:
                fails.append(f"the lineage table shows {st.get('lineage_rows')} rows, not {n}")
            if st.get("list_buttons") != n:
                fails.append("the building list does not carry one button per building")
        if a.shots:
            os.makedirs(a.shots, exist_ok=True)
            if st:
                json.dump(st, open(os.path.join(a.shots, "selftest.json"), "w", encoding="utf-8"), indent=1)
            got = json.loads(re.search(DATA, h, re.S).group(1)) if re.search(DATA, h, re.S) else {"buildings": []}
            ids = [b["id"] for b in got["buildings"]]
            longest = max(got["buildings"], key=lambda b: len(json.dumps(b["height"])))["id"] if ids else ""
            first_est = next((b["id"] for b in got["buildings"] if b["height"].get("estimated")), longest)
            jobs = [("1 model from southwest.png", "#view=sw", "1280,800"),
                    ("2 model from northeast, estimated building selected.png", f"#view=ne&select={first_est}", "1280,800"),
                    ("3 check on photo.png", "#mode=overlay", "1280,900"),
                    ("4 ledger.png", "#mode=ledger", "1280,800"),
                    ("7 where each came from.png", "#mode=lineage", "1280,900"),
                    ("5 longest card, phone width.png", f"#view=sw&select={longest}", "390,844"),
                    ("6 top view.png", "#view=top", "1280,800")]
            for name, frag, size in jobs:
                out = os.path.join(os.path.abspath(a.shots), name)
                target = uri + frag
                if size.startswith("390"):
                    frame = os.path.join(prof, "phone.html")
                    open(frame, "w", encoding="utf-8").write(
                        f'<!DOCTYPE html><body style="margin:0;background:#888"><iframe src="{html.escape(target)}" '
                        'style="border:0;width:390px;height:1400px;background:#fff"></iframe></body>')
                    target, size = pathlib.Path(frame).as_uri(), "520,1400"
                headless(browser, target, prof, size, extra=(f"--screenshot={out}",))
                if not os.path.exists(out):
                    fails.append(f"screenshot not written: {name}")
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    for f in fails:
        print(f"FAIL  {f}")
    if fails:
        return 1
    print(f"PASS  {st['buildings']} buildings drawn, clickable, and traced on their cards. Stripes on the estimated heights. Overlay and ledger shown. No script errors")
    if a.shots:
        print(f"Screenshots in {a.shots}. Give them to the visual-reviewer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
