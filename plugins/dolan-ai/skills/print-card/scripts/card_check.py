#!/usr/bin/env python3
"""Gate for a card spec before anything renders.

Usage: python3 card_check.py <spec.json> --source <file> [<file> ...]

Blocks (exit 1): an unknown type, size, or reference format, body type under 12 point (18 for cue cards), a
card with no locator, a flash back line, a cue line, or a reference line not found in the sources, a flash
front that prints its own back (unless the card is marked "choice", a pick between named options), a card
whose text does not fit at its type size (split it, never shrink it), and an em or en dash. Prints the card count and the tightest fit. Exit 0 when nothing blocks."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from card_lib import FORMATS, SIZES, TYPES, faces, fits, load, norm  # noqa: E402


def check(spec, src):
    fails = []
    t, size, pt = spec.get("type"), spec.get("size"), spec.get("font_pt", 12)
    if t not in TYPES:
        fails.append(f"type '{t}' is not one of {', '.join(TYPES)}")
    if size not in SIZES:
        fails.append(f"size '{size}' is not one of {', '.join(SIZES)}")
    floor = 18 if t == "cue" else 12
    if pt < floor:
        fails.append(f"{t} cards print at {floor} point or more, this spec asks for {pt}")
    if t == "reference" and spec.get("format") not in FORMATS:
        fails.append(f"reference format '{spec.get('format')}' is not one of {', '.join(FORMATS)}")
    cards = spec.get("cards", [])
    if not cards:
        fails.append("no cards")
    tight = None
    for i, c in enumerate(cards, 1):
        if not str(c.get("locator", "")).strip():
            fails.append(f"card {i}: no locator")
        if t == "flash":
            for bl in str(c.get("back", "")).split("\n"):
                if norm(bl) not in src:
                    fails.append(f"card {i}: back not found in the source: \"{bl[:70]}\"")
            if not c.get("choice") and norm(c.get("back", "")) and norm(c.get("back", "")) in norm(c.get("front", "")):
                fails.append(f"card {i}: the front prints its own answer")
        elif t == "cue":
            if norm(c.get("text", "")) not in src:
                fails.append(f"card {i}: cue line not found in the source: \"{c.get('text', '')[:70]}\"")
        elif t == "reference":
            for ln in c.get("lines", []):
                parts = ln if isinstance(ln, list) else [ln]
                for p in parts:
                    if norm(p) not in src:
                        fails.append(f"card {i}: line not found in the source: \"{str(p)[:70]}\"")
        if size in SIZES and pt >= 1:
            for side, text in faces(spec, c):
                small = 1 if (side == "back" or t != "flash") else 0
                ok, need, mx = fits(text, size, pt, small)
                room = mx - need
                tight = room if tight is None else min(tight, room)
                if not ok:
                    fails.append(f"card {i} {side}: needs {need} lines at {pt} point, the {size} card holds {mx}. Split it or use a larger card. Never shrink the type.")
        for v in c.values():
            for s in (v if isinstance(v, list) else [v]):
                for x in (s if isinstance(s, list) else [s]):
                    if isinstance(x, str) and ("—" in x or "–" in x):
                        fails.append(f"card {i}: an em or en dash")
    return fails, len(cards), tight


def main():
    a = sys.argv[1:]
    if not a or "--source" not in a:
        sys.exit(__doc__)
    spec = load(a[0])
    src = norm(" ".join(open(p, encoding="utf-8", errors="ignore").read() for p in a[a.index("--source") + 1:]))
    fails, n, tight = check(spec, src)
    print(f"# Card check: {spec.get('title', os.path.basename(a[0]))}\n")
    print(f"{n} cards, {spec.get('type')} on {spec.get('size')} at {spec.get('font_pt', 12)} point." + (f" Tightest card has {tight} spare lines." if tight is not None else "") + "\n")
    if fails:
        print("## Blocking")
        for k, f in enumerate(fails, 1):
            print(f"{k}. {f}")
    else:
        print("Nothing blocking.")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
