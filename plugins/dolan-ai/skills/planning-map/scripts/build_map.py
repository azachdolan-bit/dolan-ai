#!/usr/bin/env python3
"""Builds the planning map: one offline HTML file from a plan file, its data files, and map_engine.html.

The plan must pass plan_check.py first. Every layer is embedded (the elevation grid, the aerial photo as a data
address, the paths), every layer's source record goes on the page, and a content security policy blocks every
network load at run time.

Usage: python3 build_map.py <plan.json> --out <folder> [--label]
Writes <folder>/<plan title>.html and prints its path. Exit 0 = built.
"""
import argparse
import base64
import datetime
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_lib as ML  # noqa: E402

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
PAGE_MAX = 5_000_000


def blob(obj):
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return s.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def page_data(plan, base, label=False, built=None):
    """The plan block and the data block exactly as the page carries them."""
    layers = ML.load_layers(plan, base)
    el = dict(layers["elevation"][1])
    sources = [el.pop("source")]
    data = {"elevation": el, "imagery": None, "paths": None, "built": built or datetime.date.today().strftime("%d %b %y"),
            "label": LABEL if label else "",
            "credits": {"elevation": "Elevation: USGS 3DEP, public domain"}}
    if "imagery" in layers:
        fp, im = layers["imagery"]
        im = dict(im)
        sources.append(im.pop("source"))
        raw = open(os.path.join(os.path.dirname(fp), im["file"]), "rb").read()
        im["src"] = "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")
        data["imagery"] = im
        s = sources[-1]
        data["credits"]["imagery"] = ("Aerial photo: USGS, USDA, The National Map (NAIP), public domain" if "public domain" in s["license"].lower()
                                      else f"Aerial photo: {s['publisher']}, {s['license']}")
    if "paths" in layers:
        pa = dict(layers["paths"][1])
        sources.append(pa.pop("source"))
        data["paths"] = pa
        data["attribution"] = "Map data from OpenStreetMap, ODbL"
        data["paths_label"] = "OpenStreetMap paths and water"
    data["sources"] = sources
    X0, Y0, st = el["E0"], el["N0"], el["step"]
    X1, Y1 = X0 + (el["nx"] - 1) * st, Y0 + (el["ny"] - 1) * st
    cps = [[X0, Y0], [X1, Y1], [X0, Y1], [X1, Y0], [round((X0 + X1) / 2, 1), round((Y0 + Y1) / 2, 1)]]
    for k in ML.KINDS:
        for o in plan["overlays"].get(k, []):
            cps.append(o["pts"][0])
    data["checkpoints"] = cps
    pl = {k: plan[k] for k in ("schema", "title", "purpose", "data", "contour_m", "pace_min_per_km", "course_note", "notes", "overlays") if k in plan}
    pl["data"] = {k: (os.path.basename(v) if v else v) for k, v in plan["data"].items()}   # file names only, never the user's folders
    return pl, data


def page(plan, base, label=False, built=None):
    pl, data = page_data(plan, base, label, built)
    eng = open(os.path.join(HERE, "map_engine.html"), encoding="utf-8").read()
    out = eng.replace("__TITLE__", html.escape(plan["title"]))
    out = out.replace("__PLAN__", blob(pl), 1)
    out = out.replace("__DATA__", blob(data), 1)
    return out


def safe_name(t):
    return re.sub(r'[<>:"/\\|?*]+', " ", t).strip() or "planning map"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", action="store_true")
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(a.plan))
    errs = ML.check(plan, base)
    if errs:
        for w, m in errs:
            print(f"FAIL  {w}: {m}")
        print("Not built. Run plan_check.py and fix the plan first")
        return 1
    h = page(plan, base, a.label)
    if len(h.encode("utf-8")) >= PAGE_MAX:
        print("Not built. The page would be 5 MB or more. Use a smaller area, a larger --mpp, or leave out the paths layer")
        return 1
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(os.path.abspath(a.out), safe_name(plan["title"]) + ".html")
    open(path, "w", encoding="utf-8", newline="\n").write(h)
    n = sum(len(plan["overlays"].get(k, [])) for k in ML.KINDS)
    print(f"Built {path} ({os.path.getsize(path) // 1024} KB, {n} overlays)")
    print("Next: page_check.py on this file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
