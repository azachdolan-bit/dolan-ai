#!/usr/bin/env python3
"""Builds the study app from a content spec that passes digest_check.py: one folder that installs to a phone's Home
Screen and works offline (index.html with the engine and the content, manifest.webmanifest, sw.js with a cache id
taken from the content, two icons, the pictures, and the typeface when one is given). Refuses a spec that fails the gate. Prints the cache id, which live_check.py
looks for after a deploy.

Usage: python3 build_app.py <spec.json> --source-dir <topic folder> --out <folder> [--prior <earlier spec>] [--label]
       [--theme "#2f6f73"] [--shared] [--font <folder>]
--font names a folder with text.woff2, optional text-bold.woff2 and display.woff2, and the typeface's license file
(a name starting OFL or LICENSE). All of them ship inside the app, so it looks the same with no signal.
Exit 0 = built, 1 = refused, 2 = usage.
"""
import argparse
import colorsys
import hashlib
import json
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import study_lib as L  # noqa: E402

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "study"


def lighter(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l_, s = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, min(0.78, l_ + 0.3), s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def png(size, hexc):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    inner = tuple(min(255, c + 70) for c in (r, g, b))
    lo, hi = size * 3 // 10, size * 7 // 10
    rows = b"".join(b"\x00" + b"".join(bytes(inner if lo <= x < hi and lo <= y < hi else (r, g, b)) for x in range(size)) for y in range(size))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")


def typeface(folder):
    """Return ({shipped name: source path}, css, variables) for a typeface folder, or a string saying what is wrong."""
    have = {f.lower(): os.path.join(folder, f) for f in os.listdir(folder)} if os.path.isdir(folder) else {}
    if "text.woff2" not in have:
        return f"{folder} has no text.woff2"
    lic = next((p for f, p in sorted(have.items()) if f.startswith(("ofl", "license"))), None)
    if not lic:
        return f"{folder} has no license file (a name starting OFL or LICENSE)"
    files, css = {}, ""
    for f, fam, weight in (("text.woff2", "AppText", "400"), ("text-bold.woff2", "AppText", "600 700"), ("display.woff2", "AppDisplay", "400 700")):
        if f not in have:
            continue
        if open(have[f], "rb").read(4) != b"wOF2":
            return f"{f} is not a WOFF2 font"
        files["fonts/" + f] = have[f]
        css += f'@font-face {{ font-family: "{fam}"; font-weight: {weight}; font-display: swap; src: url("fonts/{f}") format("woff2"); }}\n'
    files["fonts/LICENSE.txt"] = lic
    fb = '"AppText", system-ui, sans-serif'
    return files, css, (fb, f'"AppDisplay", {fb}' if "display.woff2" in have else "var(--fb)")


def main():
    for s in (sys.stdout, sys.stderr):  # Windows consoles default to a code page that cannot print every character
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--source-dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--prior")
    ap.add_argument("--label", action="store_true")
    ap.add_argument("--shared", action="store_true")
    ap.add_argument("--theme", default="#2f6f73")
    ap.add_argument("--font")
    a = ap.parse_args()
    if not os.path.isfile(a.spec) or not os.path.isdir(a.source_dir) or not re.fullmatch(r"#[0-9a-fA-F]{6}", a.theme):
        print("usage: build_app.py <spec.json> --source-dir <topic folder> --out <folder> [--label] [--theme #rrggbb] [--font <folder>]")
        return 2
    face = typeface(a.font) if a.font else ({}, "", None)
    if isinstance(face, str):
        print(f"REFUSED: {face}.")
        return 1
    ship, font_css, font_vars = face
    ship = dict(ship)
    spec = L.load(a.spec)
    probs, located = L.check(spec, a.source_dir, L.load(a.prior) if a.prior else None, True if a.shared else None)
    if probs:
        print(f"REFUSED: the spec fails digest_check.py with {len(probs)} problems. Run it and fix the spec.")
        for p in probs[:10]:
            print(f"  {p}")
        return 1
    titles = {s["key"]: s.get("title", s["file"]) for s in spec["sources"]}
    content = {
        "title": spec["title"], "slug": slugify(spec.get("short_name") or spec["title"]),
        "ranks": spec.get("ranks") or ["Learner", "Practiced", "Expert"],
        "final": spec.get("final") or {"per_unit": 2},
        "sources": [{"title": s.get("title", s["file"]), "date": s.get("date", ""), "rights": s.get("rights", "")} for s in spec["sources"]],
        "goal": spec.get("goal") or 15, "test_date": spec.get("test_date", ""),
        "gaps": spec.get("gaps", []), "label": LABEL if a.label else "", "units": [],
    }
    for u in spec["units"]:
        cu = {"id": u["id"], "title": u["title"], "line": u.get("line", ""), "cards": [], "drills": []}
        for c in u["cards"]:
            where = "; ".join(dict.fromkeys(f"{titles[q['source']]}, {loc.split(': ', 1)[1]}" for q, loc in zip(L.quotes_of(c), located.get(c["id"], []))))
            cu["cards"].append({k: v for k, v in {"id": c["id"], "body": c["body"], "key": c["key"], "as_of": c.get("as_of"), "group": c.get("group"),
                                                      "list": c.get("list"), "compare": c.get("compare"), "picture": c.get("picture"), "where": where}.items() if v})
        for d in u["drills"]:
            qs = L.quotes_of(d)
            where = "; ".join(dict.fromkeys(f"{titles[q['source']]}, {loc.split(': ', 1)[1]}" for q, loc in zip(qs, located.get(d["id"], []))))
            x = {k: d[k] for k in ("id", "type", "prompt", "text", "options", "answer", "pairs", "steps", "bins", "items", "why", "not", "speed", "picture") if k in d}
            x["quotes"] = [{"text": q["text"]} for q in qs]
            x["where"] = where
            cu["drills"].append(x)
        content["units"].append(cu)
    content["pictures"] = []
    for p in spec.get("pictures") or []:
        e = {"id": p["id"], "name": p["name"]}
        if p.get("file"):
            path = os.path.join(a.source_dir, p["file"])
            e["src"] = f"img/{p['id']}.{L.image_kind(path)}"
            e["credit"] = f"{p['author']}, {p['license']}"
            ship[e["src"]] = path
        content["pictures"].append(e)
    blobs = {n: open(p, "rb").read() for n, p in ship.items()}
    data = json.dumps(content, ensure_ascii=False, separators=(",", ":"))
    cache = f"{content['slug']}-"
    eng = open(os.path.join(HERE, "engine.html"), encoding="utf-8").read()
    h = hashlib.sha256((data + a.theme + str(a.label) + eng).encode())
    for n in sorted(blobs):
        h.update(n.encode() + blobs[n])
    cache += h.hexdigest()[:10]
    page = (eng.replace("__CONTENT__", data.replace("</", "<\\/"))
            .replace("__TITLE__", re.sub(r"[<>&]", "", spec["title"]))
            .replace("/*__FONT_FACE__*/", font_css.strip())
            .replace("__THEME_DARK__", lighter(a.theme)).replace("__THEME__", a.theme)
            .replace("__LABEL_META__", f'<meta name="ai-assistance" content="{LABEL}">' if a.label else ""))
    if font_vars:
        page = re.sub(r"--fb: [^;]+;", lambda m: f"--fb: {font_vars[0]};", page, count=1)
        page = re.sub(r"--fd: [^;]+;", lambda m: f"--fd: {font_vars[1]};", page, count=1)
    out = os.path.join(a.out, content["slug"])
    os.makedirs(out, exist_ok=True)
    for n, blob in blobs.items():
        os.makedirs(os.path.dirname(os.path.join(out, n)), exist_ok=True)
        open(os.path.join(out, n), "wb").write(blob)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page)
    manifest = {"name": spec["title"], "short_name": spec.get("short_name") or spec["title"][:12], "start_url": "./", "scope": "./",
                "display": "standalone", "background_color": "#f7f5f1", "theme_color": a.theme,
                "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                          {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}
    json.dump(manifest, open(os.path.join(out, "manifest.webmanifest"), "w", encoding="utf-8"), indent=1)
    files = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png"] + sorted(blobs)
    sw = (f'const CACHE = "{cache}";\nconst FILES = {json.dumps(files)};\n'
          'self.addEventListener("install", (e) => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES))); });\n'
          'self.addEventListener("activate", (e) => e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())));\n'
          'self.addEventListener("fetch", (e) => { if (e.request.method !== "GET") return;\n'
          '  e.respondWith(fetch(e.request).then((r) => { const c = r.clone(); caches.open(CACHE).then((x) => x.put(e.request, c)); return r; })\n'
          '    .catch(() => caches.match(e.request, { ignoreSearch: true }).then((r) => r || caches.match("index.html")))); });\n')
    open(os.path.join(out, "sw.js"), "w", encoding="utf-8").write(sw)
    for n in (192, 512):
        open(os.path.join(out, f"icon-{n}.png"), "wb").write(png(n, a.theme))
    n_items = sum(1 for _ in L.items(spec))
    print(f"BUILT: {out}")
    print(f"  {len(content['units'])} units, {n_items} cards and drills, cache id {cache}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
