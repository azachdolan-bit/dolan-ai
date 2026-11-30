#!/usr/bin/env python3
"""Fetches the small public data a planning map is built on, on one UTM grid.

elevation: USGS 3DEP bare earth DEM from the 3DEPElevation image service, one uncompressed float TIFF with a post
           exactly on every step (default 5 m). Writes elevation.json (references/spec.md). Public domain.
imagery:   USGS NAIP Imagery (USDA aerial photographs served by The National Map), one JPEG on the same box at
           --mpp meters per pixel (default 1). Writes imagery.jpg and imagery.json. Public domain.
paths:     OpenStreetMap ways (highway, water) through one Overpass query. Writes paths.json. ODbL 1.0: credit
           OpenStreetMap, and the extract stays under the ODbL when it is shared.

The box is --size meters a side (at most 3000) around --center LAT,LON, snapped to the step. Every download is capped
at 20 MB. Only the hosts in HOSTS are called. A failed call stops the fetch and writes nothing. --from-file reads a
saved service answer instead of calling the service (for tests and for a user's own download).

Usage:
  python3 fetch_public.py elevation --center LAT,LON --size 1200 --out data [--step 5] [--dry-run]
  python3 fetch_public.py imagery   --center LAT,LON --size 1200 --out data [--mpp 1] [--dry-run]
  python3 fetch_public.py paths     --center LAT,LON --size 1200 --out data [--dry-run]
  any of them: --from-file <saved answer> --retrieved "30 Nov 26" --copyright "<credit text>" --license "<license line>"
     [--publisher "<who made it>"] [--acquired "11 Jul 22"] for a file saved from the service or supplied by the user.
     A file is never called public domain unless --license says so.
Exit 0 = written (or planned, with --dry-run), 1 = refused or failed.
"""
import argparse
import datetime
import json
import os
import re
import struct
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_lib as ML  # noqa: E402

DEM = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer"
NAIP = "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer"
OVERPASS = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")
HOSTS = ("elevation.nationalmap.gov", "imagery.nationalmap.gov", "overpass-api.de", "overpass.kumi.systems")
AGENT = "planning-map-builder/0.2"
ODBL = "https://opendatacommons.org/licenses/odbl/1-0/"
OSM_COPY = "https://www.openstreetmap.org/copyright"


def get(url, data=None):
    host = urllib.parse.urlparse(url).hostname or ""
    if host not in HOSTS:
        raise RuntimeError(f"refused: {host} is not a host this tool uses")
    req = urllib.request.Request(url, data=data, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=120) as r:
        n = r.headers.get("Content-Length")
        if n and int(n) > ML.CAP:
            raise RuntimeError(f"refused: the answer is {int(n) // 1048576} MB, over the 20 MB cap")
        body = r.read(ML.CAP + 1)
        if len(body) > ML.CAP:
            raise RuntimeError("refused: the answer passed the 20 MB cap and was stopped")
        return body


def service_copyright(base):
    try:
        return json.loads(get(base + "?f=json").decode("utf-8")).get("copyrightText", "")
    except Exception:  # noqa: BLE001
        return ""


def box(a, step):
    try:
        lat, lon = (float(v) for v in a.center.split(","))
    except ValueError:
        raise SystemExit("FAIL  --center is LAT,LON in degrees")
    if a.size > ML.MAX_SIDE_M or a.size < 100:
        print(f"FAIL  --size {a.size} m. A planning map covers 100 to {ML.MAX_SIDE_M} m (3 km) a side. Split a larger area into separate maps")
        raise SystemExit(1)
    x, y, zone = ML.to_utm(lat, lon)
    size = round(a.size / 10) * 10
    E0 = round((x - size / 2) / 10) * 10      # 10 m snap: every post spacing (1, 2, 5, 10) and the imagery share one box
    N0 = round((y - size / 2) / 10) * 10
    return dict(zone=zone, band=ML.band_of(lat), south=lat < 0, E0=E0, N0=N0, E1=E0 + size, N1=N0 + size, size=size)


def epsg(b):
    return (32700 if b["south"] else 32600) + b["zone"]


def read_input(a, url, post=None):
    if a.from_file:
        if os.path.getsize(a.from_file) > ML.CAP:
            raise RuntimeError("refused: the file is over the 20 MB cap")
        return open(a.from_file, "rb").read()
    return get(url, post)


def src(a, sid, title, publisher, license_, url, copyright_, supplies, **extra):
    if a.from_file:
        license_ = a.license
        publisher = a.publisher or publisher
        url = url if a.service_file else "the user's own file: " + os.path.basename(a.from_file)
    d = dict(id=sid, title=title, publisher=publisher, license=license_, url=url,
             retrieved=a.retrieved or datetime.date.today().strftime("%d %b %y"),
             copyright=copyright_, supplies=supplies)
    d.update(extra)
    return d


