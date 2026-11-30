#!/usr/bin/env python3
"""The part list gate for object-trainer. Every part is researched and sourced before it is modeled.

Checks, for each part: a name the quoted evidence uses, a function whose words the evidence carries, a verbatim
quote found in the captured source file, a locator, a known source and group. With --stage model (the default),
every part also needs valid shapes. Sources need a title, a publisher, a license, and an address unless invented.

Usage: python3 parts_check.py <spec.json> [--stage list|model] [--table] [--source-dir <folder>]
Exit 0 = pass, 1 = fail, 2 = unreadable spec.
"""
import argparse
import json
import math
import os
import re
import sys

STOP = set("""a an the and or of to in on for by at as is are be been it its this that these those which who
with from into onto over under when where while you your yours them they their there here so than then also any
each one both either can may must shall should will would used use uses part parts""".split())
VIEWS = {"q", "front", "back", "left", "right", "top", "bottom"}
DASH = re.compile("[\u2013\u2014]")
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def norm_text(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace(" ", " ")
    return re.sub(r"\s+", " ", s).strip()


def stem(w):
    w = w.lower()
    for suf in ("ies", "es", "s", "ed", "ing"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            w = w[: -len(suf)] + ("y" if suf == "ies" else "")
            break
    return w[:-1] if len(w) > 3 and w.endswith("e") else w


def words(s):
    return [stem(w) for w in re.findall(r"[A-Za-z0-9]+", s) if w.lower() not in STOP]


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def vec(v, positive=False):
    return isinstance(v, list) and len(v) == 3 and all(num(x) for x in v) and (not positive or all(x > 0 for x in v))


def shape_errors(s):
    t = s.get("type")
    if t == "box":
        ok = vec(s.get("center")) and vec(s.get("size"), True) and (s.get("rot") is None or vec(s.get("rot")))
    elif t == "cyl":
        ok = vec(s.get("from")) and vec(s.get("to")) and s.get("from") != s.get("to") and num(s.get("r")) and s["r"] >= 0 \
            and (s.get("r2") is None or (num(s["r2"]) and s["r2"] >= 0)) and (s["r"] > 0 or (s.get("r2") or 0) > 0)
    elif t == "sphere":
        ok = vec(s.get("center")) and num(s.get("r")) and s["r"] > 0 and (s.get("scale") is None or vec(s.get("scale"), True))
    elif t == "ring":
        ok = vec(s.get("center")) and vec(s.get("axis")) and any(s["axis"]) and num(s.get("R")) and s["R"] > 0 and num(s.get("r")) and s["r"] > 0
    else:
        return f"unknown shape type '{t}' (box, cyl, sphere, ring)"
    return "" if ok else f"{t} shape has a missing, zero, or negative size or position"


STARTS = {}


def flat_source(raw):
    """The source as one normalized line, remembering where each original line started."""
    out, starts, pos = [], set(), 0
    for ln in raw.splitlines():
        n = norm_text(ln)
        if not n:
            continue
        if out:
            pos += 1
        starts.add(pos)
        out.append(n)
        pos += len(n)
    flat = " ".join(out)
    STARTS[flat] = starts
    return flat


def starts_sentence(ev, src):
    """The quote starts where a sentence, clause, or list item starts in the source, never mid sentence."""
    if not ev or not (ev[0].isupper() or ev[0].isdigit() or ev[0] in "(\"'"):
        return False
    i = src.find(ev)
    while i != -1:
        before = src[:i].rstrip()
        if not before or i in STARTS.get(src, ()) or before[-1] in ".:;!?)]#\"'":
            return True
        i = src.find(ev, i + 1)
    return False


def quote_errors(text, ev_raw, src, what, name=""):
    errs = []
    ev = norm_text(str(ev_raw))
    if src is not None and ev not in src:
        errs.append(f"{what}evidence is not a verbatim quote from the source file")
    elif src is not None and not starts_sentence(ev, src):
        errs.append(f"{what}evidence starts mid sentence. Quote from the start of the sentence, keeping every negation and condition")
    extra = [w for w in words(text) if w not in set(words(ev)) and w not in set(words(name))]
    if extra:
        errs.append(f"{what}the text says more than the evidence (not in the quote: {', '.join(extra)})")
    return errs


def check(spec, base, stage="model", source_dir=None):
    """Return a list of (where, message) failures."""
    errs = []
    E = lambda w, m: errs.append((w, m))
    for k in ("title", "sources", "groups", "parts"):
        if not spec.get(k):
            E("spec", f"missing {k}")
    if errs:
        return errs
    if DASH.search(spec["title"]):
        E("spec", "em or en dash in the title")
    texts = {}
    for s in spec["sources"]:
        sid = s.get("id") or "?"
        for k in ("id", "title", "publisher", "license", "file"):
            if not str(s.get(k, "")).strip():
                E(f"source {sid}", f"no {k}")
        if s.get("invented") is not True and not str(s.get("url", "")).startswith(("http://", "https://")):
            E(f"source {sid}", "a public source needs its address (url). A made up source needs \"invented\": true")
        f = s.get("file", "")
        path = f if os.path.isabs(f) else os.path.join(source_dir or base, f)
        if f and not os.path.exists(path):
            E(f"source {sid}", f"source file not found: {f}. Capture the source first")
        elif f:
            texts[sid] = flat_source(open(path, encoding="utf-8").read())
    sids = [s.get("id") for s in spec["sources"]]
    if len(set(sids)) != len(sids):
        E("sources", "duplicate source id")
    gids = [g.get("id") for g in spec["groups"]]
    if len(set(gids)) != len(gids):
        E("groups", "duplicate group id")
    for g in spec["groups"]:
        if not g.get("name") or not HEX.match(str(g.get("color", ""))):
            E(f"group {g.get('id')}", "needs a name and a #rrggbb color")
    parts = spec["parts"]
    if len(parts) < 4:
        E("spec", f"{len(parts)} parts. The quiz needs four or more")
    seen, names = set(), set()
    for p in parts:
        pid = p.get("id", "?")
        W = f"part {pid}"
        if not SLUG.match(str(pid)):
            E(W, "id must be lowercase letters, digits, and hyphens")
        if pid in seen:
            E(W, "duplicate part id")
        seen.add(pid)
        for k in ("name", "group", "function", "source", "locator", "evidence"):
            if not str(p.get(k, "")).strip():
                E(W, f"no {k}")
        if p.get("name", "").lower() in names:
            E(W, f"duplicate part name '{p.get('name')}'")
        names.add(p.get("name", "").lower())
        if p.get("group") and p["group"] not in gids:
            E(W, f"unknown group '{p['group']}'")
        if p.get("source") and p["source"] not in [s.get("id") for s in spec["sources"]]:
            E(W, f"unknown source '{p['source']}'")
        for k in ("name", "function", "evidence", "note", "locator"):
            if DASH.search(str(p.get(k, ""))):
                E(W, f"em or en dash in {k}. Rewrite it, or end the quote before the dash")
        ev = norm_text(str(p.get("evidence", "")))
        src = texts.get(p.get("source"))
        if not words(p.get("name", "")):
            E(W, "the name has no checkable words")
        if ev:
            for m in quote_errors(p.get("function", ""), ev, src, "", p.get("name", "")):
                E(W, m.replace("the text says", "the function says"))
        nev = norm_text(str(p.get("name_evidence", ""))) or ev
        if p.get("name_evidence"):
            for m in quote_errors("", nev, src, "name_evidence: "):
                E(W, m)
        miss = [w for w in words(p.get("name", "")) if w not in set(words(nev))]
        if ev and miss:
            E(W, f"the evidence does not use the name '{p.get('name')}' (missing: {', '.join(miss)}). Use the source's own name, or add name_evidence")
        if p.get("explode") is not None and not vec(p.get("explode")):
            E(W, "explode must be three numbers")
        if p.get("color") is not None and not HEX.match(str(p["color"])):
            E(W, "color must be #rrggbb")
        for i, f in enumerate(p.get("facts") or []):
            FW = f"{W} fact {i + 1}"
            if not all(str(f.get(k, "")).strip() for k in ("text", "locator", "evidence")):
                E(FW, "needs text, a locator, and evidence")
                continue
            if any(DASH.search(str(f[k])) for k in ("text", "locator", "evidence")):
                E(FW, "em or en dash")
            for m in quote_errors(f["text"], f["evidence"], src, ""):
                E(FW, m)
        modal = re.search(r"\b(shall|must)\b", ev, re.I)
        if p.get("kind") == "requirement" and modal and not re.search(r"\b(shall|must)\b", p.get("function", ""), re.I):
            E(W, f"a requirement line keeps the source's '{modal.group(1)}'")
        if p.get("kind") not in (None, "function", "requirement"):
            E(W, "kind must be function or requirement")
        if stage == "model":
            shapes = p.get("shapes") or []
            if not shapes:
                E(W, "no shapes. Model every part on the list")
            for s in shapes:
                m = shape_errors(s)
                if m:
                    E(W, m)
    for g in spec.get("gaps") or []:
        if not all(str(g.get(k, "")).strip() for k in ("name", "locator", "reason")):
            E("gaps", "every gap needs a name, a locator, and a reason")
        if any(DASH.search(str(g.get(k, ""))) for k in ("name", "locator", "reason")):
            E("gaps", "em or en dash in a gap")
    for i, w in enumerate(spec.get("warnings") or []):
        WW = f"warning {i + 1}"
        if not all(str(w.get(k, "")).strip() for k in ("text", "locator", "evidence")):
            E(WW, "needs text, a locator, and evidence")
            continue
        if any(DASH.search(str(w[k])) for k in ("text", "locator", "evidence")):
            E(WW, "em or en dash")
        wsrc = texts.get(w.get("source")) if w.get("source") else " | ".join(texts.values())
        for m in quote_errors(w["text"], w["evidence"], wsrc, ""):
            E(WW, m)
    for name, v in (spec.get("views") or {}).items():
        if name not in VIEWS:
            E("views", f"'{name}' has no button on the page. Use one of {', '.join(sorted(VIEWS))}")
        if not (isinstance(v, list) and len(v) == 2 and all(num(x) for x in v)):
            E("views", f"'{name}' must be two numbers, yaw and pitch in radians")
    used = {p.get("group") for p in parts}
    for g in gids:
        if g not in used:
            E(f"group {g}", "has no parts")
    return errs


def table(spec):
    rows = ["| Part | Group | What it does | Source, locator |", "|---|---|---|---|"]
    G = {g["id"]: g["name"] for g in spec["groups"]}
    for p in spec["parts"]:
        mark = " (requirement)" if p.get("kind") == "requirement" else ""
        rows.append(f"| {p.get('name')} | {G.get(p.get('group'), p.get('group'))} | {p.get('function')}{mark} | {p.get('source')}, {p.get('locator')} |")
    rows += ["", "Gaps (named in the source, not on the model):"]
    rows += [f"- {g.get('name')} ({g.get('locator')}): {g.get('reason')}" for g in spec.get("gaps") or []] or ["- none"]
    rows += ["", "Warnings (carried on the page):"]
    rows += [f"- {w.get('text')} ({w.get('locator')})" for w in spec.get("warnings") or []] or ["- none"]
    return "\n".join(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--stage", choices=("list", "model"), default="model")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--source-dir")
    a = ap.parse_args()
    try:
        spec = json.load(open(a.spec, encoding="utf-8"))
    except Exception as e:
        print(f"FAIL  cannot read {a.spec}: {e}")
        return 2
    errs = check(spec, os.path.dirname(os.path.abspath(a.spec)), a.stage, a.source_dir)
    if a.table:
        print(table(spec))
    for w, m in errs:
        print(f"FAIL  {w}: {m}")
    n = len(spec.get("parts", []))
    if errs:
        print(f"-> {len(errs)} problems. Fix the part list before {'modeling' if a.stage == 'list' else 'building'}")
        return 1
    print(f"PASS  {n} parts, {len(spec['groups'])} groups, {len(spec['sources'])} sources, stage {a.stage}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
