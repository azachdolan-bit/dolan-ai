#!/usr/bin/env python3
"""Fetches small public domain data for a site model from USGS only.

ground: samples a grid of 3DEP elevations through the Elevation Point Query Service (EPQS), one point per call,
        at most 400 points, and writes the ground file (references/spec.md).
image:  exports a NAIP orthophoto of the site box from The National Map's USGSNAIPImagery image service as a PNG,
        at most 0.25 m per pixel each way and at most 1400 pixels a side. Pixels are square in degrees, so the
        service returns exactly the box asked for. The extent the service reports is checked against the box
        before the image is kept, and written to a .json beside it with the address, the date, and the size.

USGS authored data are U.S. public domain. Credit the USGS. Every download is capped at 20 MB. A failed call
is tried three times, then stops the fetch. Nothing is ever filled in.

Usage:
  python3 fetch_usgs.py ground --bbox W,S,E,N --nx 9 --ny 9 --out ground.json [--dry-run]
  python3 fetch_usgs.py image  --bbox W,S,E,N --out ortho.png [--mpp 0.25] [--dry-run]
Exit 0 = written (or planned, with --dry-run), 1 = refused or failed.
"""
import argparse
import datetime
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request

CAP = 20 * 1024 * 1024
MAX_POINTS = 400
MAX_SIDE_PX = 1400
MAX_SIDE_M = 600
EPQS = "https://epqs.nationalmap.gov/v1/json"
NAIP = "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer/exportImage"
HOSTS = ("epqs.nationalmap.gov", "imagery.nationalmap.gov")
AGENT = "site-model-builder/0.2"


def size_m(w, s, e, n):
    lat0 = math.radians((s + n) / 2)
    return (e - w) * 111320 * math.cos(lat0), (n - s) * 110574


def get(url):
    host = urllib.parse.urlparse(url).hostname or ""
    if host not in HOSTS:
        raise RuntimeError(f"refused: {host} is not a USGS host this tool uses")
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        n = r.headers.get("Content-Length")
        if n and int(n) > CAP:
            raise RuntimeError(f"refused: the file is {int(n) // 1048576} MB, over the 20 MB cap")
        data = r.read(CAP + 1)
        if len(data) > CAP:
            raise RuntimeError("refused: the download passed the 20 MB cap and was stopped")
        return data, r.headers.get("Content-Type", "")


def parse_bbox(t):
    try:
        w, s, e, n = (float(x) for x in t.split(","))
    except ValueError:
        raise SystemExit("FAIL  --bbox is west,south,east,north in degrees")
    if not (w < e and s < n and -180 <= w <= 180 and -90 <= s <= 90):
        raise SystemExit("FAIL  --bbox is west,south,east,north with west < east and south < north")
    return w, s, e, n


def ground(a):
    w, s, e, n = parse_bbox(a.bbox)
    if a.nx < 2 or a.ny < 2:
        print("FAIL  the grid needs at least 2 by 2 points")
        return 1
    if a.nx * a.ny > MAX_POINTS:
        print(f"FAIL  {a.nx} by {a.ny} is {a.nx * a.ny} points. The limit is {MAX_POINTS}. Use a coarser grid")
        return 1
    wm, hm = size_m(w, s, e, n)
    if max(wm, hm) > MAX_SIDE_M:
        print(f"FAIL  the box is {wm:.0f} by {hm:.0f} m. A site model covers at most {MAX_SIDE_M} m a side")
        return 1
    pts = []
    for j in range(a.ny):
        for i in range(a.nx):
            x = w + (e - w) * i / (a.nx - 1)
            y = s + (n - s) * j / (a.ny - 1)
            pts.append((i, j, EPQS + "?" + urllib.parse.urlencode({"x": f"{x:.7f}", "y": f"{y:.7f}", "wkid": 4326, "units": "Meters", "includeDate": "true"})))
    if a.dry_run:
        print(f"PLAN  {len(pts)} EPQS calls over {wm:.0f} by {hm:.0f} m, spacing {wm / (a.nx - 1):.1f} by {hm / (a.ny - 1):.1f} m")
        for _, _, u in pts[:3]:
            print(f"  {u}")
        print("  ...")
        return 0
    z = [[None] * a.nx for _ in range(a.ny)]
    res, acq = set(), set()
    for i, j, u in pts:
        for attempt in range(3):
            try:
                data, _ = get(u)
                d = json.loads(data.decode("utf-8"))
                v = float(d["value"])
                break
            except Exception as ex:  # noqa: BLE001
                if attempt == 2 or str(ex).startswith("refused"):
                    print(f"FAIL  point {i},{j}: {ex} (3 tries). Nothing written")
                    return 1
                time.sleep(3)
        if v < -1000:
            print(f"FAIL  point {i},{j}: the service has no elevation there. Nothing written")
            return 1
        z[j][i] = round(v, 2)
        if d.get("resolution") is not None:
            res.add(d["resolution"])
        dt = (d.get("attributes") or {}).get("AcquisitionDate")
        if dt:
            acq.add(dt)
    out = {"bbox": {"west": w, "south": s, "east": e, "north": n}, "nx": a.nx, "ny": a.ny, "units": "m", "z": z,
           "source": {"service": EPQS, "publisher": "U.S. Geological Survey, 3D Elevation Program",
                      "license": "public domain (USGS)", "retrieved": datetime.date.today().strftime("%d %b %y"),
                      "resolution_m": sorted(res), "acquired": sorted(acq)}}
    json.dump(out, open(a.out, "w", encoding="utf-8"), indent=1)
    flat = [v for row in z for v in row]
    print(f"Wrote {a.out}: {a.nx} by {a.ny} points, {min(flat):.1f} to {max(flat):.1f} m. Credit: U.S. Geological Survey, 3DEP")
    return 0


