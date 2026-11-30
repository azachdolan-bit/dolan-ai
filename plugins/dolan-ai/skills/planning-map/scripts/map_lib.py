#!/usr/bin/env python3
"""Shared code for planning-map: UTM (WGS84 and NAD83, which differ by under 2 m here), the U.S. National Grid
(FGDC-STD-011-2001), a reader for uncompressed 32 bit float TIFF, bilinear elevation, route measures, and the plan gate.
Standard library only."""
import json
import math
import os
import re
import struct

A = 6378137.0
FL = 1 / 298.257223563
E2 = FL * (2 - FL)
EP2 = E2 / (1 - E2)
K0 = 0.9996
BANDS = "CDEFGHJKLMNPQRSTUVWX"
COLSETS = ("STUVWXYZ", "ABCDEFGH", "JKLMNPQR")
ROWS = "ABCDEFGHJKLMNPQRSTUV"
MAX_SIDE_M = 3000
CAP = 20 * 1024 * 1024
STEEP = ("5", "8.33", "10", "12.5")   # 1:20, 1:12, 1:10, 1:8


# ---------- projection and grid ----------
def zone_of(lon):
    return int((lon + 180) // 6) + 1


def band_of(lat):
    return BANDS[min(19, max(0, int((lat + 80) // 8)))]


def to_utm(lat, lon, zone=None):
    zone = zone or zone_of(lon)
    lon0 = math.radians((zone - 1) * 6 - 180 + 3)
    p, l = math.radians(lat), math.radians(lon)
    n = A / math.sqrt(1 - E2 * math.sin(p) ** 2)
    t = math.tan(p) ** 2
    c = EP2 * math.cos(p) ** 2
    a = math.cos(p) * (l - lon0)
    m = A * ((1 - E2 / 4 - 3 * E2 ** 2 / 64 - 5 * E2 ** 3 / 256) * p
             - (3 * E2 / 8 + 3 * E2 ** 2 / 32 + 45 * E2 ** 3 / 1024) * math.sin(2 * p)
             + (15 * E2 ** 2 / 256 + 45 * E2 ** 3 / 1024) * math.sin(4 * p)
             - (35 * E2 ** 3 / 3072) * math.sin(6 * p))
    x = K0 * n * (a + (1 - t + c) * a ** 3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * EP2) * a ** 5 / 120) + 500000
    y = K0 * (m + n * math.tan(p) * (a * a / 2 + (5 - t + 9 * c + 4 * c * c) * a ** 4 / 24
                                       + (61 - 58 * t + t * t + 600 * c - 330 * EP2) * a ** 6 / 720))
    if lat < 0:
        y += 10000000
    return x, y, zone


def from_utm(x, y, zone, south=False):
    x -= 500000
    if south:
        y -= 10000000
    mu = (y / K0) / (A * (1 - E2 / 4 - 3 * E2 ** 2 / 64 - 5 * E2 ** 3 / 256))
    e1 = (1 - math.sqrt(1 - E2)) / (1 + math.sqrt(1 - E2))
    p1 = (mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu) + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu)
          + (151 * e1 ** 3 / 96) * math.sin(6 * mu) + (1097 * e1 ** 4 / 512) * math.sin(8 * mu))
    n1 = A / math.sqrt(1 - E2 * math.sin(p1) ** 2)
    t1 = math.tan(p1) ** 2
    c1 = EP2 * math.cos(p1) ** 2
    r1 = A * (1 - E2) / (1 - E2 * math.sin(p1) ** 2) ** 1.5
    d = x / (n1 * K0)
    lat = p1 - (n1 * math.tan(p1) / r1) * (d * d / 2 - (5 + 3 * t1 + 10 * c1 - 4 * c1 * c1 - 9 * EP2) * d ** 4 / 24
                                          + (61 + 90 * t1 + 298 * c1 + 45 * t1 * t1 - 252 * EP2 - 3 * c1 * c1) * d ** 6 / 720)
    lon = (d - (1 + 2 * t1 + c1) * d ** 3 / 6 + (5 - 2 * c1 + 28 * t1 - 3 * c1 * c1 + 8 * EP2 + 24 * t1 * t1) * d ** 5 / 120) / math.cos(p1)
    return math.degrees(lat), (zone - 1) * 6 - 180 + 3 + math.degrees(lon)


def usng(x, y, zone, band, digits=10):
    """The USNG reference of a UTM point, truncated (never rounded) to the digits asked for."""
    col = COLSETS[zone % 3][int(x // 100000) - 1]
    r = int(y // 100000) % 20
    if zone % 2 == 0:
        r = (r + 5) % 20
    half = digits // 2
    e = int(math.floor(x % 100000)) // 10 ** (5 - half)
    n = int(math.floor(y % 100000)) // 10 ** (5 - half)
    return f"{zone}{band} {col}{ROWS[r]} {e:0{half}d} {n:0{half}d}"


def parse_usng(text, zone, near_n):
    """A typed USNG reference (with or without zone and spaces) to the UTM center of the square it names.
    near_n is a northing in the map, used to pick the right 2,000 km cycle of the row letters. None if it does not parse."""
    t = re.sub(r"\s+", "", text.upper())
    m = re.search(r"(?:(\d{1,2})([C-HJ-NP-X]))?([A-HJ-NP-Z])([A-HJ-NP-V])(\d{2,10})", t)
    if not m or len(m.group(5)) % 2:
        return None
    z = int(m.group(1)) if m.group(1) else zone
    if z != zone:
        return None
    cset = COLSETS[z % 3]
    if m.group(3) not in cset:
        return None
    e100 = (cset.index(m.group(3)) + 1) * 100000
    r = ROWS.index(m.group(4))
    if z % 2 == 0:
        r = (r - 5) % 20
    cyc = near_n // 2000000
    best = None
    for k in (cyc - 1, cyc, cyc + 1):
        n100 = (k * 20 + r) * 100000
        if best is None or abs(n100 + 50000 - near_n) < abs(best + 50000 - near_n):
            best = n100
    digs = m.group(5)
    half = len(digs) // 2
    unit = 10 ** (5 - half)
    e = e100 + int(digs[:half]) * unit + unit / 2
    n = best + int(digs[half:]) * unit + unit / 2
    return (e, n)


def usng_at(x, y, zone, digits=10, south=False):
    """The USNG reference with the band letter of the point's own latitude."""
    return usng(x, y, zone, band_of(from_utm(x, y, zone, south)[0]), digits)


LATLON = re.compile(r"(-?\d{1,2}\.\d{3,})\s*[, ]\s*(-?\d{1,3}\.\d{3,})")


def usng_digits(text):
    t = re.sub(r"\s+", "", text.upper())
    m = re.search(r"[A-HJ-NP-Z][A-HJ-NP-V](\d{2,10})", t)
    return len(m.group(1)) if m else 0


# ---------- data ----------
def read_tiff_f32(data):
    """Width, height, and the values (row 0 north) of an uncompressed single band 32 bit float TIFF."""
    bo = {b"II": "<", b"MM": ">"}.get(data[:2])
    if not bo or struct.unpack(bo + "H", data[2:4])[0] != 42:
        raise ValueError("not a classic TIFF")
    off = struct.unpack(bo + "I", data[4:8])[0]
    count = struct.unpack(bo + "H", data[off:off + 2])[0]
    size = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 11: 4, 12: 8, 16: 8}
    code = {1: "B", 3: "H", 4: "I", 11: "f", 12: "d"}
    tags = {}
    for i in range(count):
        e = off + 2 + i * 12
        tag, typ, cnt = struct.unpack(bo + "HHI", data[e:e + 8])
        nb = size.get(typ, 1) * cnt
        p = e + 8 if nb <= 4 else struct.unpack(bo + "I", data[e + 8:e + 12])[0]
        if typ in code:
            tags[tag] = list(struct.unpack(bo + code[typ] * cnt, data[p:p + nb]))
    w, h = tags[256][0], tags[257][0]
    if tags.get(259, [1])[0] != 1:
        raise ValueError("the TIFF is compressed. Ask the service for compression=None")
    if tags.get(258, [32])[0] != 32 or tags.get(339, [3])[0] != 3:
        raise ValueError("the TIFF is not 32 bit float")
    if 273 in tags:
        vals = []
        for so, sc in zip(tags[273], tags[279]):
            vals.extend(struct.unpack(bo + "f" * (sc // 4), data[so:so + sc]))
        return w, h, vals[:w * h]
    tw, th = tags[322][0], tags[323][0]
    grid = [0.0] * (w * h)
    across = (w + tw - 1) // tw
    for k, to in enumerate(tags[324]):
        t = struct.unpack(bo + "f" * (tw * th), data[to:to + tw * th * 4])
        r0, c0 = (k // across) * th, (k % across) * tw
        for r in range(th):
            if r0 + r >= h:
                break
            for c in range(tw):
                if c0 + c < w:
                    grid[(r0 + r) * w + c0 + c] = t[r * tw + c]
    return w, h, grid


def z_at(el, x, y):
    """Bilinear elevation in meters at UTM x, y, or None outside the grid."""
    fx, fy = (x - el["E0"]) / el["step"], (y - el["N0"]) / el["step"]
    nx, ny = el["nx"], el["ny"]
    if fx < 0 or fy < 0 or fx > nx - 1 or fy > ny - 1:
        return None
    i, j = min(int(fx), nx - 2), min(int(fy), ny - 2)
    u, v = fx - i, fy - j
    z = el["z_dm"]
    a, b = z[j * nx + i], z[j * nx + i + 1]
    c, d = z[(j + 1) * nx + i], z[(j + 1) * nx + i + 1]
    return ((a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v) / 10.0


def resample(pts, s):
    """Points every s meters along the polyline, corners included."""
    out = [tuple(pts[0])]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        k = max(1, math.ceil(L / s - 1e-9))
        for i in range(1, k + 1):
            out.append((x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k))
    return out


def route_measures(el, pts):
    """Length, climb, descent, max grade, and steep lengths (references/spec.md, Route measures)."""
    s = el["step"] / 2
    sm = resample(pts, s)
    dist = [0.0]
    for (x0, y0), (x1, y1) in zip(sm, sm[1:]):
        dist.append(dist[-1] + math.hypot(x1 - x0, y1 - y0))
    zs = [z_at(el, x, y) for x, y in sm]
    zs = [z if z is not None else 0.0 for z in zs]
    climb = sum(max(0.0, b - a) for a, b in zip(zs, zs[1:]))
    descent = sum(max(0.0, a - b) for a, b in zip(zs, zs[1:]))
    win = el["step"] * 2
    steep = {k: 0.0 for k in STEEP}
    mg = 0.0
    j = 0
    for i in range(len(sm)):
        while j < len(sm) and dist[j] - dist[i] < win - 1e-6:
            j += 1
        if j >= len(sm):
            break
        g = abs(zs[j] - zs[i]) / (dist[j] - dist[i]) * 100
        mg = max(mg, g)
        seg = dist[i + 1] - dist[i] if i + 1 < len(sm) else 0
        for k in STEEP:
            if g > float(k):
                steep[k] += seg
    return {"length": dist[-1], "climb": climb, "descent": descent, "max_grade": mg,
            "steep": steep, "z_start": zs[0], "z_end": zs[-1], "z_min": min(zs), "z_max": max(zs)}


def area_m2(pts):
    s = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        s += x0 * y1 - x1 * y0
    return abs(s) / 2


# ---------- plan gate ----------
DASH = re.compile("[" + chr(8211) + chr(8212) + "]")
KINDS = ("points", "routes", "areas")
MINPTS = {"points": 1, "routes": 2, "areas": 3}
SRC_KEYS = ("id", "title", "publisher", "license", "url", "retrieved", "supplies")


def load_layers(plan, base):
    out = {}
    for k in ("elevation", "imagery", "paths"):
        p = (plan.get("data") or {}).get(k)
        if p:
            fp = os.path.join(base, p)
            out[k] = (fp, json.load(open(fp, encoding="utf-8")) if os.path.exists(fp) else None)
    return out


def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if not L else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def check(plan, base):
    """Every problem with the plan and its data files, as (where, message). Empty = passes."""
    errs = []

    def bad(w, m):
        errs.append((w, m))

    if plan.get("schema") != 1:
        bad("plan", "schema must be 1")
    if not str(plan.get("title", "")).strip():
        bad("plan", "no title")
    if plan.get("contour_m") not in (1, 2, 5, 10, 20):
        bad("plan", "contour_m must be 1, 2, 5, 10, or 20")
    if not isinstance(plan.get("pace_min_per_km"), (int, float)) or plan["pace_min_per_km"] <= 0:
        bad("plan", "pace_min_per_km must be above 0")
    if "course_note" in plan and not isinstance(plan["course_note"], bool):
        bad("plan", "course_note is true or false")
    for t in [plan.get("title", ""), plan.get("purpose", "")] + list(plan.get("notes") or []):
        if DASH.search(str(t)):
            bad("plan", "em or en dash in the title, purpose, or notes")
    layers = load_layers(plan, base)
    if "elevation" not in layers:
        bad("data", "no elevation layer. Every map has a terrain base")
        return errs
    for k, (fp, d) in layers.items():
        if d is None:
            bad(k, f"data file not found: {fp}")
            continue
        if d.get("kind") != k:
            bad(k, f"the file is not a {k} file")
        s = d.get("source") or {}
        for key in SRC_KEYS:
            if not str(s.get(key, "")).strip():
                bad(k, f"source record has no {key}" + (". A layer with no license line cannot go on the map" if key == "license" else ""))
        lic = str(s.get("license", ""))
        if k == "paths" and "ODbL" not in lic:
            bad(k, "an OpenStreetMap layer must carry the ODbL license line")
        if k in ("elevation", "imagery") and "openstreetmap" in str(s.get("url", "")).lower():
            bad(k, "elevation and imagery come from USGS")
        if os.path.getsize(fp) > CAP:
            bad(k, "the data file is over 20 MB")
    if errs:
        return errs
    el = layers["elevation"][1]
    if len(el.get("z_dm", [])) != el["nx"] * el["ny"]:
        bad("elevation", "z_dm does not hold nx times ny values")
        return errs
    X0, Y0 = el["E0"], el["N0"]
    X1, Y1 = X0 + (el["nx"] - 1) * el["step"], Y0 + (el["ny"] - 1) * el["step"]
    if max(X1 - X0, Y1 - Y0) > MAX_SIDE_M:
        bad("elevation", "the area is over 3 km a side. Split it into separate maps")
    if "imagery" in layers:
        im = layers["imagery"][1]
        if im["E0"] > X0 + 1 or im["N0"] > Y0 + 1 or im["E1"] < X1 - 1 or im["N1"] < Y1 - 1:
            bad("imagery", "the imagery does not cover the elevation box. Fetch both with the same center and size")
        if not os.path.exists(os.path.join(os.path.dirname(layers["imagery"][0]), im.get("file", ""))):
            bad("imagery", "the image file named in imagery.json is missing")
    paths = layers.get("paths", (None, None))[1]
    feats = {}
    if paths:
        for f in paths.get("lines", []) + paths.get("areas", []):
            feats[f["id"]] = f
    ids = set()
    ovs = plan.get("overlays") or {}
    for kind in KINDS:
        for o in ovs.get(kind, []):
            oid = str(o.get("id", ""))
            if not re.fullmatch(r"[a-z0-9_]+", oid):
                bad(oid or kind, "id must be lower case letters, digits, and underscores")
            if oid in ids:
                bad(oid, "duplicate id")
            ids.add(oid)
            if not str(o.get("name", "")).strip():
                bad(oid, "no name")
            for t in (o.get("name", ""), o.get("note", "")):
                if DASH.search(str(t)):
                    bad(oid, "em or en dash in the name or note")
            pts = o.get("pts") or []
            if len(pts) < MINPTS[kind] or (kind == "points" and len(pts) != 1):
                bad(oid, f"{kind} need {'exactly one' if kind == 'points' else 'at least ' + str(MINPTS[kind])} coordinate")
                continue
            ok = True
            for p in pts:
                if not (isinstance(p, list) and len(p) == 2 and all(isinstance(v, (int, float)) for v in p)):
                    bad(oid, "a coordinate is not [E, N]")
                    ok = False
                    break
                if not (X0 <= p[0] <= X1 and Y0 <= p[1] <= Y1):
                    bad(oid, f"coordinate {p} is outside the elevation grid")
                    ok = False
            b = o.get("basis")
            if not isinstance(b, dict):
                bad(oid, "no basis. Name where it came from: user, layer, or drawn")
                continue
            if DASH.search(str(b.get("given", ""))):
                bad(oid, "em or en dash in the basis words")
            if b.get("kind") == "user":
                g = str(b.get("given", "")).strip()
                ll = LATLON.search(g)
                nd = usng_digits(g)
                if not g:
                    bad(oid, "a user basis needs the user's words in given")
                elif kind != "points":
                    bad(oid, "a user basis places one point. A route or area the user described is drawn, with the words in given")
                elif nd and nd < 6:
                    bad(oid, f"the reference {g} names a square larger than 100 m. Ask the user for at least 6 digits, or draw it")
                elif nd and ok:
                    pp = parse_usng(g, el["crs"]["zone"], pts[0][1])
                    tol = 10 ** (5 - nd // 2) / 2 + 10
                    if pp is None or math.hypot(pp[0] - pts[0][0], pp[1] - pts[0][1]) > tol:
                        bad(oid, f"the USNG reference the user gave ({g}) does not land within {tol:.0f} m of the point")
                elif ll and ok:
                    x, y, _ = to_utm(float(ll.group(1)), float(ll.group(2)), el["crs"]["zone"])
                    if math.hypot(x - pts[0][0], y - pts[0][1]) > 10:
                        bad(oid, f"the latitude and longitude the user gave ({g}) do not land within 10 m of the point")
                elif ok:
                    bad(oid, "a user basis needs a USNG reference or a latitude and longitude in the user's words. A place described in words is drawn, with the words in given")
            elif b.get("kind") == "layer":
                if not paths:
                    bad(oid, "a layer basis names a layer this plan does not carry")
                elif b.get("source") != paths["source"]["id"] or b.get("feature") not in feats:
                    bad(oid, f"layer feature {b.get('feature')} is not in {b.get('source')}")
                elif ok:
                    fp = feats[b["feature"]]["pts"]
                    for p in pts:
                        dmin = min([math.hypot(p[0] - q[0], p[1] - q[1]) for q in fp] +
                                   [seg_dist(p, a, c) for a, c in zip(fp, fp[1:])])
                        if dmin > 25:
                            bad(oid, f"a point lies {dmin:.0f} m from feature {b['feature']}. The limit is 25 m")
                            break
            elif b.get("kind") != "drawn":
                bad(oid, "basis kind must be user, layer, or drawn")
    return errs
