#!/usr/bin/env python3
"""The site model gate: sources inventoried first, every building placed from a cited source, every height
sourced or marked estimated in the ledger, and the ledger consistent with the model.

Usage: python3 site_check.py <site.json> [--stage sources] [--table]
  --stage sources  checks the sources inventory, the ground, the orthophoto, and the ledger file only (before any building)
  --table          prints the lineage table and the pending ledger rows for the user
Exit 0 = pass, 1 = fail. Formats: references/spec.md.
"""
import argparse
import json
import math
import os
import re
import struct
import urllib.parse
import sys

SUPPLIES = {"ground", "footprints", "heights", "imagery", "photos"}
MEASURES = {"roof top", "eave"}
STATUS = {"PENDING", "APPLIED", "REJECTED"}
TEXT_EXT = {".md", ".txt", ".csv", ".json"}
DASH = re.compile("[–—]")


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def size_m(bb):
    lat0 = math.radians((bb["south"] + bb["north"]) / 2)
    return (bb["east"] - bb["west"]) * 111320 * math.cos(lat0), (bb["north"] - bb["south"]) * 110574


def ground_box_m(G, bb):
    """The ground grid's box in site meters (x0, y0, x1, y1)."""
    gb = G.get("bbox") or bb
    lat0 = math.radians((bb["south"] + bb["north"]) / 2)
    kx, ky = 111320 * math.cos(lat0), 110574
    return ((gb["west"] - bb["west"]) * kx, (gb["south"] - bb["south"]) * ky,
            (gb["east"] - bb["west"]) * kx, (gb["north"] - bb["south"]) * ky)


def heights_in(ev):
    """Every height the evidence states, in meters. A number followed by ft, foot, or feet is converted."""
    out = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)\s*(ft|foot|feet|')?", ev or ""):
        v = float(m.group(1))
        out.append(round(v * 0.3048, 2) if m.group(2) else v)
    return out


def to_m(fp, img, bb):
    """Footprint corners in meters east and north of the southwest corner."""
    if "m" in fp:
        return [(float(x), float(y)) for x, y in fp["m"]]
    wm, hm = size_m(bb)
    W, Hh = img
    return [(x / W * wm, (1 - y / Hh) * hm) for x, y in fp["px"]]


def area(p):
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _segs_cross(a, b, c, d):
    d1, d2, d3, d4 = _cross(c, d, a), _cross(c, d, b), _cross(a, b, c), _cross(a, b, d)
    return ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) and 0 not in (d1, d2, d3, d4)


def simple(p):
    n = len(p)
    for i in range(n):
        for j in range(i + 1, n):
            if abs(i - j) in (1, n - 1):
                continue
            if _segs_cross(p[i], p[(i + 1) % n], p[j], p[(j + 1) % n]):
                return False
    return True


def inside(pt, poly):
    x, y, c = pt[0], pt[1], False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def overlap(p, q, step=0.25):
    """Overlap area estimated on a grid (square meters)."""
    x0 = max(min(v[0] for v in p), min(v[0] for v in q))
    x1 = min(max(v[0] for v in p), max(v[0] for v in q))
    y0 = max(min(v[1] for v in p), min(v[1] for v in q))
    y1 = min(max(v[1] for v in p), max(v[1] for v in q))
    if x0 >= x1 or y0 >= y1:
        return 0.0
    n, y = 0, y0 + step / 2
    while y < y1:
        x = x0 + step / 2
        while x < x1:
            if inside((x, y), p) and inside((x, y), q):
                n += 1
            x += step
        y += step
    return n * step * step