def elevation(a):
    b = box(a, a.step)
    nx = b["size"] // a.step + 1
    half = a.step / 2
    q = dict(bbox=f"{b['E0'] - half},{b['N0'] - half},{b['E1'] + half},{b['N1'] + half}", bboxSR=epsg(b), imageSR=epsg(b),
             size=f"{nx},{nx}", format="tiff", pixelType="F32", compression="None", noData=-9999,
             interpolation="RSP_BilinearInterpolation", f="image")
    url = DEM + "/exportImage?" + urllib.parse.urlencode(q)
    if a.dry_run:
        print(f"PLAN  one 3DEP export, {nx} by {nx} posts at {a.step} m over {b['size']} by {b['size']} m, UTM zone {b['zone']}")
        print(f"  {url}")
        return 0
    data = read_input(a, url)
    w, h, vals = ML.read_tiff_f32(data)
    if (w, h) != (nx, nx):
        print(f"FAIL  the grid is {w} by {h}, the box needs {nx} by {nx}. Nothing written")
        return 1
    if min(vals) < -1000:
        print("FAIL  the service has no elevation for part of the box. Nothing written")
        return 1
    z = []
    for r in range(h - 1, -1, -1):
        z.extend(round(v * 10) for v in vals[r * w:(r + 1) * w])
    cp = a.copyright if a.from_file else service_copyright(DEM)
    out = dict(kind="elevation", crs=dict(zone=b["zone"], band=b["band"], south=b["south"]), E0=b["E0"], N0=b["N0"],
               step=a.step, nx=nx, ny=nx, z_dm=z,
               source=src(a, "usgs-3dep", "3D Elevation Program (3DEP) bare earth elevation", "U.S. Geological Survey, The National Map",
                          "Public domain (USGS). Credit: U.S. Geological Survey", DEM, cp, f"elevation, {a.step} m posts"))
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "elevation.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print(f"Wrote elevation.json: {nx} by {nx} posts, {min(z) / 10:.1f} to {max(z) / 10:.1f} m. Credit: U.S. Geological Survey, 3DEP")
    return 0


def jpeg_size(data):
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        m = data[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


def naip_dates(b):
    """The dates the photographs under the box were taken, from the service's catalog (primary items only)."""
    q = dict(geometry=f"{b['E0']},{b['N0']},{b['E1']},{b['N1']}", geometryType="esriGeometryEnvelope", inSR=epsg(b),
             spatialRel="esriSpatialRelIntersects", where="Category=1", outFields="Name,Year", returnGeometry="false", f="json")
    try:
        d = json.loads(get(NAIP + "/query?" + urllib.parse.urlencode(q)).decode("utf-8"))
    except Exception:  # noqa: BLE001
        return []
    out = set()
    for f in d.get("features", []):
        m = re.search(r"_(\d{4})(\d{2})(\d{2})$", str(f["attributes"].get("Name", "")))
        if m:
            out.add(datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))).strftime("%d %b %y"))
    return sorted(out)


def imagery(a):
    b = box(a, 5)
    px = round(b["size"] / a.mpp)
    if px > 4000:
        print("FAIL  over 4000 pixels a side. Use a larger --mpp")
        return 1
    q = dict(bbox=f"{b['E0']},{b['N0']},{b['E1']},{b['N1']}", bboxSR=epsg(b), imageSR=epsg(b), size=f"{px},{px}",
             format="jpg", compressionQuality=80, f="image")
    url = NAIP + "/exportImage?" + urllib.parse.urlencode(q)
    if a.dry_run:
        print(f"PLAN  one USGS NAIP Imagery export, {px} by {px} px at {a.mpp} m per pixel")
        print(f"  {url}")
        return 0
    data = read_input(a, url)
    if not data.startswith(b"\xff\xd8"):
        print("FAIL  the service did not return a JPEG. Nothing written")
        return 1
    if jpeg_size(data) != (px, px):
        print(f"FAIL  the image is {jpeg_size(data)}, the box needs {px} by {px}. Nothing written")
        return 1
    cp = a.copyright if a.from_file else service_copyright(NAIP)
    acquired = ([a.acquired] if a.acquired else []) if a.from_file else naip_dates(b)
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "imagery.jpg"), "wb").write(data)
    out = dict(kind="imagery", file="imagery.jpg", E0=b["E0"], N0=b["N0"], E1=b["E1"], N1=b["N1"], px=[px, px],
               source=src(a, "usgs-naip", "NAIP aerial imagery (USDA National Agriculture Imagery Program)",
                          "U.S. Geological Survey, The National Map, with the U.S. Department of Agriculture",
                          "Public domain (USGS and USDA). Credit: USGS, USDA, The National Map", NAIP, cp, f"aerial photograph, {a.mpp} m per pixel",
                          acquired=", ".join(acquired) or "not given by the service"))
    json.dump(out, open(os.path.join(a.out, "imagery.json"), "w", encoding="utf-8"), indent=1)
    print(f"Wrote imagery.jpg and imagery.json: {px} by {px} px, {len(data) // 1024} KB. Credit: USGS, USDA, The National Map")
    return 0


