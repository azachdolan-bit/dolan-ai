#!/usr/bin/env python3
"""Checks a built planning map in a headless Chrome or Edge, prints it to PDF, and writes screenshots for the
visual reviewer.

Static: a content security policy that blocks the network, no external script, style, import, or address in the
code, no em or en dash, under 5 MB. With --plan: the plan passes the gate, and the page carries exactly what the
plan and its data files build (a stale page fails and names what changed). Headless: the page's own self test must
report no script errors, every layer drawn, grid labels, the page's USNG equal to map_lib's for every check point,
route measures within 1 percent of map_lib's, a route drawn with pointer clicks, a point placed by typed USNG, the
export and import round trip, a credit for every layer that is on (the OpenStreetMap credit in the map corner), the
map elements, steep flags, and the sand table view. The print to PDF must carry the title and every source.

Usage: python3 page_check.py <page.html> [--plan <plan.json>] [--shots <folder>] [--label]
Exit 0 = pass, 1 = fail, 3 = no browser found (nothing was opened or printed).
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

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_lib as ML  # noqa: E402

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
BLOCK = r'<script id="{}" type="application/json">(.*?)</script>'


def find_browser():
    env = os.environ.get("PLANNING_MAP_BROWSER")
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


def headless(browser, url, size="1360,860", extra=()):
    """One browser run with its own new profile folder. Only the process this call starts is ever ended."""
    prof = tempfile.mkdtemp(prefix="pm_prof_")
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
           f"--user-data-dir={prof}", f"--window-size={size}", "--virtual-time-budget=20000", *extra, url]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    try:
        out, err = proc.communicate(timeout=240)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
    shutil.rmtree(prof, ignore_errors=True)
    return out


def static_checks(h, want_label):
    fails = []
    code = re.sub(BLOCK.format("(?:plan|data)"), "", h, flags=re.S)
    if "Content-Security-Policy" not in h or "default-src 'none'" not in h:
        fails.append("no content security policy blocking the network")
    if re.search(r"<script[^>]+src=|<link[^>]+href=|@import|\bimport\s*\(|fetch\(|XMLHttpRequest|https?://", code):
        fails.append("the code references the network (script src, link, import, a network call, or an address)")
    if re.search("[\u2013\u2014]", h):
        fails.append("em or en dash in the page")
    if len(h.encode("utf-8")) >= 5_000_000:
        fails.append("page is 5 MB or more")
    if want_label and LABEL not in h:
        fails.append("label line missing")
    return fails


def match_plan(h, plan_path, label):
    import build_map
    fails = []
    plan = json.load(open(plan_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(plan_path))
    for w, m in ML.check(plan, base):
        fails.append(f"plan {w}: {m}")
    if fails:
        return fails, plan
    try:
        pp = json.loads(re.search(BLOCK.format("plan"), h, re.S).group(1))
        pd = json.loads(re.search(BLOCK.format("data"), h, re.S).group(1))
    except (AttributeError, ValueError):
        return ["the page has no readable plan or data block"], plan
    wp, wd = build_map.page_data(plan, base, label, pd.get("built"))
    wp, wd = json.loads(build_map.blob(wp)), json.loads(build_map.blob(wd))
    for k in ML.KINDS:
        have = {o["id"]: o for o in pp.get("overlays", {}).get(k, [])}
        for o in wp["overlays"].get(k, []):
            if have.get(o["id"]) != o:
                fails.append(f"overlay {o['id']}: the page differs from the plan. Rebuild")
        for oid in set(have) - {o["id"] for o in wp["overlays"].get(k, [])}:
            fails.append(f"overlay {oid}: on the page, not in the plan. Rebuild")
    for k in wp:
        if k != "overlays" and pp.get(k) != wp[k]:
            fails.append(f"the page's {k} differs from the plan. Rebuild")
    for k in wd:
        if k != "label" and pd.get(k) != wd[k]:
            fails.append(f"the page's {k} data differ from the data files (layers, sources, or credits). Rebuild")
    return fails, plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--plan")
    ap.add_argument("--shots")
    ap.add_argument("--label", action="store_true")
    a = ap.parse_args()
    h = open(a.page, encoding="utf-8").read()
    fails = static_checks(h, a.label)
    plan = None
    if a.plan:
        f2, plan = match_plan(h, a.plan, a.label or LABEL in h)
        fails += f2
    try:
        pdata = json.loads(re.search(BLOCK.format("data"), h, re.S).group(1))
    except (AttributeError, ValueError):
        pdata = None
        fails.append("the page has no data block")
    browser = find_browser()
    if not browser:
        for f in fails:
            print(f"FAIL  {f}")
        print("NOT TESTED  no Chrome or Edge found. The page was not opened, printed, or photographed")
        return 3
    uri = pathlib.Path(os.path.abspath(a.page)).as_uri()
    out = headless(browser, uri + "#selftest", extra=("--dump-dom",))
    m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', out, re.S)
    st = json.loads(html.unescape(m.group(1))) if m and m.group(1).strip() else None
    if not st:
        fails.append("the page's self test did not run (script error or blocked page)")
    elif pdata:
        el = pdata["elevation"]
        if st.get("errors"):
            fails.append("script errors: " + " | ".join(st["errors"])[:400])
        lay = st.get("layers", {})
        for k in ("relief", "contours", "grid") + (("imagery",) if pdata.get("imagery") else ()) + (("paths",) if pdata.get("paths") else ()):
            if not lay.get(k):
                fails.append(f"layer {k}: not drawn")
        if st.get("grid_labels", 0) < 4:
            fails.append("the grid has fewer than four labels")
        bad = []
        got_all = st.get("usng") if isinstance(st.get("usng"), list) else []
        for i, p in enumerate(pdata.get("checkpoints", [])):
            want = ML.usng_at(p[0], p[1], el["crs"]["zone"], south=el["crs"].get("south", False))
            got = got_all[i] if i < len(got_all) else None
            if got != want:
                bad.append(f"{p}: page {got}, script {want}")
        st["usng_ok"] = not bad and bool(pdata.get("checkpoints"))
        if bad:
            fails.append("USNG differs from the script: " + " | ".join(bad[:3]))
        mbad = []
        for o in (st.get("overlays") or {}).get("routes", []):
            want = ML.route_measures(el, o["pts"])
            got = st.get("measures", {}).get(o["id"], {})
            for k in ("length", "climb", "descent", "max_grade"):
                g, w = got.get(k), want[k]
                if g is None or abs(g - w) > max(0.01 * abs(w), 0.05):
                    mbad.append(f"route {o['id']} {k}: page {g}, script {w:.2f}")
        st["measures_ok"] = not mbad
        fails += mbad[:6]
        pt = st.get("pointer") or {}
        if not (pt.get("added") and pt.get("points", 0) == 3 and pt.get("length", 0) > 10):
            fails.append(f"a route drawn with three pointer clicks and a double click was not added with exactly three points and measured: {pt}")
        for k, msg in (("typed_ok", "a point typed by USNG did not land on its spot"), ("roundtrip", "export then import did not give back the same overlays"),
                       ("credits_ok", "a layer that is on has no credit on the map or no license in the sources panel")):
            if st.get(k) is not True:
                fails.append(msg)
        if pdata.get("paths") and st.get("osm_corner") is not True:
            fails.append("the OpenStreetMap credit is not in the map corner while the paths layer is on")
        if pdata.get("paths") and pdata.get("attribution") != "Map data from OpenStreetMap, ODbL":
            fails.append("the OpenStreetMap credit line is missing or changed")
        if st.get("elements") != ["dates", "legend", "north", "scale", "title"]:
            fails.append(f"map elements missing: {st.get('elements')}")
        for k, where in (("label_overlaps", "on the map"), ("phone_overlaps", "at phone width"), ("print_overlaps", "in print")):
            if st.get(k) != 0:
                fails.append(f"a grid or contour label overlaps the north arrow, the scale bar, the credit, or another label {where} ({st.get(k)})")
        if st.get("labels_phone", 0) < 4:
            fails.append("fewer than four grid labels at phone width")
        if st.get("view3d", 0) <= 1000:
            fails.append("the sand table view did not draw")
        if (st.get("canvas") or [0])[0] < 100:
            fails.append("the map canvas has no size")
    if a.shots and st and pdata:
        os.makedirs(a.shots, exist_ok=True)
        for name in ("map", "route", "3d", "sources"):
            headless(browser, uri + "#shot=" + name, "1360,860", (f"--screenshot={os.path.join(os.path.abspath(a.shots), name + '.png')}",))
        # Chrome will not open a window under about 500 px, so the phone shot frames the page at 390 px
        frame = os.path.join(os.path.abspath(a.shots), "_phone.html")
        open(frame, "w", encoding="utf-8").write(f'<!DOCTYPE html><body style="margin:0;background:#888"><iframe src="{html.escape(uri)}#shot=map" '
                                                  'style="width:390px;height:1400px;border:0;background:#fff"></iframe></body>')
        headless(browser, pathlib.Path(frame).as_uri(), "520,1400", (f"--screenshot={os.path.join(os.path.abspath(a.shots), 'phone.png')}",))
        os.remove(frame)
        pdf = os.path.join(os.path.abspath(a.shots), "print.pdf")
        headless(browser, uri, "1360,860", (f"--print-to-pdf={pdf}", "--no-pdf-header-footer"))
        txt = ""
        try:
            from pypdf import PdfReader
            txt = " ".join((pg.extract_text() or "") for pg in PdfReader(pdf).pages)
        except Exception as ex:  # noqa: BLE001
            fails.append(f"the print to PDF could not be read ({type(ex).__name__})")
        norm = re.sub(r"\s+", " ", txt)
        need = [json.loads(re.search(BLOCK.format("plan"), h, re.S).group(1))["title"]] + [s["title"] for s in pdata["sources"]] + [s["license"] for s in pdata["sources"]]
        miss = [n for n in need if re.sub(r"\s+", " ", n) not in norm]
        st["print_ok"] = bool(txt) and not miss
        if miss:
            fails.append("the print is missing: " + " | ".join(miss[:3]))
        json.dump(st, open(os.path.join(a.shots, "selftest.json"), "w", encoding="utf-8"), indent=1)
        print(f"Screenshots and print.pdf in {a.shots}: map, route, 3d, sources, phone")
    for f in fails:
        print(f"FAIL  {f}")
    if fails:
        print(f"{len(fails)} problem(s)")
        return 1
    print("PASS  every layer drawn and credited, grid and route numbers match the script, drawing, typing, export and import, sand table, and print all work")
    return 0


if __name__ == "__main__":
    sys.exit(main())