def parse_ledger(path):
    """Returns (estimates, corrections, problems, open items). Tables under '## Estimates', '## Corrections', '## Open items'."""
    est, cor, probs, sect, opn = [], [], [], None, []
    for ln in open(path, encoding="utf-8"):
        s = ln.strip()
        if s.startswith("## "):
            sect = s[3:].strip().lower()
            continue
        if not s.startswith("|") or re.match(r"^\|[\s:|-]+\|$", s):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if cells and cells[0].lower() in ("building", "#"):
            continue
        if sect == "estimates":
            if len(cells) != 4:
                probs.append(f"estimates row has {len(cells)} cells, needs 4: {s}")
            else:
                est.append(dict(zip(("building", "field", "value", "basis"), cells)))
        elif sect == "corrections":
            if len(cells) != 7:
                probs.append(f"corrections row has {len(cells)} cells, needs 7: {s}")
            else:
                cor.append(dict(zip(("n", "building", "field", "was", "now", "evidence", "status"), cells)))
        elif sect == "open items":
            if len(cells) != 3:
                probs.append(f"open items row has {len(cells)} cells, needs 3: {s}")
            else:
                opn.append(dict(zip(("building", "item", "settle"), cells)))
    return est, cor, probs, opn


def num(t):
    m = re.search(r"-?\d+(?:\.\d+)?", t or "")
    return float(m.group(0)) if m else None


def norm(t):
    return re.sub(r"\s+", " ", t or "").strip()