def paths(a):
    b = box(a, 5)
    corners = [ML.from_utm(x, y, b["zone"], b["south"]) for x in (b["E0"] - 100, b["E1"] + 100) for y in (b["N0"] - 100, b["N1"] + 100)]
    s, n = min(c[0] for c in corners), max(c[0] for c in corners)
    w, e = min(c[1] for c in corners), max(c[1] for c in corners)
    bb = f"{s:.5f},{w:.5f},{n:.5f},{e:.5f}"
    ql = f'[out:json][timeout:60];(way["highway"]({bb});way["natural"="water"]({bb}););out geom;'
    if a.dry_run:
        print("PLAN  one Overpass query for OpenStreetMap paths, roads, and water (ODbL 1.0)")
        print(f"  {OVERPASS[0]}  {ql}")
        return 0
    raw = None
    if a.from_file:
        raw = read_input(a, None)
    else:
        for url in OVERPASS:
            try:
                raw = get(url, urllib.parse.urlencode({"data": ql}).encode())
                break
            except Exception as ex:  # noqa: BLE001
                print(f"NOTE  {urllib.parse.urlparse(url).hostname} did not answer ({str(ex)[:80]})")
        if raw is None:
            print("FAIL  no Overpass server answered. Nothing written. Build the map without the paths layer, or try later")
            return 1
    try:
        d = json.loads(raw.decode("utf-8"))
    except ValueError:
        print("FAIL  the answer is not Overpass JSON. Nothing written")
        return 1
    lines, areas = [], []
    for el in d.get("elements", []):
        if el.get("type") != "way" or not el.get("geometry"):
            continue
        t = el.get("tags", {})
        pts = []
        for g in el["geometry"]:
            x, y, _ = ML.to_utm(g["lat"], g["lon"], b["zone"])
            pts.append([round(x, 1), round(y, 1)])
        if not any(b["E0"] - 100 <= x <= b["E1"] + 100 and b["N0"] - 100 <= y <= b["N1"] + 100 for x, y in pts):
            continue
        f = dict(id=f"way/{el['id']}", cls=t.get("highway") or t.get("natural", ""), name=t.get("name", ""), pts=pts)
        (areas if t.get("natural") == "water" else lines).append(f)
    cp = a.copyright if a.from_file else (d.get("osm3s") or {}).get("copyright", "")
    out = dict(kind="paths", lines=lines, areas=areas,
               source=src(a, "osm", "OpenStreetMap paths, roads, and water", "OpenStreetMap contributors",
                          "Open Database License (ODbL) 1.0. Credit: Map data from OpenStreetMap", OSM_COPY, cp,
                          "paths, roads, and water outlines", license_url=ODBL,
                          share_alike="This extract is a derivative database. Shared, it stays under the ODbL."))
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "paths.json"), "w", encoding="utf-8"), separators=(",", ":"))
    print(f"Wrote paths.json: {len(lines)} lines, {len(areas)} water areas. Credit: Map data from OpenStreetMap, ODbL 1.0")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("layer", choices=("elevation", "imagery", "paths"))
    ap.add_argument("--center", required=True)
    ap.add_argument("--size", type=int, default=1200)
    ap.add_argument("--out", required=True)
    ap.add_argument("--step", type=int, default=5)
    ap.add_argument("--mpp", type=float, default=1.0)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--from-file")
    ap.add_argument("--retrieved")
    ap.add_argument("--copyright")
    ap.add_argument("--license")
    ap.add_argument("--publisher")
    ap.add_argument("--acquired")
    ap.add_argument("--service-file", action="store_true", help="the file was saved from the service this layer names")
    a = ap.parse_args()
    if a.from_file and not (a.license and a.copyright is not None and a.retrieved):
        print("FAIL  --from-file needs --license, --copyright, and --retrieved. A file is never called public domain unless its license says so")
        return 1
    if a.step not in (1, 2, 5, 10):
        print("FAIL  --step is 1, 2, 5, or 10 m")
        return 1
    try:
        return {"elevation": elevation, "imagery": imagery, "paths": paths}[a.layer](a)
    except (RuntimeError, ValueError, OSError) as ex:
        print(f"FAIL  {ex}. Nothing written")
        return 1


if __name__ == "__main__":
    sys.exit(main())
