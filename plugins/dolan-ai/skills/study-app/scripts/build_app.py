#!/usr/bin/env python3
"""Builds the study app from a content spec that passes digest_check.py: one folder that installs to a phone's Home
Screen and works offline (index.html with the engine and the content, manifest.webmanifest, sw.js with a cache id
taken from the content, and two icons). Refuses a spec that fails the gate. Prints the cache id, which live_check.py
looks for after a deploy.

Usage: python3 build_app.py <spec.json> --source-dir <topic folder> --out <folder> [--prior <earlier spec>] [--label]
       [--theme "#2f6f73"] [--shared]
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
    a = ap.parse_args()
    if not os.path.isfile(a.spec) or not os.path.isdir(a.source_dir) or not re.fullmatch(r"#[0-9a-fA-F]{6}", a.theme):
        print("usage: build_app.py <spec.json> --source-dir <topic folder> --out <folder> [--label] [--theme #rrggbb]")
        return 2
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
        "gaps": spec.get("gaps", []), "label": LABEL if a.label else "", "units": [],
    }
    for u in spec["units"]:
        cu = {"id": u["id"], "title": u["title"], "line": u.get("line", ""), "cards": [], "drills": []}
        for c in u["cards"]:
            where = "; ".join(f"{titles[q['source']]}, {loc.split(': ', 1)[1]}" for q, loc in zip(L.quotes_of(c), located.get(c["id"], [])))
            cu["cards"].append({k: v for k, v in {"id": c["id"], "body": c["body"], "as_of": c.get("as_of"), "where": where}.items() if v})
        for d in u["drills"]:
            qs = L.quotes_of(d)
            where = "; ".join(f"{titles[q['source']]}, {loc.split(': ', 1)[1]}" for q, loc in zip(qs, located.get(d["id"], [])))
            x = {k: d[k] for k in ("id", "type", "prompt", "text", "options", "answer", "pairs", "steps") if k in d}
            x["quotes"] = [{"text": q["text"]} for q in qs]
            x["where"] = where
            cu["drills"].append(x)
        content["units"].append(cu)
    data = json.dumps(content, ensure_ascii=False, separators=(",", ":"))
    cache = f"{content['slug']}-{hashlib.sha256((data + a.theme + str(a.label)).encode()).hexdigest()[:10]}"
    eng = open(os.path.join(HERE, "engine.html"), encoding="utf-8").read()
    page = (eng.replace("__CONTENT__", data.replace("</", "<\\/"))
            .replace("__TITLE__", re.sub(r"[<>&]", "", spec["title"]))
            .replace("__THEME_DARK__", lighter(a.theme)).replace("__THEME__", a.theme)
            .replace("__LABEL_META__", f'<meta name="ai-assistance" content="{LABEL}">' if a.label else ""))
    out = os.path.join(a.out, content["slug"])
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page)
    manifest = {"name": spec["title"], "short_name": spec.get("short_name") or spec["title"][:12], "start_url": "./", "scope": "./",
                "display": "standalone", "background_color": "#f7f5f1", "theme_color": a.theme,
                "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                          {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]}
    json.dump(manifest, open(os.path.join(out, "manifest.webmanifest"), "w", encoding="utf-8"), indent=1)
    files = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png"]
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