def image(a):
    w, s, e, n = parse_bbox(a.bbox)
    wm, hm = size_m(w, s, e, n)
    if max(wm, hm) > MAX_SIDE_M:
        print(f"FAIL  the box is {wm:.0f} by {hm:.0f} m. A site model covers at most {MAX_SIDE_M} m a side")
        return 1
    mpp = max(a.mpp, max(wm, hm) / MAX_SIDE_PX)
    pw = max(1, round(wm / mpp), round(hm / mpp * (e - w) / (n - s)))
    ph = max(1, round(pw * (n - s) / (e - w)))
    if ph > MAX_SIDE_PX:
        pw, ph = max(1, round(pw * MAX_SIDE_PX / ph)), MAX_SIDE_PX
    url = NAIP + "?" + urllib.parse.urlencode({"bbox": f"{w},{s},{e},{n}", "bboxSR": 4326, "imageSR": 4326,
                                               "size": f"{pw},{ph}", "format": "png", "f": "json"})
    if a.dry_run:
        print(f"PLAN  one USGSNAIPImagery export, {pw} by {ph} px ({wm / pw:.2f} m per pixel east, {hm / ph:.2f} m north) over {wm:.0f} by {hm:.0f} m")
        print(f"  {url}")
        return 0
    try:
        info = json.loads(get(url)[0].decode("utf-8"))
        ext = info["extent"]
        tol = 0.5 * min((e - w) / pw, (n - s) / ph)
        if any(abs(ext[k] - v) > tol for k, v in (("xmin", w), ("ymin", s), ("xmax", e), ("ymax", n))):
            print(f"FAIL  the service returned a different area ({ext['xmin']}, {ext['ymin']}, {ext['xmax']}, {ext['ymax']}) from the box asked for. Nothing written")
            return 1
        if (info.get("width"), info.get("height")) != (pw, ph):
            print(f"FAIL  the service returned {info.get('width')} by {info.get('height')} px, not {pw} by {ph}. Nothing written")
            return 1
        data, ctype = get(info["href"])
    except Exception as ex:  # noqa: BLE001
        print(f"FAIL  {ex}. Nothing written")
        return 1
    if not data.startswith(b"\x89PNG"):
        print(f"FAIL  the service did not return a PNG ({ctype}). Nothing written")
        return 1
    open(a.out, "wb").write(data)
    meta = {"service": url, "publisher": "U.S. Geological Survey, The National Map (NAIP imagery, USDA Farm Production and Conservation Business Center)",
            "license": "public domain (USGS)", "retrieved": datetime.date.today().strftime("%d %b %y"),
            "bbox": {"west": w, "south": s, "east": e, "north": n}, "extent_returned": {k: ext[k] for k in ("xmin", "ymin", "xmax", "ymax")},
            "px": [pw, ph], "m_per_px": [round(wm / pw, 3), round(hm / ph, 3)],
            "acquired": "not reported by the export. Ask the user or check the NAIP year for the state before stating a date"}
    json.dump(meta, open(os.path.splitext(a.out)[0] + ".json", "w", encoding="utf-8"), indent=1)
    print(f"Wrote {a.out}: {pw} by {ph} px, {len(data) // 1024} KB, extent checked. Credit: U.S. Geological Survey, The National Map, and USDA NAIP")
    return 0


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("ground")
    g.add_argument("--bbox", required=True)
    g.add_argument("--nx", type=int, default=9)
    g.add_argument("--ny", type=int, default=9)
    g.add_argument("--out", required=True)
    g.add_argument("--dry-run", action="store_true")
    i = sp.add_parser("image")
    i.add_argument("--bbox", required=True)
    i.add_argument("--out", required=True)
    i.add_argument("--mpp", type=float, default=0.25)
    i.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    return ground(a) if a.cmd == "ground" else image(a)


if __name__ == "__main__":
    sys.exit(main())
