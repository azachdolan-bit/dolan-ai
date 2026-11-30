#!/usr/bin/env python3
"""Builds the trainer: one offline HTML file from a part spec and the engine template beside this script.

The spec must pass parts_check.py at the model stage first. The page loads nothing from the network: the
renderer is the engine's own, and a content security policy blocks every fetch at run time.

Usage: python3 build_trainer.py <spec.json> --out <folder> [--label] [--source-dir <folder>]
Writes <folder>/<spec title>.html and prints its path. Exit 0 = built.
"""
import argparse
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import parts_check  # noqa: E402

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
KEEP = ("id", "name", "group", "function", "kind", "source", "locator", "evidence", "note", "facts", "color", "explode", "shapes")


def page(spec, label=False):
    eng = open(os.path.join(HERE, "engine.html"), encoding="utf-8").read()
    data = {
        "title": spec["title"],
        "sources": [{k: s.get(k, "") for k in ("id", "title", "publisher", "date", "license", "url", "invented")} for s in spec["sources"]],
        "groups": spec["groups"],
        "parts": [{k: p[k] for k in KEEP if k in p} for p in spec["parts"]],
    }
    if spec.get("warnings"):
        data["warnings"] = spec["warnings"]
    if spec.get("gaps"):
        data["gaps"] = spec["gaps"]
    if spec.get("views"):
        data["views"] = spec["views"]
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    blob = blob.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    out = eng.replace("__TITLE__", html.escape(spec["title"]))
    out = out.replace("__SPEC__", blob)
    out = out.replace('"__LABEL__"', json.dumps(LABEL if label else ""))
    return out


def safe_name(t):
    return re.sub(r'[<>:"/\\|?*]+', " ", t).strip() or "trainer"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", action="store_true")
    ap.add_argument("--source-dir")
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    errs = parts_check.check(spec, os.path.dirname(os.path.abspath(a.spec)), "model", a.source_dir)
    if errs:
        for w, m in errs:
            print(f"FAIL  {w}: {m}")
        print("Not built. Run parts_check.py and fix the part list first")
        return 1
    if not any(p.get("shapes") for p in spec.get("parts", [])):
        print("Not built. No part has a shape yet")
        return 1
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(os.path.abspath(a.out), safe_name(spec["title"]) + ".html")
    open(path, "w", encoding="utf-8", newline="\n").write(page(spec, a.label))
    print(f"Built {path} ({os.path.getsize(path) // 1024} KB, {len(spec['parts'])} parts)")
    print("Next: trainer_check.py on this file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
