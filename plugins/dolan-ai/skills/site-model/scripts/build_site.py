#!/usr/bin/env python3
"""Builds the site model page: one offline HTML file from a site spec, its ground file, orthophoto, and ledger.

The site must pass site_check.py first. The page reuses the object-trainer renderer (its vector math and its
z-buffer triangle fill), read by relative path from ../object-trainer/scripts/engine.html at build time, so the
two tools share one renderer. The page loads nothing from the network.

Usage: python3 build_site.py <site.json> --out <folder> [--label]
Writes <folder>/<title>.html and prints its path. Exit 0 = built.
"""
import argparse
import base64
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import site_check  # noqa: E402

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
RENDERER = os.environ.get("SITE_MODEL_RENDERER") or os.path.join(HERE, "..", "..", "object-trainer", "scripts", "engine.html")


def render_core():
    """The shared renderer: the vector math block and the tri() fill from the object-trainer engine."""
    if not os.path.exists(RENDERER):
        raise RuntimeError(f"the shared renderer is missing: {os.path.normpath(RENDERER)}. Install the object-trainer skill beside this one")
    t = open(RENDERER, encoding="utf-8").read()
    m1 = re.search(r"/\* vector math \*/\n(.*?)/\* shapes to polygons \*/", t, re.S)
    m2 = re.search(r"\n(function tri\(.*?)\nfunction draw\(", t, re.S)
    if not (m1 and m2):
        raise RuntimeError("the shared renderer has changed shape (vector math or tri() not found). Update build_site.py")
    return m1.group(1).strip() + "\n" + m2.group(1).strip()


def lowest(poly, gz, step=1.0):
    """Lowest ground under a footprint: its corners and every point of a 1 m grid inside it."""
    zs = [gz(x, y) for x, y in poly]
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    y = min(ys) + step / 2
    while y < max(ys):
        x = min(xs) + step / 2
        while x < max(xs):
            if site_check.inside((x, y), poly):
                zs.append(gz(x, y))
            x += step
        y += step
    return min(zs)


def data(d, base):
    img = None
    o = d.get("ortho")
    if o:
        op = os.path.join(base, o["file"])
        img = site_check.png_size(op)
    bb = d["bbox"]
    wm, hm = site_check.size_m(bb)
    G = json.load(open(os.path.join(base, d["ground"]["file"]), encoding="utf-8"))
    est, cor, _, opn = site_check.parse_ledger(os.path.join(base, d["ledger"]))

    gb = site_check.ground_box_m(G, bb)

    def gz(e, n):
        fx = max(0, min(G["nx"] - 1, (e - gb[0]) / (gb[2] - gb[0]) * (G["nx"] - 1)))
        fy = max(0, min(G["ny"] - 1, (n - gb[1]) / (gb[3] - gb[1]) * (G["ny"] - 1)))
        i, j = min(G["nx"] - 2, int(fx)), min(G["ny"] - 2, int(fy))
        u, v = fx - i, fy - j
        z = G["z"]
        return (z[j][i] * (1 - u) + z[j][i + 1] * u) * (1 - v) + (z[j + 1][i] * (1 - u) + z[j + 1][i + 1] * u) * v

    blds = []
    for b in d["buildings"]:
        fp = b["footprint"]
        poly = site_check.to_m(fp, img, bb)
        if "px" in fp:
            px = fp["px"]
        else:
            px = [[x / wm * img[0], (1 - y / hm) * img[1]] for x, y in poly] if img else []
        blds.append({"id": b["id"], "name": b["name"], "note": b.get("note", ""),
                     "footprint": {k: fp[k] for k in ("source", "locator")},
                     "height": {k: b["height"][k] for k in ("m", "estimated", "basis", "source", "locator", "measures", "evidence") if k in b["height"]},
                     "poly": [[round(x, 3), round(y, 3)] for x, y in poly], "px": px, "pxGiven": "px" in fp,
                     "area": round(site_check.area(poly), 1), "base": round(lowest(poly, gz), 2)})
    out = {"title": d["title"], "place": d["place"], "bbox": bb, "wm": round(wm, 3), "hm": round(hm, 3),
           "sources": [{k: s.get(k, "") for k in ("id", "title", "publisher", "license", "url", "retrieved", "supplies", "file", "invented")} for s in d["sources"]],
           "ground": {"nx": G["nx"], "ny": G["ny"], "z": G["z"], "box": [round(v, 3) for v in gb],
                      "acquired": (G.get("source") or {}).get("acquired", []), "resolution_m": (G.get("source") or {}).get("resolution_m", [])},
           "buildings": blds, "ledger": {"estimates": est, "corrections": cor, "open": opn}}
    if img:
        b64 = base64.b64encode(open(os.path.join(base, o["file"]), "rb").read()).decode("ascii")
        out["ortho"] = {"w": img[0], "h": img[1], "src": "data:image/png;base64," + b64}
    return out


def page(d, base, label=False):
    eng = open(os.path.join(HERE, "site_engine.html"), encoding="utf-8").read()
    blob = json.dumps(data(d, base), ensure_ascii=False, separators=(",", ":"))
    blob = blob.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    out = eng.replace("/*__RENDER_CORE__*/", render_core())
    out = out.replace("__TITLE__", html.escape(d["title"]))
    out = out.replace("__SITE__", blob)
    out = out.replace('"__LABEL__"', json.dumps(LABEL if label else ""))
    return out


def safe_name(t):
    return re.sub(r'[<>:"/\\|?*]+', " ", t).strip() or "site model"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", action="store_true")
    a = ap.parse_args()
    d = json.load(open(a.site, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.site))
    errs = site_check.check(d, base, "model")
    if errs:
        for w, m in errs:
            print(f"FAIL  {w}: {m}")
        print("Not built. Run site_check.py and fix the site first")
        return 1
    try:
        txt = page(d, base, a.label)
    except RuntimeError as ex:
        print(f"FAIL  {ex}. Not built")
        return 1
    if len(txt.encode("utf-8")) >= 2_000_000:
        print("FAIL  the page would be 2 MB or more. Crop the orthophoto to the site or lower its pixel size. Not built")
        return 1
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(os.path.abspath(a.out), safe_name(d["title"]) + ".html")
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    n_est = sum(1 for b in d["buildings"] if b["height"].get("estimated"))
    print(f"Built {path} ({os.path.getsize(path) // 1024} KB, {len(d['buildings'])} buildings, {n_est} heights estimated)")
    print("Next: page_check.py on this file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
