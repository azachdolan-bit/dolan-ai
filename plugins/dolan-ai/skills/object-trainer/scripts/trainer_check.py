#!/usr/bin/env python3
"""Checks a built trainer page in a headless Chrome or Edge, and writes screenshots for the visual reviewer.

Static: one file, a content security policy that blocks the network, no external script, style, import, or
address in the code, no em or en dash, under 2 MB. Headless: the page's own self test (#selftest) must report no
script errors, every part drawn, every part clickable when shown alone, every part findable with all parts shown
in some view or explode setting, a full quiz round in which a missed part comes back once, and one list button
per part. With --spec, the page must carry exactly the spec's parts.

Usage: python3 trainer_check.py <page.html> [--spec <spec.json>] [--shots <folder>] [--label]
Exit 0 = pass, 1 = fail, 3 = no browser found (nothing was tested).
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


def find_browser():
    env = os.environ.get("OBJECT_TRAINER_BROWSER")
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
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
           f"--user-data-dir={profile}", f"--window-size={size}", "--virtual-time-budget=15000", *extra, url]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)


def static_checks(h, want_label):
    fails = []
    code = re.sub(r'<script id="spec" type="application/json">.*?</script>', "", h, flags=re.S)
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--spec")
    ap.add_argument("--shots")
    ap.add_argument("--label", action="store_true")
    ap.add_argument("--source-dir")
    a = ap.parse_args()
    h = open(a.page, encoding="utf-8").read()
    fails = static_checks(h, a.label)
    spec = None
    if a.spec:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import build_trainer
        import parts_check
        spec = json.load(open(a.spec, encoding="utf-8"))
        for w, m in parts_check.check(spec, os.path.dirname(os.path.abspath(a.spec)), "model", a.source_dir):
            fails.append(f"spec {w}: {m}")
        m = re.search(r'<script id="spec" type="application/json">(.*?)</script>', h, re.S)
        page_data = json.loads(m.group(1)) if m else {}
        want = json.loads(re.search(r'<script id="spec" type="application/json">(.*?)</script>',
                                    build_trainer.page(spec), re.S).group(1))
        pp = {p["id"]: p for p in page_data.get("parts", [])}
        for p in want["parts"]:
            q = pp.get(p["id"])
            if q is None:
                fails.append(f"part {p['id']}: in the spec, not on the page. Rebuild")
            elif q != p:
                diff = sorted(k for k in set(p) | set(q) if p.get(k) != q.get(k))
                fails.append(f"part {p['id']}: the page differs from the spec in {', '.join(diff)}. Rebuild")
        for k in ("sources", "groups", "gaps", "warnings"):
            if page_data.get(k) != want.get(k):
                fails.append(f"the page's {k} differ from the spec. Rebuild")
    browser = find_browser()
    if not browser:
        for f in fails:
            print(f"FAIL  {f}")
        print("NOT TESTED  no Chrome or Edge found. The page was not opened and no screenshots exist")
        return 3
    uri = pathlib.Path(os.path.abspath(a.page)).as_uri()
    prof = tempfile.mkdtemp(prefix="ot_prof_")
    try:
        r = headless(browser, uri + "#selftest", prof, extra=("--dump-dom",))
        m = re.search(r'<pre id="selftest"[^>]*>(.*?)</pre>', r.stdout, re.S)
        st = json.loads(html.unescape(m.group(1))) if m and m.group(1).strip() else None
        if not st:
            fails.append("the page's self test did not run (script error or blocked page)")
        else:
            if st.get("errors"):
                fails.append("script errors: " + " | ".join(st["errors"])[:400])
            ids = list(st.get("faces", {}))
            if spec:
                want = [p["id"] for p in spec["parts"]]
                if sorted(want) != sorted(ids):
                    fails.append(f"the page does not match the spec: page has {len(ids)} parts, spec has {len(want)}")
            for pid in ids:
                if not st["faces"].get(pid):
                    fails.append(f"part {pid}: not drawn")
                if not st["isolated"].get(pid):
                    fails.append(f"part {pid}: cannot be clicked even when shown alone")
                if not st["findable"].get(pid):
                    fails.append(f"part {pid}: cannot be found with all parts shown in any view or explode setting. Move it, or give it an explode offset")
            q = st.get("quiz", {})
            n = st.get("parts", 0)
            if not (q.get("done") and q.get("total") == n and q.get("asked") == n + 1 and q.get("missed_returned") == 2):
                fails.append(f"quiz round wrong: {q}")
            if st.get("list_buttons") != n:
                fails.append("the parts list does not carry one button per part")
            for k, label in (("pointer", "a real pointer click does not select it"),
                             ("selected_visible", "not visible when selected")):
                for pid, ok in (st.get(k) or {}).items():
                    if not ok:
                        fails.append(f"part {pid}: {label}")
            if st.get("find_list_hidden") is not True:
                fails.append("the parts list shows names during a find question")
            if st.get("canvas", [0, 0])[0] < 100:
                fails.append("the canvas has no size")
        if a.shots:
            os.makedirs(a.shots, exist_ok=True)
            if st:
                json.dump(st, open(os.path.join(a.shots, "selftest.json"), "w", encoding="utf-8"), indent=1)
            first = (st or {}).get("faces") and list(st["faces"])[0]
            longest = (st or {}).get("longest_card") or first
            jobs = [("5 longest part card.png", f"#view=q&select={longest}", "1280,800"),
                    ("6 longest part card, phone width.png", f"#view=q&select={longest}", "390,844"),
                    ("1 desktop.png", "#view=q", "1280,800"),
                    ("2 exploded with part card.png", f"#view=q&explode=0.6&select={first}", "1280,800"),
                    ("3 phone width.png", "#view=q", "390,844"),
                    ("4 quiz question.png", "#quiz=name", "1280,800")]
            for name, frag, size in jobs:
                out = os.path.join(os.path.abspath(a.shots), name)
                target = uri + frag
                if size.startswith("390"):
                    # headless windows do not go under about 500 pixels wide, so the phone view is a 390 pixel frame
                    frame = os.path.join(prof, "phone.html")
                    open(frame, "w", encoding="utf-8").write(
                        f'<!DOCTYPE html><body style="margin:0;background:#888"><iframe src="{html.escape(target)}" '
                        'style="border:0;width:390px;height:844px;background:#fff"></iframe></body>')
                    target, size = pathlib.Path(frame).as_uri(), "520,844"
                headless(browser, target, prof, size, extra=(f"--screenshot={out}",))
                if not os.path.exists(out):
                    fails.append(f"screenshot not written: {name}")
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    for f in fails:
        print(f"FAIL  {f}")
    if fails:
        return 1
    print(f"PASS  {st['parts']} parts drawn, clickable, and findable. Quiz round complete. No script errors")
    if a.shots:
        print(f"Screenshots in {a.shots}. Give them to the visual-reviewer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
