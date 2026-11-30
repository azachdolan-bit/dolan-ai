#!/usr/bin/env python3
"""The screen map gate. Checks a screen map before anything is built: every screen reachable from the start,
no dead end, every key on the keypad, every target in the map, every guided path replays, and with --source,
every display line, event, key label, and step text is in the source.

Usage: python3 map_check.py <screen-map.json> [--source <manual or transcription>] [--readback]
--readback prints every screen, its lines, and its keys for the user to confirm before the build.
Exit 0 pass, 1 fail."""
import argparse, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sim_lib as L


def readback(m):
    labels = {k["id"]: k["label"] for row in m["keypad"] for k in row}
    print(f"Read back: {m.get('device', 'device')}. Start screen: {m.get('start')}")
    print("Keypad: " + " | ".join("  ".join(k["label"] for k in row) for row in m["keypad"]))
    for sid, s in m["screens"].items():
        print(f"\n[{sid}] {s.get('source', '')}")
        for line in s.get("display", []):
            print(f"    {line}")
        ent = s.get("entry")
        if ent:
            print(f"    entry: up to {ent.get('max')} keys from {' '.join(labels.get(k, k) for k in ent.get('keys', []))}")
        show = lambda t: " / ".join(m["screens"][t]["display"]) if t in m["screens"] else t
        for k, t in (s.get("keys") or {}).items():
            print(f"    {labels.get(k, k)} -> {show(t)}" + ("  (stays)" if t == sid else ""))
        for e, t in (s.get("events") or {}).items():
            print(f"    when {e} -> {show(t)}")
    for p in m.get("paths") or []:
        print(f"\nTask: {p.get('name')} ({p.get('source', '')})")
        for i, st in enumerate(p.get("steps") or [], 1):
            print(f"    {i}. {st.get('say')}  [{' '.join(labels.get(k, k) for k in st.get('keys', []))}] -> {st.get('expect')}")
    for n in m.get("notes") or []:
        print(f"\nNote: {n}")


def source_problem(source, map_path):
    """A source is the user's manual or their own transcription as text. Never the map, never an image."""
    if not os.path.isfile(source):
        return f"no source at {source}"
    if os.path.abspath(source) == os.path.abspath(map_path) or source.lower().endswith(".json"):
        return "the source is a JSON file. Check against the manual or the user's transcription, never the map"
    if os.path.splitext(source)[1].lower() in {".png", ".jpg", ".jpeg", ".heic", ".gif", ".webp", ".pdf", ".docx"}:
        return "the source must be text. Capture the manual to text first, or have the user confirm each line in the read back"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("map")
    ap.add_argument("--source")
    ap.add_argument("--readback", action="store_true")
    a = ap.parse_args()
    try:
        m = L.load(a.map)
    except Exception as e:
        print(f"FAIL  cannot read the map: {e}")
        return 1
    src = None
    if a.source:
        bad = source_problem(a.source, a.map)
        if bad:
            print(f"FAIL  {bad}")
            return 1
        src = open(a.source, encoding="utf-8").read()
    err, st = L.check(m, src)
    if a.readback and not err:
        readback(m)
        print()
    for e in err:
        print(f"FAIL  {e}")
    if err:
        print(f"-> {len(err)} problem(s). Ask the user for the missing screen or key. Never invent one.")
        return 1
    print(f"PASS  {st['screens']} screens, {st['transitions']} transitions, {st['paths']} paths, {st['keys']} keys")
    if not src:
        print("NOTE  no --source given, so the text was not checked against the source")
    gaps = L.covered(m)
    if gaps:
        print(f"NOTE  {len(gaps)} transition(s) no guided task uses. Nothing checks a move against the source. Confirm each with the user in the read back: "
              + ", ".join(f"{s}/{k}" for s, k in gaps[:12]) + (" and more" if len(gaps) > 12 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