def check(d, base, stage="model"):
    errs = []

    def E(where, msg):
        errs.append((where, msg))

    for k in ("title", "place"):
        if not str(d.get(k, "")).strip():
            E("site", f"no {k}")
    bb = d.get("bbox") or {}
    try:
        ok_bb = bb["west"] < bb["east"] and bb["south"] < bb["north"]
    except (KeyError, TypeError):
        ok_bb = False
    if not ok_bb:
        E("site", "bbox needs west < east and south < north, in degrees")
        return errs
    wm, hm = size_m(bb)
    if max(wm, hm) > 600:
        E("site", f"bbox is {wm:.0f} by {hm:.0f} m. A site model covers at most 600 m a side")

    # sources inventory
    S = {}
    for s in d.get("sources", []):
        sid = s.get("id", "?")
        if sid in S:
            E(f"source {sid}", "duplicate source id")
        S[sid] = s
        if not str(s.get("title", "")).strip():
            E(f"source {sid}", "no title")
        if not str(s.get("publisher", "")).strip():
            E(f"source {sid}", "no publisher")
        lic = str(s.get("license", "")).strip().lower()
        if not lic:
            E(f"source {sid}", "no license line")
        elif not (lic.startswith("public domain") or lic.startswith("user's own") or s.get("invented")):
            E(f"source {sid}", f"license '{s.get('license')}' is neither public domain nor the user's own. Use another source or ask the user for one")
        if lic.startswith("public domain"):
            host = urllib.parse.urlparse(str(s.get("url", ""))).hostname or "" if str(s.get("url", "")).startswith("https://") else ""
            if not host:
                E(f"source {sid}", "a public domain source needs its https address")
            elif not host.endswith(".gov"):
                E(f"source {sid}", f"{host} is not a U.S. government address. Public domain is claimed here only for U.S. government data. Mark another source with its own license, or ask the user")
        if not str(s.get("retrieved", "")).strip():
            E(f"source {sid}", "no date retrieved")
        sup = s.get("supplies") or []
        if not sup:
            E(f"source {sid}", "supplies nothing. Name ground, footprints, heights, imagery, or photos")
        for k in sup:
            if k not in SUPPLIES:
                E(f"source {sid}", f"supplies '{k}', not one of {', '.join(sorted(SUPPLIES))}")
        if s.get("file") and not os.path.exists(os.path.join(base, s["file"])):
            E(f"source {sid}", f"file {s['file']} not found beside the site file")
        for k in ("title", "publisher"):
            if DASH.search(str(s.get(k, ""))):
                E(f"source {sid}", f"em or en dash in the {k}")
    if not S:
        E("sources", "no sources inventory")

    def cites(where, ref, kind):
        sid = (ref or {}).get("source")
        if sid not in S:
            E(where, f"cites unknown source '{sid}'")
            return None
        if kind not in (S[sid].get("supplies") or []):
            E(where, f"source {sid} does not supply {kind}")
        return S[sid]

    # ground
    g = d.get("ground") or {}
    cites("ground", g, "ground")
    gp = os.path.join(base, g.get("file", "") or "")
    G = None
    if not g.get("file") or not os.path.exists(gp):
        E("ground", f"ground file {g.get('file')} not found")
    else:
        try:
            G = json.load(open(gp, encoding="utf-8"))
            z = G["z"]
            if G["nx"] < 2 or G["ny"] < 2 or len(z) != G["ny"] or any(len(r) != G["nx"] for r in z):
                E("ground", "z must be ny rows of nx values, at least 2 by 2")
            elif not all(isinstance(v, (int, float)) and -500 < v < 9000 for r in z for v in r):
                E("ground", "every ground value must be a number of meters")
        except (ValueError, KeyError, TypeError) as ex:
            E("ground", f"ground file unreadable: {ex}")
            G = None

    # orthophoto (required: the footprints are traced on it and checked on it)
    o = d.get("ortho") or {}
    img = None
    if not o:
        E("ortho", "no orthophoto. The footprints are traced and checked on one")
    else:
        cites("ortho", o, "imagery")
        op = os.path.join(base, o.get("file", "") or "")
        img = png_size(op) if os.path.exists(op) else None
        if not img:
            E("ortho", f"orthophoto {o.get('file')} is not a PNG beside the site file")
        meta = os.path.splitext(op)[0] + ".json"
        if os.path.exists(meta):
            try:
                mb = json.load(open(meta, encoding="utf-8")).get("bbox")
            except ValueError:
                mb = None
            if mb and any(abs(mb[k] - bb[k]) > 1e-7 for k in ("west", "south", "east", "north")):
                E("ortho", f"the site bbox differs from the orthophoto's own box in {os.path.basename(meta)}. Use the photo's box")
            pxm = json.load(open(meta, encoding="utf-8")).get("px") if mb else None
            if img and pxm and list(pxm) != list(img):
                E("ortho", f"the orthophoto is {img[0]} by {img[1]} px but {os.path.basename(meta)} says {pxm[0]} by {pxm[1]}")

    # ledger
    lp = os.path.join(base, d.get("ledger", "") or "")
    est, cor, opn = [], [], []
    if not d.get("ledger") or not os.path.exists(lp):
        E("ledger", f"ledger file {d.get('ledger')} not found")
    else:
        txt = open(lp, encoding="utf-8").read()
        for sec in ("## Estimates", "## Corrections", "## Open items"):
            if sec not in txt:
                E("ledger", f"no '{sec}' table")
        est, cor, probs, opn = parse_ledger(lp)
        for p in probs:
            E("ledger", p)
        if DASH.search(txt):
            E("ledger", "em or en dash in the ledger")

    if stage == "sources":
        return errs

    # buildings
    B = d.get("buildings") or []
    if not B:
        E("buildings", "no buildings. Write the sources inventory first, then trace each building")
        return errs
    ids, polys = set(), {}
    for b in B:
        bid = b.get("id", "?")
        w = f"building {bid}"
        if bid in ids:
            E(w, "duplicate building id")
        ids.add(bid)
        if not str(b.get("name", "")).strip():
            E(w, "no name")
        for k in ("name", "note"):
            if DASH.search(str(b.get(k, ""))):
                E(w, f"em or en dash in the {k}")
        fp = b.get("footprint") or {}
        cites(f"{w} footprint", fp, "footprints")
        if not str(fp.get("locator", "")).strip():
            E(w, "footprint has no locator (the image and outline, or the record it came from)")
        if ("px" in fp) == ("m" in fp):
            E(w, "footprint needs px (orthophoto pixels) or m (meters), one of the two")
        else:
            pts = fp.get("px") or fp.get("m")
            if not isinstance(pts, list) or len(pts) < 3 or not all(isinstance(p, list) and len(p) == 2 for p in pts):
                E(w, "footprint needs three or more [x, y] corners")
            elif "px" in fp and not img:
                E(w, "footprint is in pixels but the site has no orthophoto")
            else:
                if "px" in fp and any(not (0 <= x <= img[0] and 0 <= y <= img[1]) for x, y in pts):
                    E(w, f"footprint runs off the {img[0]} by {img[1]} orthophoto")
                pm = to_m(fp, img, bb)
                if G:
                    gx0, gy0, gx1, gy1 = ground_box_m(G, bb)
                    if any(not (gx0 - 0.5 <= x <= gx1 + 0.5 and gy0 - 0.5 <= y <= gy1 + 0.5) for x, y in pm):
                        E(w, "footprint runs outside the ground grid. Fetch ground over the whole photo box")
                if "m" in fp and any(not (0 <= x <= wm and 0 <= y <= hm) for x, y in pm):
                    E(w, "footprint runs outside the site box")
                if not simple(pm):
                    E(w, "footprint crosses itself. List the corners in order around the outline")
                elif area(pm) < 4:
                    E(w, "footprint is under 4 square meters")
                else:
                    polys[bid] = pm
        h = b.get("height")
        if not isinstance(h, dict):
            E(w, "no height")
            continue
        m = h.get("m")
        if not isinstance(m, (int, float)) or not (1 <= m <= 150):
            E(w, "height m must be a number from 1 to 150")
        if h.get("estimated"):
            if not str(h.get("basis", "")).strip():
                E(w, "estimated height needs a basis")
            rows = [r for r in est if r["building"] == bid and r["field"] == "height"]
            if not rows:
                E(w, "estimated height is not in the ledger's estimates table")
            elif num(rows[0]["value"]) != m:
                E(w, f"estimated height {m} differs from the ledger's {rows[0]['value']}")
        elif h.get("source"):
            s = cites(f"{w} height", h, "heights")
            if not str(h.get("locator", "")).strip():
                E(w, "sourced height has no locator")
            if h.get("measures") not in MEASURES:
                E(w, "sourced height needs measures: roof top or eave")
            if any(r["building"] == bid and r["field"] == "height" for r in est):
                E(w, "height is sourced but also listed as an estimate in the ledger")
            ev = norm(h.get("evidence"))
            if not ev:
                E(w, "sourced height needs evidence: the quoted line, or what the photo or drawing shows and where")
            elif isinstance(m, (int, float)) and not any(abs(x - m) <= 0.05 for x in heights_in(ev)):
                E(w, f"height evidence does not carry the number {m} (in meters, or in feet converted)")
            if ev and s and s.get("file") and os.path.splitext(s["file"])[1].lower() in TEXT_EXT:
                sp = os.path.join(base, s["file"])
                if os.path.exists(sp):
                    lines = open(sp, encoding="utf-8").read().splitlines()
                    if ev not in norm(" ".join(lines)):
                        E(w, f"height evidence is not in {s['file']}")
                    lm = re.search(r"line (\d+)", h.get("locator", ""))
                    if lm and not (0 < int(lm.group(1)) <= len(lines) and ev in norm(lines[int(lm.group(1)) - 1])):
                        E(w, f"height evidence is not on {s['file']} line {lm.group(1)}")
        else:
            E(w, "height is neither sourced (source, locator, measures) nor marked estimated with a basis")
    keys = list(polys)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            p, q = polys[keys[i]], polys[keys[j]]
            ov = overlap(p, q)
            if ov > 0.5 and ov > 0.02 * min(area(p), area(q)):
                E(f"building {keys[i]}", f"footprint overlaps building {keys[j]} by about {ov:.0f} square meters")

    by = {b.get("id"): b for b in B}
    for r in est:
        if r["building"] not in by:
            E("ledger", f"estimate row for unknown building {r['building']}")
        elif r["field"] == "height" and not (by[r["building"]].get("height") or {}).get("estimated"):
            E("ledger", f"estimate row for {r['building']} height, but the model's height is sourced")
    for r in opn:
        if r["building"] not in by and r["building"].lower() != "site":
            E("ledger", f"open item names unknown building {r['building']}. Use a building id or 'site'")
        if not r["settle"]:
            E("ledger", f"open item for {r['building']} does not say what would settle it")
    for r in cor:
        if r["building"] not in by:
            E("ledger", f"correction {r['n']} names unknown building {r['building']}")
            continue
        if r["status"] not in STATUS:
            E("ledger", f"correction {r['n']} status '{r['status']}' is not PENDING, APPLIED, or REJECTED")
        if r["field"] not in ("height", "name", "footprint"):
            E("ledger", f"correction {r['n']} field '{r['field']}' is not height, name, or footprint")
        if not r["evidence"]:
            E("ledger", f"correction {r['n']} has no evidence")
        if r["status"] == "APPLIED":
            b = by[r["building"]]
            if r["field"] == "height" and num(r["now"]) != (b.get("height") or {}).get("m"):
                E("ledger", f"correction {r['n']} is APPLIED but building {r['building']} height is {(b.get('height') or {}).get('m')}, not {r['now']}")
            if r["field"] == "name" and r["now"] != b.get("name"):
                E("ledger", f"correction {r['n']} is APPLIED but building {r['building']} is named '{b.get('name')}'")
    return errs


def table(d, base):
    S = {s["id"]: s for s in d.get("sources", [])}
    print("Sources")
    for s in d.get("sources", []):
        print(f"  {s['id']}  {s.get('title')} ({s.get('publisher')}). {s.get('license')}. Supplies {', '.join(s.get('supplies') or [])}")
    print("\nBuildings")
    print("  id | name | footprint from | height | height from")
    n_est = 0
    for b in d.get("buildings", []):
        fp, h = b.get("footprint", {}), b.get("height", {})
        if h.get("estimated"):
            n_est += 1
            hs = f"estimated: {h.get('basis')}"
        else:
            hs = f"{h.get('source')}, {h.get('locator')} ({h.get('measures')})"
        print(f"  {b.get('id')} | {b.get('name')} | {fp.get('source')}, {fp.get('locator')} | {h.get('m')} m | {hs}")
    print(f"\n{len(d.get('buildings', []))} buildings, {n_est} heights estimated")
    lp = os.path.join(base, d.get("ledger", ""))
    if os.path.exists(lp):
        _, cor, _, opn = parse_ledger(lp)
        pend = [r for r in cor if r["status"] == "PENDING"]
        print(f"\nLedger: {len(cor)} corrections, {len(pend)} PENDING")
        for r in pend:
            print(f"  {r['n']}  {r['building']} {r['field']}: {r['was']} to {r['now']} ({r['evidence']}) PENDING")
        print(f"Open items: {len(opn)}")
        for r in opn:
            print(f"  {r['building']}: {r['item']}. Settled by: {r['settle']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site")
    ap.add_argument("--stage", choices=("sources", "model"), default="model")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    try:
        d = json.load(open(a.site, encoding="utf-8"))
    except (OSError, ValueError) as ex:
        print(f"FAIL  site: cannot read {a.site}: {ex}")
        return 1
    base = os.path.dirname(os.path.abspath(a.site))
    errs = check(d, base, a.stage)
    for w, m in errs:
        print(f"FAIL  {w}: {m}")
    if a.table and not errs:
        table(d, base)
    if errs:
        print(f"{len(errs)} problems. Fix them and run the gate again")
        return 1
    print(f"PASS  {a.stage} stage: {len(d.get('sources', []))} sources" + ("" if a.stage == "sources" else f", {len(d.get('buildings', []))} buildings"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
